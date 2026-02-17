"""
Tool data models.
"""

from enum import Enum
from typing import Optional, List, Any
from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    SAFE = "SAFE"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ToolParameter(BaseModel):
    name: str
    type: str = "string"
    description: str = ""
    required: bool = False
    default: Optional[Any] = None


class Tool(BaseModel):
    name: str
    description: str = ""
    category: str = "general"
    risk: RiskLevel = RiskLevel.SAFE
    parameters: List[ToolParameter] = Field(default_factory=list)


class ToolListResponse(BaseModel):
    tools: List[Tool]
    count: int = 0
