"""
Chat & Session API routes.
Owns: send message, get history, create session.
Talks to: CM Agent, Planner, State Manager.
"""

from fastapi import APIRouter
from datetime import datetime

from models.chat import ChatMessage, ChatResponse, MessageHistory, SessionInfo

router = APIRouter()


def _get_deps():
    """Lazy import to avoid circular refs — called per-request."""
    import context
    return context.cm_agent, context.planner, context.state, context.orchestrator_fsm


# ── Session ──────────────────────────────────────────────────────────────────

@router.post("/api/session/create", response_model=SessionInfo)
async def create_session():
    """Create a new user session."""
    _, _, state, _ = _get_deps()
    session_id = state.create_session()
    return SessionInfo(session_id=session_id)


# ── Chat ─────────────────────────────────────────────────────────────────────

@router.post("/api/chat/message", response_model=ChatResponse)
async def send_message(chat_msg: ChatMessage):
    """User sends message → CM Agent processes → Orchestrator generates plan."""
    cm_agent, planner, state, fsm = _get_deps()

    session_id = chat_msg.session_id or state.create_session()

    # Record user message
    state.add_message(session_id, "user", chat_msg.message)

    # CM Agent processes
    cm_reply = await cm_agent.process_message(chat_msg.message, {"session_id": session_id})
    state.add_message(session_id, "assistant", cm_reply)

    # Submit to FSM/orchestrator for planning
    plan_id = await fsm.handle_user_intent(chat_msg.message, session_id)

    return ChatResponse(
        reply=cm_reply,
        plan_id=plan_id,
        timestamp=datetime.now().isoformat(),
    )


@router.get("/api/chat/history")
async def get_chat_history(session_id: str):
    """Get chat history for a session."""
    _, _, state, _ = _get_deps()
    history = state.get_history(session_id)
    return {"messages": history}
