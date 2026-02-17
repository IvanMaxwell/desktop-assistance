"""
System status data models.
"""

from typing import Optional, Any
from pydantic import BaseModel


class SystemStatus(BaseModel):
    orchestrator_state: str = "Idle"
    active_plan: Optional[str] = None
    cpu: float = 0.0
    memory: str = "0 / 0"
    uptime: str = "0s"


class AgentStatus(BaseModel):
    name: str
    online: bool = False
    backend: str = "unknown"  # "gemini", "local_gguf", "fallback"


class ExecutionEvent(BaseModel):
    type: str
    plan_id: Optional[str] = None
    tool: Optional[str] = None
    step: Optional[str] = None
    result: Optional[Any] = None
    message: Optional[str] = None
    summary: Optional[str] = None
    error: Optional[str] = None
    timestamp: Optional[str] = None
