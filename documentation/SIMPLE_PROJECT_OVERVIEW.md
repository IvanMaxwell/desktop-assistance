# PC Automation Framework - Simple Project Overview

## What Is This?

An AI-powered desktop assistant that helps you automate PC tasks through natural language commands.

**Example**: You say *"Organize my downloads folder"* → The system plans the steps → Executes them safely.

---

## How It Works

```
You type command
    ↓
CM Agent understands it
    ↓
Cloud LLM creates plan
    ↓
CS Agent checks safety
    ↓
Orchestrator executes locally
    ↓
Results shown in real-time
```

---

## Architecture (Hybrid Cloud + Local)

### **What Runs in Cloud:**
- **Planner LLM** (fine-tuned DeepSeek 7B)
  - Hosted on Hugging Face Spaces
  - Generates execution plans
  - API: `POST /api/plan`

- **CM Agent** (Gemini API)
  - Handles user communication
  - Monitors execution

- **CS Agent** (Gemini API)
  - Reviews plans for safety
  - Suggests alternatives

### **What Runs on Your PC:**
- **Desktop Application**
  - FastAPI web server
  - Browser UI (localhost:8000)
  - Full file/system access

- **Orchestrator**
  - Routes messages between agents
  - Manages execution state
  - Coordinates tools

- **Executor + Tools**
  - File management
  - Process control
  - System monitoring
  - Network diagnostics

---

## Key Features

### **1. Multi-Agent Coordination**
- **CM Agent**: Your friendly interface
- **CS Agent**: Safety checker ("what could go wrong?")
- **Planner**: Task decomposer (breaks down complex requests)
- **Orchestrator**: Traffic controller (routes everything)

### **2. Safety First**
- Every plan reviewed before execution
- Risk levels: SAFE, MEDIUM, HIGH
- User confirmation for dangerous actions
- Real-time drift detection

### **3. Smart Memory**
- Learns your preferences
- Remembers past interactions
- Adapts to your usage patterns
- Stored locally (privacy preserved)

### **4. Real-Time Updates**
- WebSocket connection
- See execution progress live
- Pause/resume capability
- Error alerts

---

## Technology Stack

### **Backend**
- Python 3.10+
- FastAPI (web framework)
- WebSocket (real-time communication)

### **AI/ML**
- Fine-tuned DeepSeek-R1-Distill-Qwen-7B (Planner)
- Gemini API (CM/CS agents)
- llama-cpp-python (LLM inference)

### **Frontend**
- HTML5 + CSS3 + Vanilla JavaScript
- Brutalist-tech design aesthetic
- Real-time WebSocket client

### **System Access**
- psutil (system monitoring)
- pywin32 (Windows APIs)
- wmi (Windows Management)

---

## File Structure

```
pc-automation-framework/
│
├── 📄 README.md                          # Setup & installation guide
├── 📄 requirements.txt                   # Python dependencies
├── 📄 config.py                          # Configuration settings
├── 📄 .env.example                       # Environment variables template
├── 📄 .gitignore                         # Git ignore file
│
├── 📄 app.py                             # Main application entry point ⭐
│
├── 📁 agents/                            # AI Agents
│   ├── 📄 __init__.py
│   ├── 📄 planner_client.py             # Cloud LLM API client
│   ├── 📄 cm_agent.py                   # Communication & Monitoring Agent (Gemini)
│   └── 📄 cs_agent.py                   # Counterfactual Simulation Agent (Gemini)
│
├── 📁 orchestrator/                      # Core Orchestration Logic
│   ├── 📄 __init__.py
│   ├── 📄 fsm.py                        # Finite State Machine
│   ├── 📄 executor.py                   # Tool execution engine
│   ├── 📄 router.py                     # Semantic router for shortcuts 
│   ├── 📄 state_manager.py              # Session & plan state management
│   └── 📄 event_emitter.py              # Real-time event broadcasting
│
├── 📁 tools/                             # Tool System
│   ├── 📄 __init__.py
│   ├── 📄 registry.py                   # Tool registration & validation ⭐
│   │
│   ├── 📁 diagnostics/                  # Read-Only Tools (SAFE)
│   │   ├── 📄 __init__.py
│   │   ├── 📄 system_tools.py          # sys.get_info, perf.cpu_mem_snapshot
│   │   ├── 📄 network_tools.py         # net.check_connection, net.get_config
│   │   ├── 📄 process_tools.py         # get_running_processes, get_process_details
│   │   ├── 📄 file_tools.py            # fs.list_dir, fs.file_exists, search_files
│   │   └── 📄 performance_tools.py     # get_cpu_usage, get_memory_usage
│   │
│   ├── 📁 actions/                      # Active Tools (MEDIUM/HIGH)
│   │   ├── 📄 __init__.py
│   │   ├── 📄 file_actions.py          # organize_downloads, delete_file, bulk_rename
│   │   ├── 📄 process_actions.py       # proc.kill, proc.restart
│   │   ├── 📄 network_actions.py       # net.flush_dns, net.reset_adapter
│   │   ├── 📄 service_actions.py       # service.start, service.stop
│   │   └── 📄 cleanup_actions.py       # disk.cleanup, clear_temp_files
│   │
│   └── 📁 external/                     # External API Tools
│       ├── 📄 __init__.py
│       ├── 📄 web_search.py            # Web search integration
│       ├── 📄 summarization.py         # Text summarization
│       ├── 📄 email_tools.py           # Gmail API integration
│       └── 📄 calendar_tools.py        # Google Calendar API
│
├── 📁 memory/                            # Memory & Learning System ⭐
│   ├── 📄 __init__.py
│   ├── 📄 manager.py                    # Main memory manager
│   ├── 📄 user_preferences.py           # Preference schemas & helpers
│   ├── 📄 storage.py                    # Storage backends (JSON, SQLite, Cache)
│   └── 📄 learning.py                   # Pattern detection & learning
│
├── 📁 api/                               # FastAPI Routes
│   ├── 📄 __init__.py
│   ├── 📄 chat.py                       # Chat endpoints
│   ├── 📄 system.py                     # System status endpoints
│   ├── 📄 plans.py                      # Plan management endpoints
│   ├── 📄 memory.py                     # Memory/preferences endpoints
│   ├── 📄 tools_api.py                  # Tools listing endpoint
│   └── 📄 websocket.py                  # WebSocket handler ⭐
│
├── 📁 frontend/                          # Web Interface (UI) ⭐
│   ├── 📄 index.html                    # Main HTML page
│   ├── 📄 styles.css                    # Brutalist-tech styling
│   └── 📄 app.js                        # Client-side JavaScript
│
├── 📁 models/                            # Data Models (Pydantic)
│   ├── 📄 __init__.py
│   ├── 📄 chat.py                       # ChatMessage, ChatResponse
│   ├── 📄 plan.py                       # Plan, PlanStep, PlanStatus
│   ├── 📄 tool.py                       # Tool, ToolParameter, RiskLevel
│   └── 📄 system.py                     # SystemStatus, AgentStatus
│
├── 📁 utils/                             # Utility Functions
│   ├── 📄 __init__.py
│   ├── 📄 logging.py                    # Logging configuration
│   ├── 📄 validation.py                 # Input validation helpers
│   ├── 📄 formatting.py                 # Output formatting
│   └── 📄 constants.py                  # Constants & enums
│
├── 📁 data/                              # Local Data Storage
│   ├── 📄 user_memory.json              # User memory data
│   ├── 📄 preferences.json              # User preferences
│   ├── 📄 system_context.json           # System context
│   ├── 📄 execution_history.json        # Execution history
│   └── 📄 memory.db                     # SQLite database
│
├── 📁 logs/                              # Application Logs
│   ├── 📄 app.log                       # Main application log
│   ├── 📄 execution.log                 # Execution logs
│   └── 📄 error.log                     # Error logs
│
├── 📁 tests/                             # Unit Tests
│   ├── 📄 __init__.py
│   ├── 📄 test_agents.py                # Test agents
│   ├── 📄 test_orchestrator.py          # Test orchestration
│   ├── 📄 test_tools.py                 # Test tool execution
│   ├── 📄 test_memory.py                # Test memory system
│   └── 📄 test_api.py                   # Test API endpoints
│
├── 📁 scripts/                           # Utility Scripts
│   ├── 📄 setup.py                      # Setup/installation script
│   ├── 📄 build_installer.py            # PyInstaller build script
│   └── 📄 cleanup_data.py               # Data cleanup utility
│
├── 📁 documentation/                              # Documentation
│   ├── 📄 README.md           # Prompt for confusing part like tools,data,what app can do (10K+ words)
│   ├── 📄 SIMPLE_PROJECT_OVERVIEW.md    # Simple explanation
│   ├── 📄 MEMORY_INTEGRATION_GUIDE.md   # Memory system guide
│   ├── 📄 TOOL_DEVELOPMENT_GUIDE.md     # tool description
│   └── 📄 DEPLOYMENT_GUIDE.md           # Deployment instructions and docs
│
└──

```

---

## User Flow

### **Installation**
1. Download installer (50MB)
2. Run setup
3. Enter Gemini API key (one-time)
4. App starts automatically
5. Browser opens to localhost:8000

### **Usage**
1. Type command in chat: *"Check my CPU usage"*
2. CM Agent responds: *"I'll check your CPU now..."*
3. See plan generated with steps
4. CS Agent reviews for safety if confidence is low 
5. Watch execution in real-time
6. Get results and summary

### **Memory Learning**
- System remembers: "User prefers downloads organized by date"
- Next time: Automatically uses that preference
- Stored locally in `data/user_memory.json`

---
### **sematic routing**
- use embbeding to find the best tool for the job
- use cosine similarity to find the best tool for the job
- use vector database to store the tool embeddings
- use sentence transformer [allminiLMV12 V2] to generate embeddings
---

## Safety Features

### **Risk Assessment**
```python
# Before execution:
if plan.has_dangerous_keywords():
    cs_agent.evaluate()  # "What could go wrong?"

if risk_level == "HIGH":
    require_user_confirmation()
```

### **Execution Monitoring**
```python
# During execution:
cm_agent.watch_for_drift()

if unexpected_error:
    pause_execution()
    alert_user()
```

### **Rollback Capability**
- File operations can be undone
- System changes logged
- Restore points before major actions

---

## Memory System

### **What It Remembers**
- User preferences (example:organize by date vs by type)
- Frequent commands
- System context (OS, typical CPU usage, etc.)
- Past successful plans

### **How It's Stored**
```json
{
  "user_id": "local-user",
  "preferences": {
    "file_organization": "by_date",
    "confirmation_level": "medium_and_high_only"
  },
  "context": {
    "os": "Windows 11",
    "typical_cpu": "30-40%",
    "typical_memory": "8GB / 16GB"
  },
  "history": [
    {
      "command": "organize downloads",
      "timestamp": "2026-02-15T10:30:00",
      "success": true
    }
  ]
}
```

### **Memory Usage**
```python
# When planning:
planner.generate_plan(
    intent="organize files",
    context=memory.get_user_context(),  # ← Includes preferences
    tools=available_tools
)

# Result: Plan uses user's preferred method automatically
```

---

## API Endpoints

### **Desktop App (localhost:8000)**
- `GET /` - Web interface
- `POST /api/chat/message` - Send command
- `GET /api/system/status` - System info
- `WS /ws` - Real-time updates

### **Cloud Planner API**
- `POST /api/plan` - Generate execution plan
  - Input: intent, tools, context, memory
  - Output: confidence, steps, reasoning

---

## Configuration

### **Environment Variables**
```bash
# Required
GEMINI_API_KEY=your_key_here

# Optional
PLANNER_API_URL=https://your-planner.hf.space
LOG_LEVEL=INFO
ENABLE_MEMORY=true
```

### **User Settings**
```json
{
  "auto_execute_safe_tools": true,
  "require_confirmation": "medium_and_high",
  "save_history": true,
  "theme": "dark"
}
```

---

## Development Roadmap

### **Phase 1: Core (Current)**
- ✅ orchestrator 
- ✅ Multi-agent architecture
- ✅ Intergrate tool system
- 🔄 Memory system (in progress)

### **Phase 2: Enhancement**
- ⏳ Advanced file operations
- ⏳ Browser automation
- ⏳ Email/calendar integration
- ⏳ Voice commands

### **Phase 3: Intelligence**
- ⏳ Learning from corrections
- ⏳ Proactive suggestions
- ⏳ Context-aware automation
- ⏳ Plugin system

### **Phase 4: Polish**
- ⏳ Mobile companion app
- ⏳ Multi-platform support
- ⏳ Team collaboration features
- ⏳ Enterprise deployment

---

## Use Cases

### **For Students**
- Organize research papers
- Manage project files
- Monitor system resources
- Automate backups

### **For Developers**
- Kill stuck processes
- Clean temp files
- Monitor build processes
- Organize code repositories

### **For General Users**
- Clean up downloads
- Find large files
- Check system health
- Automate routine tasks

---

## Performance Expectations

### **Response Times**
- Simple commands: 1-2 seconds
- Complex planning: 2-4 seconds
- File operations: Instant
- Web search: 2-3 seconds

### **Resource Usage**
- RAM: ~200MB (app only)
- CPU: <5% when idle
- Disk: ~100MB installation
- Network: Only for API calls

---

## Privacy & Security

### **Data Privacy**
- All files stay on your PC
- Only plan text sent to cloud
- No file contents uploaded
- Memory stored locally

### **Security**
- Sandboxed tool execution
- No arbitrary code execution
- User confirmation for risky actions
- Audit logs for all operations

---

## Comparison with Alternatives

| Feature | Our System | Jarvis-style | ChatGPT + Plugins |
|---------|-----------|--------------|-------------------|
| Local file access | ✅ Full | ✅ Full | ❌ None |
| Safety review | ✅ CS Agent | ❌ Manual | ⚠️ Limited |
| Real-time monitoring | ✅ CM Agent | ❌ None | ❌ None |
| Lightweight | ✅ 50MB | ❌ 7GB+ | ✅ Browser only |
| Privacy | ✅ Local | ✅ Local | ❌ Cloud |
| Multi-agent | ✅ 4 agents | ❌ Single | ⚠️ Limited |

---

## Getting Started

### **For Users**
1. Download from releases page
2. Install and configure
3. Start using natural language commands

### **For Developers**
1. Clone repository
2. `pip install -r requirements.txt`
3. Set environment variables
4. `python app.py`
5. Visit `localhost:8000`

---

## Troubleshooting

### **Common Issues**

**"Cannot connect to Planner API"**
- Check internet connection
- Verify PLANNER_API_URL is correct
- Check Hugging Face Space is running

**"Gemini API error"**
- Verify GEMINI_API_KEY is set
- Check API key is valid
- Ensure API quota not exceeded

**"Permission denied for file operations"**
- Run as administrator (Windows)
- Check file permissions
- Disable antivirus temporarily

---

## Contributing

We welcome contributions! Focus areas:
- New tool implementations
- UI/UX improvements
- Documentation
- Bug fixes
- Feature requests

---

## Support

- GitHub Issues: Report bugs
- Discussions: Feature requests
- Email: support@example.com

---

## Acknowledgments

- DeepSeek for base LLM
- Google for Gemini API
- Hugging Face for hosting
- Open source community

---

**Version**: 2.0.0  
**Last Updated**: February 2026  
**Status**: Active Development

---
