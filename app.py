"""
PC Automation Framework – Thin App Shell
Imports routers from api/ and wires up all components at startup.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

from utils.constants import APP_TITLE, APP_DESCRIPTION, APP_VERSION
from utils.logging import get_logger

# ── FastAPI app ──────────────────────────────────────────────────────────────
app = FastAPI(title=APP_TITLE, description=APP_DESCRIPTION, version=APP_VERSION)

# Mount static files (frontend)
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# ── Global components (initialised in startup event) ─────────────────────────
import context

logger = get_logger("app")


# ── Register API routers ────────────────────────────────────────────────────
from api.chat import router as chat_router
from api.system import router as system_router
from api.plans import router as plans_router
from api.memory_api import router as memory_router
from api.tools_api import router as tools_router
from api.websocket import router as ws_router

app.include_router(chat_router)
app.include_router(system_router)
app.include_router(plans_router)
app.include_router(memory_router)
app.include_router(tools_router)
app.include_router(ws_router)


# ── Root route ───────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    """Serve the main web interface."""
    return FileResponse("frontend/index.html")


# ── Startup ──────────────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    """Initialise all components once at startup."""
    logger.info("🚀 PC Automation Framework starting…")

    # 1. Tool discovery
    from tools import discover_tools
    discover_tools()

    # 2. Memory
    from memory.manager import MemoryManager
    context.memory = MemoryManager(data_dir="./data")
    logger.info("📦 Memory system ready")

    # 3. Agents
    from agents.cm_agent import CMAgent
    from agents.cs_agent import CSAgent
    from agents.planner_client import PlannerClient

    context.cm_agent = CMAgent()
    context.cs_agent = CSAgent()
    context.planner = PlannerClient()  # auto-detects local model / cloud API / fallback
    logger.info("🤖 Agents initialised")

    # 4. Orchestrator
    from orchestrator.state_manager import StateManager
    from orchestrator.event_emitter import EventEmitter
    from orchestrator.executor import Executor
    from orchestrator.router import SemanticRouter
    from orchestrator.fsm import OrchestratorFSM

    context.state = StateManager()
    context.emitter = EventEmitter()
    context.executor = Executor(state=context.state, emitter=context.emitter, cm_agent=context.cm_agent)

    # Semantic router (loads embedding model if available)
    router = SemanticRouter()

    # FSM wires everything together
    context.orchestrator_fsm = OrchestratorFSM(
        planner=context.planner,
        cs_agent=context.cs_agent,
        executor=context.executor,
        state=context.state,
        emitter=context.emitter,
        router=router,
    )
    logger.info("⚙️ Orchestrator FSM ready")

    logger.info("📡 WebSocket server ready at ws://localhost:8000/ws")
    logger.info("🌐 Web interface at http://localhost:8000")


# ── Entry point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
