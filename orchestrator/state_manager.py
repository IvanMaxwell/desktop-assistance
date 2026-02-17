"""
State Manager – session, plan, and execution state tracking.
"""

import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime


class StateManager:
    """
    Manages in-memory session and plan state.
    Can be swapped for a database-backed implementation later.
    """

    def __init__(self):
        self.sessions: Dict[str, List[Dict]] = {}
        self.plans: Dict[str, Dict] = {}
        self._active_plan: Optional[str] = None

    # ------------------------------------------------------------------
    # Sessions
    # ------------------------------------------------------------------

    def create_session(self) -> str:
        sid = str(uuid.uuid4())
        self.sessions[sid] = []
        return sid

    def add_message(self, session_id: str, role: str, content: str):
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        self.sessions[session_id].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        })

    def get_history(self, session_id: str) -> List[Dict]:
        return self.sessions.get(session_id, [])

    # ------------------------------------------------------------------
    # Plans
    # ------------------------------------------------------------------

    def create_plan(self, plan_data: Dict) -> str:
        plan_id = str(uuid.uuid4())
        self.plans[plan_id] = {
            **plan_data,
            "plan_id": plan_id,
            "status": "pending_approval",
            "created_at": datetime.now().isoformat(),
            "step_results": [],
        }
        return plan_id

    def get_plan(self, plan_id: str) -> Optional[Dict]:
        return self.plans.get(plan_id)

    def update_status(self, plan_id: str, status: str):
        if plan_id in self.plans:
            self.plans[plan_id]["status"] = status

    def add_step_result(self, plan_id: str, result: Dict):
        if plan_id in self.plans:
            self.plans[plan_id]["step_results"].append(result)

    # ------------------------------------------------------------------
    # Active plan tracking
    # ------------------------------------------------------------------

    @property
    def active_plan_id(self) -> Optional[str]:
        return self._active_plan

    def set_active_plan(self, plan_id: Optional[str]):
        self._active_plan = plan_id

    @property
    def orchestrator_state(self) -> str:
        if self._active_plan:
            plan = self.plans.get(self._active_plan, {})
            return plan.get("status", "unknown")
        return "idle"
