"""
Chat data models.
"""

from typing import Optional, List, Dict
from pydantic import BaseModel, Field
from datetime import datetime


class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    plan_id: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class MessageEntry(BaseModel):
    role: str  # "user" | "assistant" | "system"
    content: str
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class MessageHistory(BaseModel):
    messages: List[MessageEntry] = Field(default_factory=list)


class SessionInfo(BaseModel):
    session_id: str
