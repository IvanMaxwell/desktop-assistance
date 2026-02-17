# Task List: PC Automation Framework

## Phase 1: Core Infrastructure
- [x] `tools/registry.py`: Tool registry with decorators
- [x] `tools/__init__.py`: Package init with auto-discovery

## Phase 2: Diagnostic Tools (SAFE)
- [x] `tools/diagnostics/system_tools.py` (CPU, RAM, Disk)
- [x] `tools/diagnostics/process_tools.py` (List/detail procs)
- [x] `tools/diagnostics/network_tools.py` (Connectivity, config)
- [x] `tools/diagnostics/file_tools.py` (List/Search/Info)

## Phase 3: Action Tools (MEDIUM/HIGH)
- [x] `tools/actions/file_actions.py` (Organize, large files, temp)
- [x] `tools/actions/process_actions.py` (Kill process)
- [x] `tools/actions/network_actions.py` (Flush DNS)

## Phase 4: External Tools (SAFE)
- [x] `tools/external/web_search.py` (DuckDuckGo, fetch page)
- [x] `tools/external/summarization.py` (Gemini + fallback)

## Phase 5: Agent System
- [x] `agents/cm_agent.py` (Gemini + fallback)
- [x] `agents/cs_agent.py` (Rule-based + Gemini)
- [x] `agents/planner_client.py` (Local GGUF / Cloud / Fallback)

## Phase 6: Orchestrator
- [x] `orchestrator/event_emitter.py` (WebSocket broadcast)
- [x] `orchestrator/state_manager.py` (Session/Plan state)
- [x] `orchestrator/executor.py` (Step execution + drift monitor)

## Phase 7: App Refactor & Integration
- [ ] Refactor `app.py` / `api_server.py` to use modular components
