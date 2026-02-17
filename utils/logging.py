"""
Application-wide logging configuration.
Creates separate loggers for app, execution, and errors.
Only utils/ file allowed to write to disk.
"""

import logging
import os
from pathlib import Path

from utils.constants import APP_TITLE

# ── Log directory ────────────────────────────────────────────────────────────
_LOG_DIR = Path("./logs")
_LOG_DIR.mkdir(exist_ok=True)

# ── Formatter ────────────────────────────────────────────────────────────────
_FORMAT = "%(asctime)s | %(name)-12s | %(levelname)-7s | %(message)s"
_DATE_FMT = "%Y-%m-%d %H:%M:%S"
_formatter = logging.Formatter(_FORMAT, datefmt=_DATE_FMT)


def _make_handler(filename: str) -> logging.FileHandler:
    """Create a file handler writing to logs/<filename>."""
    handler = logging.FileHandler(_LOG_DIR / filename, encoding="utf-8")
    handler.setFormatter(_formatter)
    return handler


def _make_console() -> logging.StreamHandler:
    handler = logging.StreamHandler()
    handler.setFormatter(_formatter)
    return handler


# ── Pre-built loggers ────────────────────────────────────────────────────────

def get_logger(name: str = "app") -> logging.Logger:
    """
    Get (or create) a named logger.

    Standard names:
      - "app"       → general application logs  → logs/app.log
      - "execution" → tool execution logs       → logs/execution.log
      - "error"     → error-only logs           → logs/error.log

    Any other name returns a logger that writes to logs/app.log by default.
    """
    logger = logging.getLogger(f"{APP_TITLE}.{name}")

    if logger.handlers:          # already configured
        return logger

    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    # Console handler (INFO+)
    console = _make_console()
    console.setLevel(logging.INFO)
    logger.addHandler(console)

    # File handler
    file_map = {
        "app": "app.log",
        "execution": "execution.log",
        "error": "error.log",
    }
    log_file = file_map.get(name, "app.log")
    fh = _make_handler(log_file)
    fh.setLevel(logging.DEBUG)
    logger.addHandler(fh)

    # Error logger also gets errors from everything
    if name == "error":
        fh.setLevel(logging.ERROR)

    return logger
