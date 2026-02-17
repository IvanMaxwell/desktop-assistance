"""
Orchestrator FSM – Finite State Machine for message routing between agents.

States: IDLE → PLANNING → EVALUATING → EXECUTING → COMPLETED/FAILED
Enforces: User→CM only, CM→Orchestrator, Orchestrator→Planner/CS/Executor, Executor→Tools
"""

import asyncio
from typing import Dict, Optional

from utils.constants import (
    FSM_IDLE, FSM_PLANNING, FSM_EVALUATING, FSM_EXECUTING,
    FSM_PAUSED, FSM_COMPLETED, FSM_FAILED, FSM_ABORTED,
)
from utils.logging import get_logger

logger = get_logger("execution")


class OrchestratorFSM:
    """
    Central message router and state machine.

    Flow:
    1. Receive USER_INTENT from CM Agent
    2. Check Semantic Router for shortcut
    3. If shortcut → execute directly → return result
    4. If no shortcut → send to Planner
    5. Planner returns PLAN_READY → send to CS Agent if confidence < threshold
    6. CS Agent returns RISK_RESULT → approve/reject
    7. If approved → send to Executor
    8. Executor emits EXECUTION_EVENTs → forwarded to CM Agent via EventEmitter
    """

    def __init__(self, planner, cs_agent, executor, state, emitter, router=None):
        self._planner = planner
        self._cs = cs_agent
        self._executor = executor
        self._state = state
        self._emitter = emitter
        self._router = router
        self._fsm_state = FSM_IDLE
        self._cs_threshold = 0.80

    @property
    def current_state(self) -> str:
        return self._fsm_state

    def _transition(self, new_state: str):
        logger.info(f"FSM: {self._fsm_state} → {new_state}")
        self._fsm_state = new_state

    # ------------------------------------------------------------------
    # Entry point: USER_INTENT
    # ------------------------------------------------------------------

    async def handle_user_intent(self, message: str, session_id: Optional[str] = None) -> Optional[str]:
        """
        Main entry point. Returns plan_id or None (if shortcut handled it).
        """
        # 1. Check semantic router first
        if self._router:
            shortcut = self._router.match(message)
            if shortcut:
                logger.info(f"Shortcut matched: {shortcut['tool']} ({shortcut['confidence']:.2f})")
                result = await self._execute_shortcut(shortcut)
                await self._emitter.emit("shortcut_executed", {
                    "tool": shortcut["tool"],
                    "result": result,
                })
                return None

        # 2. Full pipeline: Planner → (CS Agent) → Executor
        self._transition(FSM_PLANNING)

        # Get available tools
        from tools.registry import registry
        tool_names = list(registry.get_all().keys())

        # Get memory context (optional)
        mem = None
        try:
            import context as ctx
            mem = ctx.memory
            context_data = mem.get_planner_context()
        except Exception:
            context_data = None

        # Generate plan
        plan = await self._planner.generate_plan(message, tool_names, context_data)
        plan["command"] = message
        plan_id = self._state.create_plan(plan)

        await self._emitter.plan_generated(plan_id, {**plan, "plan_id": plan_id})

        # 3. CS Agent evaluation if confidence below threshold
        if plan.get("confidence", 0) < self._cs_threshold:
            self._transition(FSM_EVALUATING)
            cs_result = await self._cs.evaluate_plan(plan)
            self._state.get_plan(plan_id)["cs_evaluation"] = cs_result

            if cs_result.get("recommendation") == "REJECT":
                self._transition(FSM_FAILED)
                await self._emitter.execution_failed(plan_id, "CS Agent rejected plan")
                return plan_id

        # Plan is ready — auto-execute
        self._transition(FSM_EXECUTING)
        asyncio.create_task(self._run_plan(plan_id))

        return plan_id

    # ------------------------------------------------------------------
    # Plan execution wrapper
    # ------------------------------------------------------------------

    async def _run_plan(self, plan_id: str):
        """Execute plan and update FSM state on completion."""
        try:
            result = await self._executor.execute_plan(plan_id)
            status = result.get("status", "")
            if "error" in status or "fail" in status:
                self._transition(FSM_FAILED)
            elif "abort" in status:
                self._transition(FSM_ABORTED)
            else:
                self._transition(FSM_COMPLETED)

            # Record in memory
            try:
                import context as ctx
                mem = ctx.memory
                import time
                plan = self._state.get_plan(plan_id)
                mem.add_execution(
                    command=plan.get("command", ""),
                    plan=plan,
                    success="completed" in status,
                    duration_seconds=0,
                )
            except Exception:
                pass

        except Exception as e:
            self._transition(FSM_FAILED)
            await self._emitter.execution_failed(plan_id, str(e))
        finally:
            self._transition(FSM_IDLE)

    # ------------------------------------------------------------------
    # Shortcut execution
    # ------------------------------------------------------------------

    async def _execute_shortcut(self, shortcut: Dict) -> Dict:
        """Execute a shortcut tool directly, bypassing the full pipeline."""
        from tools.registry import registry
        try:
            result = await asyncio.to_thread(
                registry.execute, shortcut["tool"], shortcut.get("parameters", {})
            )
            return result
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # ------------------------------------------------------------------
    # Control signals (forwarded from WebSocket / API)
    # ------------------------------------------------------------------

    def handle_pause(self):
        self._executor.pause()
        self._transition(FSM_PAUSED)

    def handle_resume(self):
        self._executor.resume()
        self._transition(FSM_EXECUTING)

    def handle_abort(self):
        self._executor.abort()
        self._transition(FSM_ABORTED)
