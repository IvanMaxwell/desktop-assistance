"""
System status API routes.
Owns: system status, tool list, health check.
Talks to: Orchestrator, Tool Registry.
"""

import psutil
from fastapi import APIRouter
from datetime import datetime

from models.system import SystemStatus
from utils.formatting import format_bytes
from utils.constants import APP_VERSION

router = APIRouter()


def _get_deps():
    import context
    return context.state, context.emitter


@router.get("/api/system/status", response_model=SystemStatus)
async def get_system_status():
    """Get current system and orchestrator status."""
    state, _ = _get_deps()
    mem = psutil.virtual_memory()
    return SystemStatus(
        orchestrator_state=state.orchestrator_state.capitalize(),
        active_plan=state.active_plan_id,
        cpu=psutil.cpu_percent(interval=0),
        memory=f"{format_bytes(mem.used)} / {format_bytes(mem.total)}",
        uptime="running",
    )


@router.get("/api/system/tools")
async def get_tools():
    """Get list of all registered tools from the registry."""
    from tools.registry import registry
    all_tools = registry.get_all()
    return {
        "tools": [
            {
                "name": meta.name,
                "risk": meta.risk_level,
                "category": meta.category,
                "description": meta.description,
            }
            for meta in all_tools.values()
        ]
    }


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": APP_VERSION,
    }
