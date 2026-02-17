"""
Human-readable formatting utilities.
No imports from agents/, orchestrator/, tools/, or memory/.
"""

from typing import List, Dict


def format_bytes(n: int) -> str:
    """Format bytes to human-readable string (e.g. 1.5 GB)."""
    if n < 0:
        return "0 B"
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1024.0:
            return f"{n:.1f} {unit}"
        n /= 1024.0
    return f"{n:.1f} PB"


def format_duration(seconds: float) -> str:
    """Format seconds to human-readable duration (e.g. '2 min 30 sec')."""
    if seconds < 0:
        return "0 sec"
    if seconds < 1:
        return f"{seconds * 1000:.0f} ms"
    if seconds < 60:
        return f"{seconds:.1f} sec"
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    if minutes < 60:
        return f"{minutes} min {secs} sec"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours}h {mins}m {secs}s"


def format_confidence(score: float) -> str:
    """Format confidence score (0-1) to percentage string."""
    return f"{score * 100:.0f}%"


def format_risk_badge(risk_level: str) -> str:
    """Format risk level with emoji indicator."""
    badges = {
        "SAFE": "🟢 SAFE",
        "MEDIUM": "🟡 MEDIUM",
        "HIGH": "🔴 HIGH",
    }
    return badges.get(risk_level.upper(), f"⚪ {risk_level}")


def format_process_list(processes: List[Dict]) -> str:
    """Format a list of process dicts into a readable table string."""
    if not processes:
        return "No processes found."
    lines = [f"{'PID':<8} {'Name':<25} {'Memory':<12} {'CPU':<8}"]
    lines.append("-" * 55)
    for p in processes:
        lines.append(
            f"{p.get('pid', '?'):<8} "
            f"{p.get('name', '?')[:24]:<25} "
            f"{format_bytes(p.get('memory_bytes', 0)):<12} "
            f"{p.get('cpu_percent', 0):.1f}%"
        )
    return "\n".join(lines)


def format_step_progress(current: int, total: int) -> str:
    """Format step progress as 'Step 3/5 (60%)'."""
    pct = (current / total * 100) if total > 0 else 0
    return f"Step {current}/{total} ({pct:.0f}%)"


def format_plan_summary(plan: Dict) -> str:
    """Format a plan dict into a one-line summary."""
    steps = plan.get("steps", [])
    conf = plan.get("confidence", 0)
    tools = [s.get("tool", "?") for s in steps]
    return f"{len(steps)} steps ({format_confidence(conf)} confidence): {', '.join(tools)}"
