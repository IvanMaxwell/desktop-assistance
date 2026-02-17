"""
Input validation helpers beyond what Pydantic handles.
No imports from agents/, orchestrator/, tools/, or memory/.
"""

import os
import re
from pathlib import Path
from typing import Tuple

from utils.constants import RISK_LEVELS


def validate_path(path: str) -> Tuple[bool, str]:
    """Validate that a file/directory path exists and is accessible."""
    if not path or not path.strip():
        return False, "Path cannot be empty"
    p = Path(path).expanduser()
    if not p.exists():
        return False, f"Path does not exist: {p}"
    return True, ""


def validate_tool_name(name: str) -> Tuple[bool, str]:
    """Validate tool name format (alphanumeric + underscores)."""
    if not name or not name.strip():
        return False, "Tool name cannot be empty"
    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_.]*$", name):
        return False, f"Invalid tool name format: {name}"
    return True, ""


def validate_risk_level(level: str) -> Tuple[bool, str]:
    """Validate risk level is one of the allowed values."""
    if level not in RISK_LEVELS:
        return False, f"Invalid risk level '{level}'. Must be one of: {', '.join(RISK_LEVELS)}"
    return True, ""


def validate_process_identifier(name: str = None, pid: int = None) -> Tuple[bool, str]:
    """Validate that at least one process identifier is provided."""
    if not name and pid is None:
        return False, "Either process name or PID must be provided"
    if pid is not None and pid < 0:
        return False, "PID must be a non-negative integer"
    return True, ""


def validate_api_key(key: str) -> Tuple[bool, str]:
    """Validate API key format (non-empty, minimum length)."""
    if not key or not key.strip():
        return False, "API key cannot be empty"
    if len(key.strip()) < 10:
        return False, "API key appears too short"
    return True, ""


def validate_session_id(session_id: str) -> Tuple[bool, str]:
    """Validate UUID-format session ID."""
    if not session_id or not session_id.strip():
        return False, "Session ID cannot be empty"
    uuid_pattern = r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
    if not re.match(uuid_pattern, session_id.lower()):
        return False, f"Invalid session ID format: {session_id}"
    return True, ""


def validate_url(url: str) -> Tuple[bool, str]:
    """Validate URL starts with http:// or https://."""
    if not url or not url.strip():
        return False, "URL cannot be empty"
    if not url.startswith(("http://", "https://")):
        return False, "URL must start with http:// or https://"
    return True, ""
