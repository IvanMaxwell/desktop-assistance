# Memory System Integration Guide

## Quick Start

### 1. Add to Your Desktop App

```python
# In api_server.py (or main app file)

from memory.manager import MemoryManager
from memory.user_preferences import UserPreferences, should_confirm_action

# Initialize at startup
memory = MemoryManager(data_dir="./data")

# Load or create default preferences
if not memory.preferences:
    memory.preferences = UserPreferences().model_dump()
    memory._save_json(memory.preferences_file, memory.preferences)
```

---

### 2. Use Memory in Planning

```python
# When calling Planner LLM

async def generate_plan(user_intent: str):
    # Get memory context
    planner_context = memory.get_planner_context()
    
    # Send to cloud Planner API
    response = await planner_client.generate_plan(
        intent=user_intent,
        tools=available_tools,
        context=planner_context  # ← Includes user preferences!
    )
    
    return response
```

**What gets sent to Planner:**
```json
{
  "preferences": {
    "file_organization": "by_date",
    "confirmation_level": "medium_and_high"
  },
  "context": {
    "os": "Windows 11",
    "frequent_apps": ["Chrome", "VS Code", "Discord"]
  },
  "recent_success_rate": 0.94
}
```

---

### 3. Use Memory for Confirmations

```python
# Before executing a plan

from memory.user_preferences import UserPreferences

prefs = UserPreferences(**memory.preferences)

for step in plan["steps"]:
    tool = registry.get_tool(step["tool"])
    
    # Check if confirmation needed
    if should_confirm_action(tool.risk_level, prefs):
        # Ask user
        confirmed = await ask_user_confirmation(step)
        if not confirmed:
            return "User rejected step"
    
    # Execute
    result = await execute_tool(step)
```

---

### 4. Record Execution History

```python
# After execution completes

memory.add_execution(
    command="organize downloads",
    plan={
        "confidence": 0.92,
        "steps": [...]
    },
    success=True,
    duration_seconds=2.5
)
```

---

### 5. Learn from User Corrections

```python
# When user corrects behavior

@app.post("/api/learn")
async def learn_from_correction(correction: dict):
    memory.learn_from_correction(
        original_command=correction["original"],
        correction=correction["new"]
    )
    
    return {"status": "learned"}
```

**Example:**
```
User: "organize files"
System: [organizes by type]
User: "no, by date please"
System: [learns preference, updates memory]
Next time: Automatically organizes by date
```

---

### 6. Update System Context

```python
# Periodically update context (e.g., every hour)

import psutil

async def update_system_context():
    memory.update_context({
        "os": platform.system() + " " + platform.release(),
        "typical_cpu_usage": f"{psutil.cpu_percent()}%",
        "typical_memory_usage": f"{psutil.virtual_memory().percent}%"
    })
```

---

## Complete Integration Example

```python
# api_server.py (modified)

from fastapi import FastAPI, WebSocket
from memory.manager import MemoryManager
from memory.user_preferences import (
    UserPreferences, 
    should_confirm_action,
    get_notification_message
)

app = FastAPI()

# Initialize memory
memory = MemoryManager()

# Initialize preferences
if not memory.preferences:
    memory.preferences = UserPreferences().model_dump()
    memory._save_json(memory.preferences_file, memory.preferences)

prefs = UserPreferences(**memory.preferences)


@app.post("/api/chat/message")
async def send_message(msg: ChatMessage):
    start_time = time.time()
    
    # 1. CM Agent processes message
    cm_response = await cm_agent.process_message(msg.message)
    
    # 2. Generate plan with memory context
    plan = await planner.generate_plan(
        intent=msg.message,
        tools=available_tools,
        context=memory.get_planner_context()  # ← Memory!
    )
    
    plan_id = state.create_plan(plan)
    
    # 3. Check if CS Agent review needed
    if plan["confidence"] < 0.8:
        cs_review = await cs_agent.evaluate_plan(plan)
        plan["cs_review"] = cs_review
    
    # 4. Check if user confirmation needed (based on preferences)
    needs_confirmation = any(
        should_confirm_action(
            get_tool_risk_level(step["tool"]),
            prefs
        )
        for step in plan["steps"]
    )
    
    if needs_confirmation:
        # Ask user via WebSocket
        await ask_user_confirmation(plan_id)
    else:
        # Auto-execute
        asyncio.create_task(execute_plan(plan_id))
    
    # 5. Return response
    return {
        "reply": cm_response,
        "plan_id": plan_id,
        "needs_confirmation": needs_confirmation
    }


async def execute_plan(plan_id: str):
    """Execute plan with memory recording"""
    plan = state.get_plan(plan_id)
    start_time = time.time()
    success = True
    error = None
    
    try:
        # Execute each step
        for step in plan["steps"]:
            result = await execute_tool(step)
            
            # CM Agent monitors for drift
            if result["status"] == "error":
                success = False
                error = result["message"]
                
                # Notify user (if preferences allow)
                notification = get_notification_message(
                    "error",
                    result["message"],
                    prefs
                )
                if notification:
                    await send_notification(notification)
                
                break
        
        # Completion notification
        if success:
            notification = get_notification_message(
                "completion",
                f"Completed: {plan['command']}",
                prefs
            )
            if notification:
                await send_notification(notification)
    
    finally:
        # Record in memory
        duration = time.time() - start_time
        memory.add_execution(
            command=plan["command"],
            plan=plan,
            success=success,
            error=error,
            duration_seconds=duration
        )


@app.get("/api/preferences")
async def get_preferences():
    """Get user preferences"""
    return memory.preferences


@app.post("/api/preferences")
async def update_preferences(updates: dict):
    """Update user preferences"""
    # Update in memory
    for key, value in updates.items():
        memory.set_preference(key, value)
    
    # Reload preferences object
    global prefs
    prefs = UserPreferences(**memory.preferences)
    
    return {"status": "updated"}


@app.get("/api/memory/stats")
async def get_memory_stats():
    """Get memory statistics"""
    return {
        "total_executions": memory.history["total_count"],
        "success_rate": memory.history["success_rate"],
        "preferences": memory.preferences,
        "context": memory.context
    }


@app.get("/api/memory/history")
async def get_history(limit: int = 20):
    """Get execution history"""
    return memory.get_recent_executions(limit)


@app.post("/api/memory/clear")
async def clear_history():
    """Clear execution history"""
    memory.clear_history()
    return {"status": "cleared"}
```

---

## Frontend Integration

### Show Preferences in UI

```javascript
// In app.js

class PCAutomationClient {
    async loadPreferences() {
        const response = await fetch('/api/preferences');
        const prefs = await response.json();
        
        // Update UI
        document.getElementById('file-org-method').value = 
            prefs.file_organization.method;
        document.getElementById('confirmation-level').value = 
            prefs.confirmation.level;
    }
    
    async updatePreference(key, value) {
        await fetch('/api/preferences', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({[key]: value})
        });
        
        this.showToast('Preference updated');
    }
}
```

### Show Memory Stats

```javascript
async loadStats() {
    const response = await fetch('/api/memory/stats');
    const stats = await response.json();
    
    document.getElementById('total-executions').textContent = 
        stats.total_executions;
    document.getElementById('success-rate').textContent = 
        (stats.success_rate * 100).toFixed(1) + '%';
}
```

---

## Data Files Created

After using memory system:

```
data/
├── user_memory.json          # General user data
├── preferences.json          # User preferences
├── system_context.json       # System info
└── execution_history.json    # Past executions
```

**Example `preferences.json`:**
```json
{
  "file_organization": {
    "method": "by_date",
    "auto_execute": false,
    "create_folders": true,
    "handle_duplicates": "rename"
  },
  "confirmation_level": "medium_and_high",
  "notifications": {
    "on_completion": true,
    "on_error": true,
    "on_drift": true
  },
  "ui": {
    "theme": "dark",
    "show_technical_details": false
  }
}
```

---

## Best Practices

### 1. Initialize Early
```python
# At app startup
memory = MemoryManager()
```

### 2. Use Context in Every Plan
```python
# Always include memory context
plan = await planner.generate_plan(
    intent=user_intent,
    context=memory.get_planner_context()  # ← Don't forget!
)
```

### 3. Record Every Execution
```python
# After each execution
memory.add_execution(command, plan, success, error, duration)
```

### 4. Respect User Preferences
```python
# Check before confirming
if should_confirm_action(risk_level, prefs):
    await ask_confirmation()
```

### 5. Learn from Corrections
```python
# When user corrects behavior
memory.learn_from_correction(original, corrected)
```

---

## Testing Memory System

```python
# test_memory.py

from memory.manager import MemoryManager

def test_memory():
    # Create test memory
    memory = MemoryManager(data_dir="./test_data")
    
    # Set preference
    memory.set_preference("file_organization.method", "by_date")
    assert memory.get_preference("file_organization.method") == "by_date"
    
    # Add execution
    memory.add_execution(
        command="test",
        plan={"confidence": 0.9, "steps": []},
        success=True,
        duration_seconds=1.0
    )
    
    # Check history
    history = memory.get_recent_executions(1)
    assert len(history) == 1
    assert history[0]["success"] == True
    
    # Get planner context
    context = memory.get_planner_context()
    assert "preferences" in context
    assert context["preferences"]["file_organization"] == "by_date"
    
    print("✅ All memory tests passed!")

if __name__ == "__main__":
    test_memory()
```

---

## Summary

**Memory system gives your app:**
- ✅ **Learning**: Remembers user preferences
- ✅ **Context**: Knows typical system state
- ✅ **History**: Tracks what worked before
- ✅ **Personalization**: Adapts to each user
- ✅ **Persistence**: Data survives restarts

**3 files to integrate:**
1. `memory/manager.py` - Main memory system
2. `memory/user_preferences.py` - Preference schemas
3. `memory/storage.py` - Storage backends (optional, for advanced usage)

**Start simple:**
```python
from memory.manager import MemoryManager
memory = MemoryManager()
```

That's all you need! The system handles the rest. 🎉
