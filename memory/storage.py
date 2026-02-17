"""
Storage Utilities for Memory System
Handles efficient storage, caching, and retrieval of memory data
"""

import json
import pickle
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import threading


class StorageBackend:
    """Base class for storage backends"""
    
    def save(self, key: str, value: Any):
        raise NotImplementedError
    
    def load(self, key: str) -> Any:
        raise NotImplementedError
    
    def delete(self, key: str):
        raise NotImplementedError
    
    def exists(self, key: str) -> bool:
        raise NotImplementedError


class JSONStorage(StorageBackend):
    """
    Simple JSON file storage
    Good for: Preferences, small configs
    """
    
    def __init__(self, directory: str = "./data"):
        self.directory = Path(directory)
        self.directory.mkdir(exist_ok=True)
    
    def save(self, key: str, value: Any):
        filepath = self.directory / f"{key}.json"
        with open(filepath, 'w') as f:
            json.dump(value, f, indent=2)
    
    def load(self, key: str) -> Any:
        filepath = self.directory / f"{key}.json"
        if not filepath.exists():
            return None
        
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def delete(self, key: str):
        filepath = self.directory / f"{key}.json"
        if filepath.exists():
            filepath.unlink()
    
    def exists(self, key: str) -> bool:
        filepath = self.directory / f"{key}.json"
        return filepath.exists()


class SQLiteStorage(StorageBackend):
    """
    SQLite database storage
    Good for: Execution history, queryable data
    """
    
    def __init__(self, db_path: str = "./data/memory.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS executions (
                    id TEXT PRIMARY KEY,
                    timestamp TEXT,
                    command TEXT,
                    plan_summary TEXT,
                    success INTEGER,
                    error TEXT,
                    duration_seconds REAL
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS context (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at TEXT
                )
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON executions(timestamp)
            """)
    
    def save_execution(
        self,
        execution_id: str,
        timestamp: str,
        command: str,
        plan_summary: Dict,
        success: bool,
        error: Optional[str] = None,
        duration_seconds: Optional[float] = None
    ):
        """Save execution record"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO executions 
                (id, timestamp, command, plan_summary, success, error, duration_seconds)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                execution_id,
                timestamp,
                command,
                json.dumps(plan_summary),
                1 if success else 0,
                error,
                duration_seconds
            ))
    
    def get_recent_executions(self, limit: int = 10) -> List[Dict]:
        """Get recent executions"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM executions 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_success_rate(self) -> float:
        """Calculate overall success rate"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(success) as successes
                FROM executions
            """)
            
            row = cursor.fetchone()
            if row[0] == 0:
                return 0.0
            
            return row[1] / row[0]
    
    def save_context(self, key: str, value: Any):
        """Save context value"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO context (key, value, updated_at)
                VALUES (?, ?, ?)
            """, (key, json.dumps(value), datetime.now().isoformat()))
    
    def load_context(self, key: str) -> Any:
        """Load context value"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT value FROM context WHERE key = ?
            """, (key,))
            
            row = cursor.fetchone()
            if row:
                return json.loads(row[0])
            return None
    
    def cleanup_old_executions(self, days: int = 30):
        """Delete executions older than X days"""
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                DELETE FROM executions 
                WHERE timestamp < ?
            """, (cutoff,))


class CachedStorage:
    """
    Storage with in-memory caching for frequently accessed data
    """
    
    def __init__(self, backend: StorageBackend):
        self.backend = backend
        self.cache = {}
        self.cache_lock = threading.Lock()
        self.cache_ttl = 300  # 5 minutes
        self.cache_timestamps = {}
    
    def save(self, key: str, value: Any):
        """Save and update cache"""
        self.backend.save(key, value)
        
        with self.cache_lock:
            self.cache[key] = value
            self.cache_timestamps[key] = datetime.now()
    
    def load(self, key: str) -> Any:
        """Load from cache or backend"""
        with self.cache_lock:
            # Check cache
            if key in self.cache:
                # Check if cache is still valid
                age = (datetime.now() - self.cache_timestamps[key]).total_seconds()
                if age < self.cache_ttl:
                    return self.cache[key]
            
            # Load from backend
            value = self.backend.load(key)
            
            # Update cache
            if value is not None:
                self.cache[key] = value
                self.cache_timestamps[key] = datetime.now()
            
            return value
    
    def invalidate(self, key: str):
        """Invalidate cache entry"""
        with self.cache_lock:
            if key in self.cache:
                del self.cache[key]
            if key in self.cache_timestamps:
                del self.cache_timestamps[key]
    
    def clear_cache(self):
        """Clear entire cache"""
        with self.cache_lock:
            self.cache.clear()
            self.cache_timestamps.clear()


class CompressedStorage:
    """
    Storage with compression for large data
    Good for: Large execution histories, logs
    """
    
    def __init__(self, directory: str = "./data/compressed"):
        self.directory = Path(directory)
        self.directory.mkdir(exist_ok=True)
    
    def save(self, key: str, value: Any):
        """Save compressed data"""
        import gzip
        
        filepath = self.directory / f"{key}.pkl.gz"
        
        with gzip.open(filepath, 'wb') as f:
            pickle.dump(value, f)
    
    def load(self, key: str) -> Any:
        """Load compressed data"""
        import gzip
        
        filepath = self.directory / f"{key}.pkl.gz"
        
        if not filepath.exists():
            return None
        
        with gzip.open(filepath, 'rb') as f:
            return pickle.load(f)


class StorageManager:
    """
    Unified storage manager that uses appropriate backend for each data type
    """
    
    def __init__(self, data_dir: str = "./data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Different backends for different data types
        self.json_storage = CachedStorage(JSONStorage(data_dir))
        self.db_storage = SQLiteStorage(data_dir / "memory.db")
        self.compressed_storage = CompressedStorage(data_dir / "compressed")
    
    # Preferences (small, frequently accessed) → JSON with cache
    def save_preferences(self, preferences: Dict):
        self.json_storage.save("preferences", preferences)
    
    def load_preferences(self) -> Dict:
        return self.json_storage.load("preferences") or {}
    
    # Context (small, frequently updated) → JSON with cache
    def save_context(self, context: Dict):
        self.json_storage.save("context", context)
    
    def load_context(self) -> Dict:
        return self.json_storage.load("context") or {}
    
    # Executions (large, queryable) → SQLite
    def save_execution(self, execution: Dict):
        self.db_storage.save_execution(
            execution_id=execution["id"],
            timestamp=execution["timestamp"],
            command=execution["command"],
            plan_summary=execution["plan_summary"],
            success=execution["success"],
            error=execution.get("error"),
            duration_seconds=execution.get("duration_seconds")
        )
    
    def get_recent_executions(self, limit: int = 10) -> List[Dict]:
        return self.db_storage.get_recent_executions(limit)
    
    def get_success_rate(self) -> float:
        return self.db_storage.get_success_rate()
    
    # Large data (compressed storage)
    def save_large_data(self, key: str, data: Any):
        self.compressed_storage.save(key, data)
    
    def load_large_data(self, key: str) -> Any:
        return self.compressed_storage.load(key)
    
    # Maintenance
    def cleanup_old_data(self, days: int = 30):
        """Clean up old execution records"""
        self.db_storage.cleanup_old_executions(days)
    
    def get_storage_size(self) -> Dict[str, int]:
        """Get storage size for each backend"""
        sizes = {}
        
        # JSON files
        json_size = sum(f.stat().st_size for f in self.data_dir.glob("*.json"))
        sizes["json"] = json_size
        
        # Database
        db_file = self.data_dir / "memory.db"
        if db_file.exists():
            sizes["database"] = db_file.stat().st_size
        else:
            sizes["database"] = 0
        
        # Compressed files
        compressed_dir = self.data_dir / "compressed"
        if compressed_dir.exists():
            compressed_size = sum(f.stat().st_size for f in compressed_dir.glob("*"))
            sizes["compressed"] = compressed_size
        else:
            sizes["compressed"] = 0
        
        sizes["total"] = sum(sizes.values())
        
        return sizes


# ============================================================================
# Usage Example
# ============================================================================

if __name__ == "__main__":
    # Initialize storage
    storage = StorageManager()
    
    # Save preferences
    storage.save_preferences({
        "file_organization": {"method": "by_date"},
        "confirmation_level": "medium_and_high"
    })
    
    # Save execution
    storage.save_execution({
        "id": "exec123",
        "timestamp": datetime.now().isoformat(),
        "command": "organize downloads",
        "plan_summary": {"confidence": 0.92, "step_count": 3},
        "success": True,
        "duration_seconds": 2.5
    })
    
    # Get statistics
    print(f"Success Rate: {storage.get_success_rate()*100:.1f}%")
    
    # Check storage size
    sizes = storage.get_storage_size()
    print(f"Total Storage: {sizes['total'] / 1024:.1f} KB")
    
    # Get recent executions
    recent = storage.get_recent_executions(5)
    print(f"Recent Executions: {len(recent)}")
