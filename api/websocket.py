"""
WebSocket route for real-time execution updates.
Owns: WS connection, broadcasting, receiving control signals.
"""

import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from datetime import datetime

router = APIRouter()


def _get_deps():
    import context
    return context.cm_agent, context.emitter, context.orchestrator_fsm, context.executor, context.state


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket connection for real-time execution updates.

    Client sends:
    - {"type": "user_message", "content": "...", "session_id": "..."}
    - {"type": "execute_plan", "plan_id": "..."}
    - {"type": "pause_execution", "plan_id": "..."}
    - {"type": "resume_execution", "plan_id": "..."}
    - {"type": "abort_execution", "plan_id": "..."}

    Server sends:
    - Events via EventEmitter (plan_generated, tool_called, etc.)
    """
    await websocket.accept()
    cm_agent, emitter, fsm, executor, state = _get_deps()
    emitter.connect(websocket)

    try:
        # Connection confirmation
        await websocket.send_json({
            "type": "connection_established",
            "message": "Connected to PC Automation Framework",
            "timestamp": datetime.now().isoformat(),
        })

        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "user_message":
                content = data.get("content", "")
                session_id = data.get("session_id")

                # CM Agent response
                cm_reply = await cm_agent.process_message(content, {"session_id": session_id})
                await websocket.send_json({
                    "type": "cm_agent_reply",
                    "content": cm_reply,
                    "timestamp": datetime.now().isoformat(),
                })

                # Record in state
                if session_id:
                    state.add_message(session_id, "user", content)
                    state.add_message(session_id, "assistant", cm_reply)

                # FSM handles planning/routing
                await fsm.handle_user_intent(content, session_id)

            elif msg_type == "execute_plan":
                plan_id = data.get("plan_id")
                if plan_id:
                    asyncio.create_task(executor.execute_plan(plan_id))

            elif msg_type == "pause_execution":
                executor.pause()
                await emitter.emit("execution_paused", {"plan_id": data.get("plan_id")})

            elif msg_type == "resume_execution":
                executor.resume()
                await emitter.emit("execution_resumed", {"plan_id": data.get("plan_id")})

            elif msg_type == "abort_execution":
                executor.abort()

    except WebSocketDisconnect:
        emitter.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        emitter.disconnect(websocket)
