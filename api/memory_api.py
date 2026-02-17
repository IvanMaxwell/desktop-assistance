"""
Memory & Preferences API routes.
Owns: preferences, history, stats, learning.
Talks to: Memory Manager.
"""

from fastapi import APIRouter

router = APIRouter()


def _get_memory():
    import context
    return context.memory


# ── Preferences ──────────────────────────────────────────────────────────────

@router.get("/api/preferences")
async def get_preferences():
    """Get user preferences."""
    return _get_memory().preferences


@router.post("/api/preferences")
async def update_preferences(updates: dict):
    """Update user preferences."""
    memory = _get_memory()
    for key, value in updates.items():
        memory.set_preference(key, value)
    return {"status": "updated"}


# ── Memory stats & history ───────────────────────────────────────────────────

@router.get("/api/memory/stats")
async def get_memory_stats():
    """Get memory statistics."""
    memory = _get_memory()
    return {
        "total_executions": memory.history.get("total_count", 0),
        "success_rate": memory.history.get("success_rate", 0),
        "preferences": memory.preferences,
        "context": memory.context,
    }


@router.get("/api/memory/history")
async def get_history(limit: int = 20):
    """Get recent execution history."""
    return _get_memory().get_recent_executions(limit)


@router.post("/api/memory/clear")
async def clear_history():
    """Clear execution history."""
    _get_memory().clear_history()
    return {"status": "cleared"}


# ── Learning ─────────────────────────────────────────────────────────────────

@router.post("/api/memory/learn")
async def learn_from_correction(correction: dict):
    """Learn from user correction."""
    _get_memory().learn_from_correction(
        original_command=correction.get("original", ""),
        correction=correction.get("new", ""),
    )
    return {"status": "learned"}
