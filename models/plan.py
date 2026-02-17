"""
Plan data models.
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class PlanStatus(str, Enum):
    PENDING = "pending_approval"
    GENERATING = "generating"
    EXECUTING = "executing"
    PAUSED = "paused"
    COMPLETED = "completed"
    COMPLETED_WITH_ERRORS = "completed_with_errors"
    FAILED = "failed"
    ABORTED = "aborted"


class PlanStep(BaseModel):
    tool: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    description: str = ""


class CSEvaluation(BaseModel):
    risk_level: str = "LOW"
    concerns: List[str] = Field(default_factory=list)
    alternatives: List[str] = Field(default_factory=list)
    recommendation: str = "APPROVE"


class Plan(BaseModel):
    plan_id: Optional[str] = None
    status: PlanStatus = PlanStatus.PENDING
    confidence: float = 0.0
    reasoning: str = ""
    steps: List[PlanStep] = Field(default_factory=list)
    cs_evaluation: Optional[CSEvaluation] = None
    step_results: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: Optional[str] = None


class PlanActionResponse(BaseModel):
    status: str
    plan_id: str
