"""
Application-wide constants.
No imports from agents/, orchestrator/, tools/, or memory/.
"""

# ── Risk levels ──────────────────────────────────────────────────────────────
RISK_SAFE = "SAFE"
RISK_MEDIUM = "MEDIUM"
RISK_HIGH = "HIGH"
RISK_LEVELS = (RISK_SAFE, RISK_MEDIUM, RISK_HIGH)

# ── Timeouts ─────────────────────────────────────────────────────────────────
DEFAULT_TIMEOUT_SECONDS = 30
CONFIRMATION_TIMEOUT_SECONDS = 30
WEBSOCKET_RECONNECT_SECONDS = 3
TOOL_EXECUTION_TIMEOUT = 60

# ── History & limits ─────────────────────────────────────────────────────────
MAX_HISTORY_COUNT = 200
MAX_RECENT_EXECUTIONS = 50
MAX_CHAT_HISTORY = 100

# ── Semantic router ──────────────────────────────────────────────────────────
SHORTCUT_CONFIDENCE_THRESHOLD = 0.85
SHORTCUT_NEGATIVE_THRESHOLD = 0.70
EMBEDDING_MODEL_NAME = "all-MiniLM-L12-v2"
EMBEDDING_DIMENSIONS = 384

# ── Supported file extension categories ──────────────────────────────────────
FILE_CATEGORIES = {
    "images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"},
    "documents": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv", ".odt"},
    "videos": {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"},
    "audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"},
    "archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"},
    "code": {".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".yaml", ".yml", ".md"},
    "executables": {".exe", ".msi", ".bat", ".cmd", ".ps1", ".sh"},
}

# ── API route prefixes ───────────────────────────────────────────────────────
API_PREFIX_CHAT = "/api/chat"
API_PREFIX_SESSION = "/api/session"
API_PREFIX_SYSTEM = "/api/system"
API_PREFIX_PLANS = "/api/plans"
API_PREFIX_MEMORY = "/api/memory"
API_PREFIX_PREFERENCES = "/api/preferences"
API_PREFIX_TOOLS = "/api/tools"

# ── FSM states ───────────────────────────────────────────────────────────────
FSM_IDLE = "IDLE"
FSM_PLANNING = "PLANNING"
FSM_EVALUATING = "EVALUATING"
FSM_EXECUTING = "EXECUTING"
FSM_PAUSED = "PAUSED"
FSM_COMPLETED = "COMPLETED"
FSM_FAILED = "FAILED"
FSM_ABORTED = "ABORTED"

# ── Message types ────────────────────────────────────────────────────────────
MSG_USER_INTENT = "USER_INTENT"
MSG_PLAN_READY = "PLAN_READY"
MSG_RISK_RESULT = "RISK_RESULT"
MSG_EXECUTION_EVENT = "EXECUTION_EVENT"
MSG_PAUSE_SIGNAL = "PAUSE_SIGNAL"
MSG_RESUME_SIGNAL = "RESUME_SIGNAL"
MSG_ABORT_SIGNAL = "ABORT_SIGNAL"

# ── App metadata ─────────────────────────────────────────────────────────────
APP_TITLE = "PC Automation Framework"
APP_VERSION = "2.0.0"
APP_DESCRIPTION = "Multi-Agent AI System for PC Task Automation"
