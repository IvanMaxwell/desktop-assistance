"""
Executor – runs tool plans step-by-step with real-time event broadcasting
and CM Agent drift monitoring.
"""

import asyncio
from typing import Dict, List, Optional

from orchestrator.event_emitter import EventEmitter
from orchestrator.state_manager import StateManager
from tools.registry import registry


class Executor:
    """
    Executes plans produced by the Planner, one step at a time.

    Features:
    - Real-time event emission per step
    - Pause / resume / abort support
    - CM Agent drift monitoring integration
    - Records step results in state manager
    """

    def __init__(self, state: StateManager, emitter: EventEmitter, cm_agent=None):
        self._state = state
        self._emitter = emitter
        self._cm = cm_agent
        self._paused = False
        self._aborted = False

    # ------------------------------------------------------------------
    # Execution control
    # ------------------------------------------------------------------

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def abort(self):
        self._aborted = True
        self._paused = False

    # ------------------------------------------------------------------
    # Main execution loop
    # ------------------------------------------------------------------

    async def execute_plan(self, plan_id: str) -> Dict:
        """
        Execute all steps in a plan. Returns summary dict.
        """
        plan = self._state.get_plan(plan_id)
        if not plan:
            return {"status": "error", "message": "Plan not found"}

        steps = plan.get("steps", [])
        if not steps:
            return {"status": "error", "message": "Plan has no steps"}

        self._paused = False
        self._aborted = False
        self._state.update_status(plan_id, "executing")
        self._state.set_active_plan(plan_id)
        await self._emitter.execution_started(plan_id)

        results: List[Dict] = []

        for idx, step in enumerate(steps):
            # Check abort
            if self._aborted:
                self._state.update_status(plan_id, "aborted")
                await self._emitter.emit("execution_aborted", {"plan_id": plan_id})
                break

            # Wait while paused
            while self._paused:
                await asyncio.sleep(0.3)
                if self._aborted:
                    break

            tool_name = step.get("tool", "")
            params = step.get("parameters", {})
            progress = f"{idx + 1}/{len(steps)}"

            await self._emitter.tool_called(plan_id, tool_name, progress)

            # Execute the tool
            result = await self._run_tool(tool_name, params)
            results.append(result)
            self._state.add_step_result(plan_id, result)

            await self._emitter.tool_completed(plan_id, tool_name, result)

            # CM Agent drift check
            if self._cm:
                drift = await self._cm.monitor_step(result)
                if drift.get("drift_detected"):
                    await self._emitter.drift_detected(plan_id, drift["message"])
                    if drift.get("recommendation") == "pause":
                        self._paused = True
                        self._state.update_status(plan_id, "paused")
                        await self._emitter.emit("execution_paused", {"plan_id": plan_id})

        # Final status
        if not self._aborted:
            failed = [r for r in results if r.get("status") != "success"]
            if failed:
                self._state.update_status(plan_id, "completed_with_errors")
                summary = f"Completed {len(results)} steps, {len(failed)} failed"
            else:
                self._state.update_status(plan_id, "completed")
                summary = f"All {len(results)} steps completed successfully"

            await self._emitter.execution_completed(plan_id, summary)

        self._state.set_active_plan(None)

        return {
            "plan_id": plan_id,
            "status": self._state.get_plan(plan_id)["status"],
            "step_count": len(results),
            "results": results,
        }

    # ------------------------------------------------------------------
    # Tool runner
    # ------------------------------------------------------------------

    async def _run_tool(self, tool_name: str, params: Dict) -> Dict:
        """Execute a single tool via the registry (in a thread to avoid blocking)."""
        try:
            result = await asyncio.to_thread(registry.execute, tool_name, params)
            return result
        except Exception as e:
            return {"status": "error", "message": f"Tool execution error: {e}"}
