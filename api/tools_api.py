"""
Tool discovery API routes.
Owns: list all tools, filter by category, filter by risk level.
Talks to: Tool Registry.
"""

from fastapi import APIRouter

router = APIRouter()


def _get_registry():
    from tools.registry import registry
    return registry


@router.get("/api/tools")
async def list_all_tools():
    """Get all registered tools."""
    reg = _get_registry()
    return {
        "tools": [
            {
                "name": meta.name,
                "risk": meta.risk_level,
                "category": meta.category,
                "description": meta.description,
            }
            for meta in reg.get_all().values()
        ]
    }


@router.get("/api/tools/category/{category}")
async def list_by_category(category: str):
    """Get tools filtered by category."""
    reg = _get_registry()
    tools = reg.get_by_category(category)
    return {
        "category": category,
        "tools": [
            {"name": m.name, "risk": m.risk_level, "description": m.description}
            for m in tools
        ],
    }


@router.get("/api/tools/risk/{level}")
async def list_by_risk(level: str):
    """Get tools filtered by risk level."""
    reg = _get_registry()
    tools = reg.get_by_risk_level(level.upper())
    return {
        "risk_level": level.upper(),
        "tools": [
            {"name": m.name, "category": m.category, "description": m.description}
            for m in tools
        ],
    }
