"""
Memory System for PC Automation Framework
Stores user preferences, context, and learning data locally
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
import hashlib


class MemoryManager:
    """
    Manages persistent memory for the PC automation system
    
    Stores:
    - User preferences (how they like things done)
    - System context (OS, typical usage patterns)
    - Command history (what worked, what didn't)
    - Learned patterns (user habits)
    """
    
    def __init__(self, data_dir: str = "./data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # File paths
        self.user_memory_file = self.data_dir / "user_memory.json"
        self.preferences_file = self.data_dir / "preferences.json"
        self.context_file = self.data_dir / "system_context.json"
        self.history_file = self.data_dir / "execution_history.json"
        
        # Load existing data
        self.user_memory = self._load_or_create(self.user_memory_file, {
            "user_id": "local-user",
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat()
        })
        
        self.preferences = self._load_or_create(self.preferences_file, {
            "file_organization": {
                "method": "by_type",  # by_type, by_date, by_project
                "auto_execute": False
            },
            "confirmation_level": "medium_and_high",  # all, medium_and_high, high_only
            "notifications": {
                "on_completion": True,
                "on_error": True,
                "on_drift": True
            },
            "ui": {
                "theme": "dark",
                "show_technical_details": False
            }
        })
        
        self.context = self._load_or_create(self.context_file, {
            "os": "unknown",
            "typical_cpu_usage": None,
            "typical_memory_usage": None,
            "frequent_applications": [],
            "common_file_locations": []
        })
        
        self.history = self._load_or_create(self.history_file, {
            "executions": [],
            "total_count": 0,
            "success_rate": 0.0
        })
    
    def _load_or_create(self, filepath: Path, default: Dict) -> Dict:
        """Load JSON file or create with default data"""
        if filepath.exists():
            try:
                with open(filepath, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"Warning: Corrupted {filepath}, using defaults")
                return default
        else:
            self._save_json(filepath, default)
            return default
    
    def _save_json(self, filepath: Path, data: Dict):
        """Save data to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    # ========================================================================
    # User Preferences
    # ========================================================================
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """
        Get user preference by key
        
        Examples:
        - memory.get_preference("file_organization.method") → "by_date"
        - memory.get_preference("confirmation_level") → "medium_and_high"
        """
        keys = key.split('.')
        value = self.preferences
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set_preference(self, key: str, value: Any):
        """
        Set user preference
        
        Example:
        memory.set_preference("file_organization.method", "by_date")
        """
        keys = key.split('.')
        target = self.preferences
        
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        
        target[keys[-1]] = value
        self._save_json(self.preferences_file, self.preferences)
    
    # ========================================================================
    # System Context
    # ========================================================================
    
    def update_context(self, updates: Dict):
        """
        Update system context with new information
        
        Example:
        memory.update_context({
            "os": "Windows 11",
            "typical_cpu_usage": "35%"
        })
        """
        self.context.update(updates)
        self._save_json(self.context_file, self.context)
    
    def get_context(self) -> Dict:
        """Get full system context"""
        return self.context.copy()
    
    def add_frequent_app(self, app_name: str):
        """Track frequently used applications"""
        if app_name not in self.context["frequent_applications"]:
            self.context["frequent_applications"].append(app_name)
            
            # Keep only top 10
            if len(self.context["frequent_applications"]) > 10:
                self.context["frequent_applications"].pop(0)
            
            self._save_json(self.context_file, self.context)
    
    # ========================================================================
    # Execution History
    # ========================================================================
    
    def add_execution(
        self, 
        command: str, 
        plan: Dict, 
        success: bool,
        error: Optional[str] = None,
        duration_seconds: Optional[float] = None
    ):
        """
        Record execution in history
        
        Example:
        memory.add_execution(
            command="organize downloads",
            plan={"steps": [...]},
            success=True,
            duration_seconds=2.5
        )
        """
        execution = {
            "id": self._generate_id(command),
            "timestamp": datetime.now().isoformat(),
            "command": command,
            "plan_summary": {
                "confidence": plan.get("confidence"),
                "step_count": len(plan.get("steps", []))
            },
            "success": success,
            "error": error,
            "duration_seconds": duration_seconds
        }
        
        self.history["executions"].append(execution)
        self.history["total_count"] += 1
        
        # Update success rate
        successes = sum(1 for e in self.history["executions"] if e["success"])
        self.history["success_rate"] = successes / self.history["total_count"]
        
        # Keep only last 100 executions
        if len(self.history["executions"]) > 100:
            self.history["executions"] = self.history["executions"][-100:]
        
        self._save_json(self.history_file, self.history)
    
    def get_recent_executions(self, count: int = 10) -> List[Dict]:
        """Get most recent executions"""
        return self.history["executions"][-count:]
    
    def get_execution_stats(self) -> Dict:
        """Get execution statistics"""
        return {
            "total_count": self.history["total_count"],
            "success_rate": self.history["success_rate"],
            "recent_errors": [
                e["error"] for e in self.history["executions"][-10:] 
                if not e["success"] and e["error"]
            ]
        }
    
    # ========================================================================
    # Learning & Patterns
    # ========================================================================
    
    def learn_from_correction(self, original_command: str, correction: str):
        """
        Learn when user corrects a command
        
        Example:
        User: "organize files"
        System does: by_type
        User: "no, by date"
        → System learns this preference
        """
        if "learned_corrections" not in self.user_memory:
            self.user_memory["learned_corrections"] = []
        
        self.user_memory["learned_corrections"].append({
            "original": original_command,
            "correction": correction,
            "timestamp": datetime.now().isoformat()
        })
        
        # Update preference if pattern detected
        if "by date" in correction.lower():
            self.set_preference("file_organization.method", "by_date")
        elif "by type" in correction.lower():
            self.set_preference("file_organization.method", "by_type")
        
        self._save_json(self.user_memory_file, self.user_memory)
    
    def find_similar_past_commands(self, command: str, limit: int = 5) -> List[Dict]:
        """
        Find similar commands from history
        Useful for suggesting "did you mean..." or learning patterns
        """
        similar = []
        command_lower = command.lower()
        
        for execution in reversed(self.history["executions"]):
            if self._similarity_score(command_lower, execution["command"].lower()) > 0.6:
                similar.append(execution)
                if len(similar) >= limit:
                    break
        
        return similar
    
    def _similarity_score(self, str1: str, str2: str) -> float:
        """Simple similarity score based on common words"""
        words1 = set(str1.split())
        words2 = set(str2.split())
        
        if not words1 or not words2:
            return 0.0
        
        common = words1.intersection(words2)
        return len(common) / max(len(words1), len(words2))
    
    # ========================================================================
    # Memory for Planner
    # ========================================================================
    
    def get_planner_context(self) -> Dict:
        """
        Get summarized context for sending to Planner LLM
        This is what gets sent to cloud API (keep it small!)
        """
        return {
            "preferences": {
                "file_organization": self.get_preference("file_organization.method"),
                "confirmation_level": self.get_preference("confirmation_level")
            },
            "context": {
                "os": self.context["os"],
                "frequent_apps": self.context["frequent_applications"][:5]
            },
            "recent_success_rate": self.history["success_rate"]
        }
    
    # ========================================================================
    # Utilities
    # ========================================================================
    
    def _generate_id(self, text: str) -> str:
        """Generate unique ID from text"""
        timestamp = datetime.now().isoformat()
        combined = f"{text}{timestamp}"
        return hashlib.md5(combined.encode()).hexdigest()[:8]
    
    def clear_history(self):
        """Clear execution history (keep preferences)"""
        self.history = {
            "executions": [],
            "total_count": 0,
            "success_rate": 0.0
        }
        self._save_json(self.history_file, self.history)
    
    def export_memory(self, filepath: str):
        """Export all memory data to single file"""
        export_data = {
            "user_memory": self.user_memory,
            "preferences": self.preferences,
            "context": self.context,
            "history": self.history,
            "exported_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
    
    def import_memory(self, filepath: str):
        """Import memory data from file"""
        with open(filepath, 'r') as f:
            import_data = json.load(f)
        
        self.user_memory = import_data.get("user_memory", self.user_memory)
        self.preferences = import_data.get("preferences", self.preferences)
        self.context = import_data.get("context", self.context)
        self.history = import_data.get("history", self.history)
        
        # Save imported data
        self._save_json(self.user_memory_file, self.user_memory)
        self._save_json(self.preferences_file, self.preferences)
        self._save_json(self.context_file, self.context)
        self._save_json(self.history_file, self.history)
    
    def get_summary(self) -> str:
        """Get human-readable summary of memory state"""
        return f"""
Memory Summary:
- Total Executions: {self.history['total_count']}
- Success Rate: {self.history['success_rate']*100:.1f}%
- File Organization: {self.get_preference('file_organization.method')}
- Confirmation Level: {self.get_preference('confirmation_level')}
- Frequent Apps: {', '.join(self.context['frequent_applications'][:3]) or 'None yet'}
"""


# ============================================================================
# Usage Examples
# ============================================================================

if __name__ == "__main__":
    # Initialize memory
    memory = MemoryManager()
    
    # Set user preferences
    memory.set_preference("file_organization.method", "by_date")
    memory.set_preference("confirmation_level", "high_only")
    
    # Update system context
    memory.update_context({
        "os": "Windows 11",
        "typical_cpu_usage": "35%",
        "typical_memory_usage": "8GB / 16GB"
    })
    
    # Record an execution
    memory.add_execution(
        command="organize downloads",
        plan={
            "confidence": 0.92,
            "steps": [
                {"tool": "list_files", "description": "List files"},
                {"tool": "move_files", "description": "Move by date"}
            ]
        },
        success=True,
        duration_seconds=2.3
    )
    
    # Get context for planner
    planner_context = memory.get_planner_context()
    print("Context for Planner:")
    print(json.dumps(planner_context, indent=2))
    
    # Get summary
    print(memory.get_summary())
