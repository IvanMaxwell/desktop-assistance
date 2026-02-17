"""
Event Emitter – broadcasts real-time events to WebSocket clients.
"""

import asyncio
from typing import Dict, List, Any
from datetime import datetime


class EventEmitter:
    """
    Manages WebSocket connections and broadcasts events.
    Drop-in replacement for the broadcast logic in api_server.py.
    """

    def __init__(self):
        self._connections: List[Any] = []  # WebSocket instances

    def connect(self, websocket):
        self._connections.append(websocket)

    def disconnect(self, websocket):
        if websocket in self._connections:
            self._connections.remove(websocket)

    @property
    def connection_count(self) -> int:
        return len(self._connections)

    async def emit(self, event_type: str, data: Dict = None):
        """Broadcast an event to all connected clients."""
        message = {
            "type": event_type,
            "timestamp": datetime.now().isoformat(),
            **(data or {}),
        }
        dead = []
        for ws in self._connections:
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

    # Convenience methods for common events
    async def plan_generated(self, plan_id: str, plan: Dict):
        await self.emit("plan_generated", {"plan_id": plan_id, "plan": plan})

    async def execution_started(self, plan_id: str):
        await self.emit("execution_started", {"plan_id": plan_id})

    async def tool_called(self, plan_id: str, tool: str, step_progress: str):
        await self.emit("tool_called", {"plan_id": plan_id, "tool": tool, "step": step_progress})

    async def tool_completed(self, plan_id: str, tool: str, result: Dict):
        await self.emit("tool_completed", {"plan_id": plan_id, "tool": tool, "result": result})

    async def execution_completed(self, plan_id: str, summary: str):
        await self.emit("execution_completed", {"plan_id": plan_id, "summary": summary})

    async def execution_failed(self, plan_id: str, error: str):
        await self.emit("execution_failed", {"plan_id": plan_id, "error": error})

    async def drift_detected(self, plan_id: str, message: str):
        await self.emit("drift_detected", {"plan_id": plan_id, "message": message})
