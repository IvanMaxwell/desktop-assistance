# 📝 Three Essential Prompts

---

## PROMPT 1: Tool Development Guide

```
CONTEXT: PC Automation Framework - Tool Development

WHAT ARE TOOLS:
Tools are Python functions that the system can execute to interact with the PC. Each tool performs a specific action like checking CPU usage, organizing files, or killing processes.

TOOL CATEGORIES NEEDED:

1. DIAGNOSTICS (SAFE - Read-only)
   - System monitoring: get_cpu_usage, get_memory_usage, get_disk_space
   - Process info: get_running_processes, get_process_details, search_processes
   - File operations: list_files, search_files, file_exists, get_file_info
   - Network info: check_connection, get_network_config, test_speed
   - Performance: get_system_health, get_startup_programs

2. FILE MANAGEMENT (MEDIUM - Reversible)
   - Organization: organize_downloads, organize_by_type, organize_by_date
   - Search: find_duplicate_files, find_large_files, search_by_extension
   - Cleanup: clear_temp_files, delete_old_files
   - Batch operations: bulk_rename_files, move_files_batch

3. PROCESS CONTROL (HIGH - Potentially dangerous)
   - Management: kill_process, restart_process
   - Monitoring: get_process_memory, get_process_cpu

4. SYSTEM ACTIONS (MEDIUM/HIGH)
   - Network: flush_dns, reset_network_adapter
   - Services: start_service, stop_service, restart_service
   - Cleanup: disk_cleanup, clear_cache

5. EXTERNAL INTEGRATION (SAFE)
   - Web: web_search, fetch_webpage, summarize_url
   - Communication: send_email, create_calendar_event
   - Productivity: create_reminder, generate_report

HOW TO CREATE A TOOL:

Step 1: Choose risk level
- SAFE: Read-only, no changes (system info, file listing)
- MEDIUM: Reversible changes (rename files, flush DNS)
- HIGH: Dangerous actions (delete files, kill processes)

Step 2: Use the decorator pattern
```python
from tools.registry import registry

@registry.register(risk_level="SAFE", category="performance")
def get_cpu_usage(process_name: Optional[str] = None) -> dict:
    """
    Get CPU usage percentage
    
    Args:
        process_name: Optional process name to check specific process
    
    Returns:
        {"status": "success", "data": {"cpu_percent": 45.2}}
    """
    try:
        import psutil
        
        if process_name:
            # Find process by name
            for proc in psutil.process_iter(['name', 'cpu_percent']):
                if proc.info['name'] == process_name:
                    return {
                        "status": "success",
                        "data": {
                            "process": process_name,
                            "cpu_percent": proc.info['cpu_percent']
                        }
                    }
            return {"status": "error", "message": "Process not found"}
        else:
            # System-wide CPU usage
            cpu = psutil.cpu_percent(interval=1)
            return {
                "status": "success",
                "data": {"cpu_percent": cpu}
            }
    except Exception as e:
        return {"status": "error", "message": str(e)}
```

Step 3: Output format (ALWAYS follow this)
```python
# Success
{
    "status": "success",
    "data": {...},          # The actual result
    "message": "Optional"   # Human-readable message
}

# Error
{
    "status": "error",
    "message": "Error description"
}
```

Step 4: Add to appropriate file
- SAFE tools → tools/diagnostics/
- MEDIUM/HIGH tools → tools/actions/

TOOL REQUIREMENTS:
1. Must have docstring explaining what it does
2. Must specify parameter types (type hints)
3. Must handle errors with try/except
4. Must return standard format (status, data/message)
5. Must be idempotent when possible (running twice = same result)
6. Must validate inputs
7. Must not run arbitrary code from user input

TOOLS NEEDED BY PRIORITY:

HIGH PRIORITY (Core functionality):
- get_cpu_usage
- get_memory_usage
- get_running_processes
- get_disk_space
- check_internet_connection
- list_files
- search_files
- organize_downloads

MEDIUM PRIORITY (Enhanced features):
- kill_process
- find_duplicate_files
- clear_temp_files
- flush_dns
- get_network_config
- get_process_details
- bulk_rename_files

LOW PRIORITY (Advanced features):
- web_search
- send_email
- create_calendar_event
- summarize_text
- translate_text

EXAMPLE: Complete tool with all best practices:

```python
from pathlib import Path
from typing import Optional, List
from tools.registry import registry

@registry.register(risk_level="MEDIUM", category="files")
def organize_downloads(
    method: str = "by_type",
    dry_run: bool = False
) -> dict:
    """
    Organize downloads folder by type or date
    
    Args:
        method: "by_type" or "by_date"
        dry_run: If True, show what would happen without doing it
    
    Returns:
        Success: {"status": "success", "data": {"moved": 15, "created_folders": 3}}
        Error: {"status": "error", "message": "..."}
    """
    try:
        # Validate inputs
        if method not in ["by_type", "by_date"]:
            return {
                "status": "error",
                "message": f"Invalid method: {method}. Use 'by_type' or 'by_date'"
            }
        
        # Get downloads folder
        downloads = Path.home() / "Downloads"
        if not downloads.exists():
            return {"status": "error", "message": "Downloads folder not found"}
        
        # Get all files
        files = [f for f in downloads.iterdir() if f.is_file()]
        
        if method == "by_type":
            organized = _organize_by_type(files)
        else:
            organized = _organize_by_date(files)
        
        if dry_run:
            return {
                "status": "success",
                "data": {
                    "would_move": len(files),
                    "would_create_folders": len(organized),
                    "preview": organized
                }
            }
        
        # Actually move files
        moved = 0
        created = 0
        
        for folder, file_list in organized.items():
            target_dir = downloads / folder
            if not target_dir.exists():
                target_dir.mkdir()
                created += 1
            
            for file in file_list:
                file.rename(target_dir / file.name)
                moved += 1
        
        return {
            "status": "success",
            "data": {
                "moved": moved,
                "created_folders": created,
                "organization": method
            },
            "message": f"Organized {moved} files into {created} folders"
        }
    
    except PermissionError:
        return {
            "status": "error",
            "message": "Permission denied. Run as administrator."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Unexpected error: {str(e)}"
        }

def _organize_by_type(files: List[Path]) -> dict:
    """Helper function to group files by extension"""
    type_map = {
        ".pdf": "Documents", ".docx": "Documents", ".txt": "Documents",
        ".jpg": "Images", ".png": "Images", ".gif": "Images",
        ".mp4": "Videos", ".avi": "Videos",
        ".mp3": "Music", ".wav": "Music",
        ".zip": "Archives", ".rar": "Archives"
    }
    
    organized = {}
    for file in files:
        ext = file.suffix.lower()
        folder = type_map.get(ext, "Other")
        
        if folder not in organized:
            organized[folder] = []
        organized[folder].append(file)
    
    return organized
```

TESTING YOUR TOOL:
```python
# Test it directly
result = organize_downloads(method="by_type", dry_run=True)
print(result)

# Expected output:
# {
#   "status": "success",
#   "data": {
#     "would_move": 23,
#     "would_create_folders": 4,
#     "preview": {"Documents": [...], "Images": [...]}
#   }
# }
```

COMMON MISTAKES TO AVOID:
1. ❌ Not handling exceptions → Always use try/except
2. ❌ Inconsistent output format → Always return {"status", "data"/"message"}
3. ❌ No input validation → Always check parameters
4. ❌ Running shell commands directly → Use Python libraries instead
5. ❌ Not setting risk level correctly → Be conservative
6. ❌ No dry_run option for destructive actions → Always provide preview
7. ❌ Unclear error messages → Be specific about what went wrong

Start by implementing the HIGH PRIORITY tools first. Test each tool individually before integrating into the system.
```

---

## PROMPT 2: Application Capabilities

```
CONTEXT: PC Automation Framework - What Can It Do?

OVERVIEW:
This is an AI-powered desktop assistant that automates PC tasks through natural language commands. It uses multi-agent architecture for intelligent, safe task execution.

CORE CAPABILITIES:

1. SYSTEM MONITORING & DIAGNOSTICS
   What: Real-time monitoring of PC health and performance
   Examples:
   - "What's my CPU usage?"
   - "Show me top 5 processes using the most memory"
   - "Check my disk space"
   - "Is my internet working?"
   - "What's my system temperature?"
   
   Technical: Uses psutil, wmi, pywin32 to access system metrics
   Risk: SAFE (read-only)

2. FILE MANAGEMENT & ORGANIZATION
   What: Intelligent file organization and cleanup
   Examples:
   - "Organize my downloads folder by type"
   - "Find all duplicate files in Documents"
   - "Find files larger than 100MB"
   - "Delete files older than 30 days in Downloads"
   - "Rename all photos to include date"
   - "Move all PDFs to a Documents folder"
   
   Technical: Uses pathlib, os, shutil for file operations
   Risk: MEDIUM (reversible) to HIGH (deletion)

3. PROCESS MANAGEMENT
   What: Monitor and control running applications
   Examples:
   - "What applications are running?"
   - "Close all Chrome instances"
   - "Kill the process using most CPU"
   - "Restart Explorer.exe"
   - "Show me what's using my GPU"
   
   Technical: Uses psutil for process control
   Risk: HIGH (can crash applications)

4. NETWORK DIAGNOSTICS & FIXES
   What: Troubleshoot and fix network issues
   Examples:
   - "Why is my internet slow?"
   - "Flush DNS cache"
   - "Reset network adapter"
   - "Test connection to google.com"
   - "Show my IP address"
   - "What's my network speed?"
   
   Technical: Uses socket, subprocess for network operations
   Risk: MEDIUM (temporary disconnection possible)

5. SYSTEM MAINTENANCE
   What: Keep system running smoothly
   Examples:
   - "Clean up temporary files"
   - "Clear browser cache"
   - "Run disk cleanup"
   - "Check for startup programs"
   - "Optimize disk space"
   
   Technical: Uses OS-specific cleanup utilities
   Risk: MEDIUM (removes files)

6. INTELLIGENT SEARCH & DISCOVERY
   What: Find information on PC or web
   Examples:
   - "Find all Python files in my projects folder"
   - "Search for 'budget' in file names"
   - "Where did I save that PDF about machine learning?"
   - "Search the web for Python tutorials"
   - "Find recently modified Word documents"
   
   Technical: Uses file system search + web search APIs
   Risk: SAFE (read-only)

7. CONTENT PROCESSING
   What: Analyze and summarize information
   Examples:
   - "Summarize this article [URL]"
   - "Extract text from this PDF"
   - "Translate this text to Spanish"
   - "What are the key points in this document?"
   
   Technical: Uses LLM APIs (Gemini) for processing
   Risk: SAFE

8. PRODUCTIVITY AUTOMATION
   What: Automate repetitive tasks
   Examples:
   - "Send an email to [person] about [topic]"
   - "Create a calendar event for tomorrow at 3pm"
   - "Set a reminder for 2 hours from now"
   - "Generate a report from this data"
   
   Technical: Uses Gmail API, Google Calendar API
   Risk: MEDIUM (sends messages/creates events)

9. MULTI-STEP TASK EXECUTION
   What: Execute complex workflows automatically
   Examples:
   - "Organize my desktop, then find large files, then clean temp files"
   - "Check system health, kill heavy processes, then restart Chrome"
   - "Backup my documents to external drive, then clear downloads"
   
   Technical: Planner LLM breaks down into steps, executes sequentially
   Risk: Varies by step

10. LEARNING & ADAPTATION
    What: Learns your preferences over time
    Examples:
    - System remembers you prefer organizing files by date
    - Learns your typical CPU usage patterns
    - Adapts confirmation requirements based on your habits
    - Suggests actions based on past behavior
    
    Technical: Memory system stores preferences and patterns
    Risk: SAFE (passive learning)

UNIQUE CAPABILITIES (What others don't have):

1. COUNTERFACTUAL SIMULATION (CS Agent)
   - Before executing, asks "what could go wrong?"
   - Simulates potential outcomes
   - Suggests safer alternatives
   - Prevents mistakes before they happen
   
   Example:
   User: "Delete all .tmp files"
   CS Agent: "Warning: This includes temporary files from running applications. 
              Could cause data loss. Alternative: Only delete .tmp files older than 7 days?"

2. REAL-TIME EXECUTION MONITORING (CM Agent)
   - Watches execution as it happens
   - Detects when something goes wrong
   - Automatically pauses on unexpected behavior
   - Notifies user immediately
   
   Example:
   Executing: "Organize downloads"
   Step 2 fails: "Permission denied"
   CM Agent: *pauses execution* "Step 2 failed. Need admin rights. Resume with admin or abort?"

3. MEMORY & PERSONALIZATION
   - Remembers your preferences
   - Learns from corrections
   - Adapts to your PC's normal state
   - Suggests based on patterns
   
   Example:
   First time: "How do you want files organized?"
   Second time: Automatically uses your preference
   After 10 times: "I noticed you always organize by date. Should I make this the default?"

4. HYBRID CLOUD + LOCAL ARCHITECTURE
   - Planning intelligence in cloud (no heavy model download)
   - Execution happens locally (full PC access)
   - Privacy preserved (files never leave PC)
   - Always up-to-date (cloud model updated for everyone)

WHAT IT CANNOT DO (Important Limitations):

1. Cannot access files in other user accounts (security restriction)
2. Cannot bypass UAC/admin permissions (by design)
3. Cannot modify system files (safety restriction)
4. Cannot access external drives without permission
5. Cannot perform actions requiring physical interaction (restart PC hardware)
6. Cannot access encrypted or password-protected files
7. Cannot undo all actions (some are permanent, like deletion)

TARGET USE CASES:

1. Students
   - Organize research papers and notes
   - Find lecture recordings and PDFs
   - Clean up project files
   - Monitor system during coding sessions

2. Developers
   - Kill stuck processes
   - Find large build artifacts
   - Clean temp files
   - Monitor resource usage during development

3. General Users
   - Organize downloads
   - Find lost files
   - Speed up slow PC
   - Fix basic issues without tech knowledge

4. Power Users
   - Automate repetitive workflows
   - Batch file operations
   - System maintenance automation
   - Custom task sequences

TECHNICAL APPROACH:
- Natural language → Planner LLM → Structured plan → Safety check → Execution → Monitoring
- All dangerous actions require confirmation
- Real-time feedback on every step
- Memory of past interactions for better future performance

This system bridges the gap between simple voice assistants (no PC access) and complex automation tools (require coding knowledge).
```

---

## PROMPT 3: Fine-tuning Data for Planner LLM

```
CONTEXT: Fine-tuning Data Requirements for Planner LLM

WHAT IS THE PLANNER LLM:
The Planner LLM is a fine-tuned DeepSeek-R1-Distill-Qwen-7B model that takes user intent and generates structured execution plans with specific tool calls and parameters.

INPUT FORMAT (What Planner receives):
```json
{
  "user_intent": "Organize my downloads folder",
  "available_tools": [
    "list_files", "move_file", "create_folder", 
    "get_file_info", "organize_downloads"
  ],
  "system_context": {
    "os": "Windows 11",
    "typical_cpu": "35%",
    "user_preferences": {
      "file_organization": "by_date"
    }
  }
}
```

OUTPUT FORMAT (What Planner generates):
```json
{
  "confidence": 0.92,
  "reasoning": "User wants files organized. Based on preferences, organizing by date. Will first list files, then organize.",
  "steps": [
    {
      "tool": "list_files",
      "parameters": {
        "directory": "~/Downloads"
      },
      "description": "List all files in Downloads folder"
    },
    {
      "tool": "organize_downloads",
      "parameters": {
        "method": "by_date",
        "dry_run": false
      },
      "description": "Organize files by modification date"
    }
  ]
}
```

TRAINING DATA REQUIREMENTS:

1. DATA FORMAT:
Each training example should be in instruction-response format:

```json
{
  "instruction": "You are a task planning AI for PC automation. Given user intent, available tools, and system context, generate a detailed execution plan in JSON format.\n\nUser Intent: {user_intent}\nAvailable Tools: {tools}\nSystem Context: {context}\n\nGenerate plan:",
  
  "response": "{\"confidence\": 0.92, \"reasoning\": \"...\", \"steps\": [...]}"
}
```

2. CATEGORIES OF TRAINING DATA NEEDED:

A. SIMPLE COMMANDS (30% of dataset)
   Single-step tasks that map directly to one tool
   
   Examples:
   - "Check my CPU usage" → get_cpu_usage()
   - "List running processes" → get_running_processes()
   - "Show disk space" → get_disk_space()
   
   Why: Teach model to recognize simple mappings

B. MULTI-STEP TASKS (40% of dataset)
   Complex tasks requiring multiple tools in sequence
   
   Examples:
   - "Organize downloads and find large files"
     → list_files() → organize_downloads() → find_large_files()
   
   - "Fix slow internet"
     → check_connection() → flush_dns() → reset_adapter()
   
   Why: Teach model task decomposition

C. CONDITIONAL LOGIC (15% of dataset)
   Tasks that require decision-making
   
   Examples:
   - "Close Chrome if using more than 1GB RAM"
     → get_process_memory("chrome") → IF > 1GB → kill_process("chrome")
   
   Why: Teach model conditional reasoning

D. ERROR HANDLING (10% of dataset)
   Tasks with fallback strategies
   
   Examples:
   - "Clean temp files, if permission denied, suggest run as admin"
     → clear_temp_files() → IF error → suggest_admin()
   
   Why: Teach model graceful error handling

E. CONTEXT-AWARE PLANNING (5% of dataset)
   Tasks that use system context and user preferences
   
   Examples:
   - User prefers organization by date
     "Organize files" → automatically use by_date method
   
   Why: Teach model to use context

3. EXAMPLE TRAINING ENTRIES:

EXAMPLE 1 - Simple:
```json
{
  "instruction": "You are a task planning AI...\n\nUser Intent: What's my CPU usage?\nAvailable Tools: [get_cpu_usage, get_memory_usage, get_processes]\nSystem Context: {os: Windows 11}\n\nGenerate plan:",
  
  "response": "{\"confidence\": 0.98, \"reasoning\": \"User wants CPU usage. Single tool call needed.\", \"steps\": [{\"tool\": \"get_cpu_usage\", \"parameters\": {}, \"description\": \"Get current CPU usage percentage\"}]}"
}
```

EXAMPLE 2 - Multi-step:
```json
{
  "instruction": "You are a task planning AI...\n\nUser Intent: Organize my downloads and delete old files\nAvailable Tools: [list_files, organize_downloads, delete_old_files, get_file_info]\nSystem Context: {os: Windows 11, preferences: {organization: by_type}}\n\nGenerate plan:",
  
  "response": "{\"confidence\": 0.87, \"reasoning\": \"Two-part task: organize first, then delete old files. Using user's preference for organization by type.\", \"steps\": [{\"tool\": \"list_files\", \"parameters\": {\"directory\": \"~/Downloads\"}, \"description\": \"List files in Downloads\"}, {\"tool\": \"organize_downloads\", \"parameters\": {\"method\": \"by_type\", \"dry_run\": false}, \"description\": \"Organize files by type per user preference\"}, {\"tool\": \"delete_old_files\", \"parameters\": {\"directory\": \"~/Downloads\", \"days\": 30, \"dry_run\": false}, \"description\": \"Delete files older than 30 days\"}]}"
}
```

EXAMPLE 3 - Conditional:
```json
{
  "instruction": "You are a task planning AI...\n\nUser Intent: Kill Chrome if it's using too much memory\nAvailable Tools: [get_process_memory, kill_process, get_running_processes]\nSystem Context: {os: Windows 11, typical_memory: 8GB}\n\nGenerate plan:",
  
  "response": "{\"confidence\": 0.82, \"reasoning\": \"Need to check Chrome's memory usage first, then conditionally kill if above threshold (>1GB is excessive).\", \"steps\": [{\"tool\": \"get_process_memory\", \"parameters\": {\"process_name\": \"chrome.exe\"}, \"description\": \"Check Chrome's memory usage\"}, {\"tool\": \"kill_process\", \"parameters\": {\"process_name\": \"chrome.exe\", \"condition\": \"memory > 1GB\"}, \"description\": \"Kill Chrome if using more than 1GB RAM\"}]}"
}
```

4. DATASET SIZE RECOMMENDATIONS:

Minimum: 1,000 examples
- 300 simple (single-step)
- 400 multi-step
- 150 conditional
- 100 error handling
- 50 context-aware

Recommended: 5,000 examples
- 1,500 simple
- 2,000 multi-step
- 750 conditional
- 500 error handling
- 250 context-aware

Ideal: 10,000+ examples
- More diversity in phrasing
- More edge cases
- More tool combinations
- Better generalization

5. DATA GENERATION STRATEGY:

OPTION A - Manual Creation (High quality, time-consuming)
- Manually write user intents
- Manually create corresponding plans
- Ensures correctness
- 50-100 examples per day

OPTION B - GPT-4 Generation (Fast, needs validation)
- Use GPT-4 to generate training data
- Provide examples and templates
- Review and correct outputs
- 500-1000 examples per day

OPTION C - Hybrid (Best approach)
- GPT-4 generates initial data
- Manual review and correction
- Add edge cases manually
- 200-300 high-quality examples per day

6. PROMPT FOR GPT-4 TO GENERATE TRAINING DATA:

```
Generate 50 training examples for fine-tuning a task planning LLM.

Format:
{
  "user_intent": "Natural language command",
  "available_tools": ["tool1", "tool2", "tool3"],
  "expected_plan": {
    "confidence": 0.XX,
    "reasoning": "Why this plan",
    "steps": [{"tool": "...", "parameters": {...}, "description": "..."}]
  }
}

Available tools:
- get_cpu_usage(process_name: optional) - Get CPU usage
- get_memory_usage(process_name: optional) - Get RAM usage
- get_running_processes(sort_by: str, limit: int) - List processes
- kill_process(process_name: str, pid: int) - Kill a process
- list_files(directory: str) - List files in directory
- organize_downloads(method: str, dry_run: bool) - Organize downloads folder
- find_duplicate_files(directory: str) - Find duplicate files
- delete_old_files(directory: str, days: int) - Delete old files
- check_connection(host: str) - Test internet connection
- flush_dns() - Clear DNS cache
- reset_adapter(adapter_name: str) - Reset network adapter

Categories to cover:
- 20 simple single-step tasks
- 20 multi-step tasks (2-4 steps)
- 10 conditional tasks

Vary the phrasing of user intents (casual, technical, specific, vague).
```

7. DATA VALIDATION CHECKLIST:

For each training example:
- ✅ User intent is clear and realistic
- ✅ Tools used actually exist in registry
- ✅ Parameters match tool signatures
- ✅ Steps are in logical order
- ✅ Confidence score is reasonable (0.7-0.95)
- ✅ Reasoning explains the plan
- ✅ No hallucinated tools or parameters
- ✅ JSON is valid and parseable

8. FINE-TUNING PROCESS:

Step 1: Prepare dataset
- Create training.jsonl (80% of data)
- Create validation.jsonl (10% of data)
- Create test.jsonl (10% of data)

Step 2: Fine-tune model
- Use LoRA or QLoRA for efficient training
- Train for 3-5 epochs
- Monitor validation loss
- Save checkpoints

Step 3: Evaluate
- Test on held-out test set
- Measure: Plan accuracy, tool selection accuracy, parameter correctness
- Iterate based on failures

Step 4: Deploy
- Convert to GGUF format
- Upload to Hugging Face
- Expose via API

This data will teach the Planner LLM to:
1. Understand natural language intents
2. Select appropriate tools
3. Order steps logically
4. Set parameters correctly
5. Handle edge cases
6. Use system context
7. Respect user preferences

Start with 1,000 high-quality examples, then expand based on failure analysis.
```

---

CONTEXT: PC Automation Framework - API, Models & Utils Folders

Three support folders that keep the codebase organized and clean.
Here is the purpose, responsibility, and creation rules for each.

════════════════════════════════════
1. 📁 api/ — FastAPI Route Handlers
════════════════════════════════════

PURPOSE:
Splits all API endpoints out of app.py into separate focused files.
app.py only imports and registers routers from here.
Each file owns one specific domain of the application.

RESPONSIBILITY OF EACH FILE:

api/chat.py
- Owns all user communication endpoints
- Handles: send message, get history, create session
- Talks to: CM Agent, Planner, State Manager

api/system.py
- Owns all system status endpoints
- Handles: get status, list tools, health check, agent status
- Talks to: Orchestrator, Tool Registry

api/plans.py
- Owns all plan management endpoints
- Handles: get plan, execute, pause, resume, abort, list plans
- Talks to: Orchestrator, State Manager

api/memory.py
- Owns all memory and preference endpoints
- Handles: get preferences, update preferences, get history,
  get stats, clear history, learn from correction
- Talks to: Memory Manager

api/tools_api.py
- Owns tool discovery endpoints
- Handles: list all tools, list by category, list by risk level
- Talks to: Tool Registry

api/websocket.py
- Owns the WebSocket connection
- Handles: real-time connection, broadcasting execution events,
  receiving pause/resume/abort signals from browser
- Talks to: All components via event broadcasting

CREATION RULES:
- Every file must have its own APIRouter instance
- Every file is imported and registered in app.py with a prefix
- No file should directly import from another api/ file
- No business logic here, only routing and request handling
- All inputs and outputs must use models from models/ folder

════════════════════════════════════
2. 📁 models/ — Pydantic Data Models
════════════════════════════════════

PURPOSE:
Defines the exact shape of all data flowing through the app.
Every API request body and response must have a model here.
Provides automatic validation, type checking, and documentation.

RESPONSIBILITY OF EACH FILE:

models/chat.py
- Defines: ChatMessage, ChatResponse, MessageHistory, SessionHistory
- Used by: api/chat.py for all chat endpoints
- Contains: message content, session IDs, timestamps, roles

models/plan.py
- Defines: Plan, PlanStep, PlanStatus
- Used by: api/plans.py, orchestrator, agents
- Contains: plan ID, steps, confidence score, reasoning,
  execution status, CS evaluation results

models/tool.py
- Defines: Tool, ToolParameter, RiskLevel
- Used by: tools/registry.py, api/tools_api.py
- Contains: tool name, description, parameters,
  risk level (SAFE/MEDIUM/HIGH), category

models/system.py
- Defines: SystemStatus, AgentStatus, ExecutionEvent
- Used by: api/system.py, api/websocket.py
- Contains: orchestrator state, agent online/offline status,
  CPU/memory metrics, active plan info

CREATION RULES:
- Every model extends Pydantic BaseModel
- Every field must have a type annotation
- Optional fields must have default values
- Enums (like PlanStatus, RiskLevel) defined in their model file
- No business logic, only data structure definitions
- Models can import from each other if needed

════════════════════════════════════
3. 📁 utils/ — Shared Utility Functions
════════════════════════════════════

PURPOSE:
Shared helper functions used across the entire codebase.
Anything that multiple files need goes here to avoid duplication.
Pure utility, no business logic, no imports from other app folders.

RESPONSIBILITY OF EACH FILE:

utils/logging.py
- Sets up application-wide logging configuration
- Creates separate loggers for: app, execution, errors
- Formats log messages with timestamps and context
- Used by: every file that needs to log something
- Writes to: logs/app.log, logs/execution.log, logs/error.log

utils/validation.py
- Input validation helpers beyond what Pydantic handles
- Examples: validate file paths exist, validate process names,
  check if tool name is in registry, check API key format
- Used by: api/ files before passing data to agents/tools
- Returns: (is_valid: bool, error_message: str)

utils/formatting.py
- Formats data for human-readable output
- Examples: format bytes to MB/GB, format duration to
  "2 min 30 sec", format process list for display,
  format confidence score to percentage
- Used by: api/ files when preparing responses
- Returns: formatted strings ready for display

utils/constants.py
- All hardcoded values and configuration constants
- Examples: risk level names, default timeout values,
  supported file extensions, max history count,
  default preference values, API endpoint paths
- Used by: any file that needs a constant value
- Rule: if a value appears in more than one file, it goes here

CREATION RULES:
- No file in utils/ should import from agents/, orchestrator/,
  tools/, or memory/ — these are pure helpers only
- Every function must have a clear single responsibility
- Every function must have a docstring
- No side effects (no writing to disk, no API calls)
  except logging.py which is specifically for that
- If a function grows complex it should become its own module

════════════════════════════════════
HOW THEY CONNECT TO app.py
════════════════════════════════════

app.py only does three things with these folders:

1. Imports routers from api/ and registers them with prefixes
2. Imports models/ indirectly through api/ (never directly)
3. Imports get_logger from utils/logging.py for startup logs

All other connections happen inside the folders themselves:
- api/ files import models/ for request/response types
- api/ files import utils/ for validation and formatting
- models/ files only import from each other or pydantic
- utils/ files only import standard Python libraries

════════════════════════════════════
CREATION ORDER (Important)
════════════════════════════════════

Build in this order to avoid import errors:

Step 1: utils/constants.py     (no dependencies)
Step 2: utils/logging.py       (needs constants)
Step 3: utils/validation.py    (needs constants, logging)
Step 4: utils/formatting.py    (needs constants)
Step 5: models/tool.py         (needs constants)
Step 6: models/system.py       (needs constants)
Step 7: models/plan.py         (needs tool model)
Step 8: models/chat.py         (needs plan model)
Step 9: api/websocket.py       (needs models, utils)
Step 10: api/system.py         (needs models, utils)
Step 11: api/tools_api.py      (needs models, utils)
Step 12: api/plans.py          (needs models, utils)
Step 13: api/memory.py         (needs models, utils)
Step 14: api/chat.py           (needs all models, utils)

## PROMPT: Routing & Shortcuts

```
CONTEXT: PC Automation Framework - Routing Architecture

Two types of routing in this application:
1. Message routing between components
2. Semantic shortcut routing using vector embeddings

════════════════════════════════════
1. MESSAGE ROUTING RULES
════════════════════════════════════

WHO CAN TALK TO WHOM:

User → CM Agent only (no direct access to anything else)
CM Agent → Orchestrator (submit intent, pause, resume, abort)
Orchestrator → Planner Client (request plan generation)
Orchestrator → CS Agent (request risk evaluation, only if triggered)
Orchestrator → Executor (send validated plan for execution)
Orchestrator → CM Agent (send execution events for monitoring)
Executor → Tools (invoke registered tools only)
CS Agent → Orchestrator (return risk assessment)
Planner → Orchestrator (return generated plan)
CM Agent → User (all responses, notifications, alerts)

NOTHING ELSE IS ALLOWED.
No component talks directly to tools except Executor.
No component talks directly to User except CM Agent.
No agent talks directly to another agent.
All cross-agent communication goes through Orchestrator.

HOW ROUTING WORKS IN CODE:

Every message has a type and a destination.
Orchestrator receives all messages and routes by type.

Message types:
- USER_INTENT: from CM Agent, goes to Planner
- PLAN_READY: from Planner, goes to CS Agent or Executor
- RISK_RESULT: from CS Agent, goes to Executor or back to Planner
- EXECUTION_EVENT: from Executor, goes to CM Agent
- PAUSE_SIGNAL: from CM Agent, goes to Executor
- RESUME_SIGNAL: from CM Agent, goes to Executor
- ABORT_SIGNAL: from CM Agent, goes to Executor

Orchestrator routing logic:
- Receive message
- Check message type
- Check current FSM state
- Route to correct component
- Update FSM state
- Log the transition

════════════════════════════════════
2. SEMANTIC SHORTCUT ROUTING
════════════════════════════════════

PURPOSE:
Some commands are so simple they do not need the full pipeline.
Instead of: User → CM Agent → Orchestrator → Planner → Executor
Shortcut:   User → Semantic Router → Executor directly

This gives millisecond response for simple known commands
instead of 3-5 second round trip through all agents.

WHEN TO USE SHORTCUT:
- Command matches a known simple pattern with high confidence
- Tool requires zero or one argument
- No planning or safety review needed (SAFE tools only)
- Confidence score above threshold (0.85 recommended)

EXAMPLES OF SHORTCUT COMMANDS:
- "Check my internet" → net.check_connection()
- "What's my IP" → net.get_config()
- "Show CPU usage" → get_cpu_usage()
- "List running processes" → get_running_processes()
- "How much disk space" → get_disk_space()

THESE NEVER GET SHORTCUTS (always go full pipeline):
- Any command with MEDIUM or HIGH risk tools
- Multi-step tasks
- Commands needing context or clarification
- Commands with parameters that need planning

════════════════════════════════════
3. HOW TO BUILD SEMANTIC ROUTER
════════════════════════════════════

MODEL TO USE:
sentence-transformers all-MiniLM-L12-v2
- Lightweight (120MB)
- Fast inference
- Good semantic understanding
- Produces 384-dimension embeddings

SETUP:
Load model once at application startup.
Pre-compute embeddings for all known shortcut phrases.
Store phrase-to-tool mapping alongside embeddings.
At runtime, embed incoming command and compare.

SHORTCUT REGISTRY STRUCTURE:
Each shortcut entry has:
- phrases: list of ways user might say this command
- tool: which tool to call directly
- parameters: fixed parameters to pass (empty for zero-arg tools)
- risk_level: must be SAFE only

SIMILARITY MATCHING:
Use cosine similarity between incoming embedding and all stored embeddings.
If highest similarity score is above 0.85 threshold → use shortcut.
If below threshold → send to full pipeline.

EXAMPLE SHORTCUT DEFINITIONS:
```
{
  "phrases": [
    "check my internet",
    "is my internet working",
    "test connection",
    "check connectivity"
  ],
  "tool": "net.check_connection",
  "parameters": {},
  "risk_level": "SAFE"
},
{
  "phrases": [
    "show cpu usage",
    "what is my cpu",
    "how much cpu am i using",
    "cpu percent"
  ],
  "tool": "get_cpu_usage",
  "parameters": {},
  "risk_level": "SAFE"
}
```

ROUTER DECISION FLOW:
```
Incoming command
    ↓
Embed with all-MiniLM-L12-v2
    ↓
Compare against all shortcut embeddings (cosine similarity)
    ↓
Best match score above 0.85?
    ├── YES → Execute shortcut tool directly
    │         Skip CM Agent, Planner, CS Agent
    │         Return result immediately
    │
    └── NO  → Send to full pipeline
              User → CM Agent → Orchestrator → Planner...
```

════════════════════════════════════
4. ROUTER PLACEMENT IN APP
════════════════════════════════════

Router sits at the entry point of the Orchestrator.
Before routing to any agent, Orchestrator checks router first.

Order of operations in Orchestrator:
1. Receive message from CM Agent
2. Check Semantic Router first
3. If shortcut found → execute directly → return result
4. If no shortcut → proceed with full agent pipeline

Router is initialized once:
- Load all-MiniLM-L12-v2 model
- Load shortcut definitions
- Pre-compute all phrase embeddings
- Store as in-memory lookup table

New shortcuts can be added without restarting:
- Add new shortcut definition
- Compute embedding for new phrases
- Add to lookup table

════════════════════════════════════
5. ADDING NEW SHORTCUTS
════════════════════════════════════

Rule: Only add shortcuts for SAFE, zero-argument tools.
Rule: Add at least 5 phrase variations per shortcut.
Rule: Test that shortcut does not activate for unrelated commands.
Rule: If tool needs any dynamic parameter, it cannot be a shortcut.

Validation before adding shortcut:
- Tool must exist in registry
- Tool risk level must be SAFE
- All parameters must be static (no user-provided values)
- Similarity test: verify similar phrases score above 0.85
- Negative test: verify unrelated phrases score below 0.70

Now implement the Semantic Router in orchestrator/router.py
and the message routing logic in orchestrator/fsm.py
following these rules exactly.
```