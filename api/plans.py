"""
Plan management API routes.
Owns: get plan, execute, pause, resume, abort.
Talks to: Orchestrator, State Manager.
"""

import asyncio
from fastapi import APIRouter, HTTPException

from models.plan import PlanActionResponse

router = APIRouter()


def _get_deps():
    import context
    return context.state, context.executor


@router.get("/api/plans/{plan_id}")
async def get_plan(plan_id: str):
    """Get plan details and status."""
    state, _ = _get_deps()
    plan = state.get_plan(plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan


@router.post("/api/plans/{plan_id}/execute", response_model=PlanActionResponse)
async def execute_plan(plan_id: str):
    """Start executing a plan."""
    state, executor = _get_deps()
    plan = state.get_plan(plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    asyncio.create_task(executor.execute_plan(plan_id))
    return PlanActionResponse(status="execution_started", plan_id=plan_id)


@router.post("/api/plans/{plan_id}/pause", response_model=PlanActionResponse)
async def pause_plan(plan_id: str):
    """Pause an executing plan."""
    _, executor = _get_deps()
    executor.pause()
    return PlanActionResponse(status="paused", plan_id=plan_id)


@router.post("/api/plans/{plan_id}/resume", response_model=PlanActionResponse)
async def resume_plan(plan_id: str):
    """Resume a paused plan."""
    _, executor = _get_deps()
    executor.resume()
    return PlanActionResponse(status="resumed", plan_id=plan_id)


@router.post("/api/plans/{plan_id}/abort", response_model=PlanActionResponse)
async def abort_plan(plan_id: str):
    """Abort an executing plan."""
    _, executor = _get_deps()
    executor.abort()
    return PlanActionResponse(status="aborted", plan_id=plan_id)
