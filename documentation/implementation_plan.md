# Implementation Plan: Modular Architecture

## Goal
Transition from monolithic `app.py` to modular architecture (Agents, Orchestrator, Tools) as defined in documentation.

## Completed

### 1. Tool System (✅ Done)
| Module | File | Tools |
|--------|------|-------|
| Registry | `tools/registry.py` | Decorator registration, execution, serialisation |
| System | `tools/diagnostics/system_tools.py` | `get_cpu_usage`, `get_memory_usage`, `get_disk_space` |
| Process | `tools/diagnostics/process_tools.py` | `get_running_processes`, `get_process_details` |
| Network | `tools/diagnostics/network_tools.py` | `check_internet_connection`, `get_network_config` |
| Files | `tools/diagnostics/file_tools.py` | `list_files`, `search_files`, `get_file_info` |
| File Actions | `tools/actions/file_actions.py` | `organize_downloads`, `find_large_files`, `clear_temp_files` |
| Proc Actions | `tools/actions/process_actions.py` | `kill_process` |
| Net Actions | `tools/actions/network_actions.py` | `flush_dns` |
| Web | `tools/external/web_search.py` | `web_search`, `fetch_webpage` |
| Summarize | `tools/external/summarization.py` | `summarize_text` |

### 2. Agent System (✅ Done)
| Agent | File | Backend |
|-------|------|---------|
| CM Agent | `agents/cm_agent.py` | Gemini + keyword fallback |
| CS Agent | `agents/cs_agent.py` | Rule-based + Gemini deep eval |
| Planner | `agents/planner_client.py` | Local GGUF / Cloud API / keyword fallback |

### 3. Orchestrator (✅ Done)
| Module | File | Purpose |
|--------|------|---------|
| State Manager | `orchestrator/state_manager.py` | Session & plan tracking |
| Event Emitter | `orchestrator/event_emitter.py` | WebSocket broadcasting |
| Executor | `orchestrator/executor.py` | Step execution + pause/resume/abort + drift monitoring |

## Remaining
- [ ] Refactor `app.py` / `api_server.py` to wire up modular components

## Verification
- Import test: `from tools import discover_tools; discover_tools()`
- Integration: Send chat → Planner → CS eval → Executor → Events via WebSocket
