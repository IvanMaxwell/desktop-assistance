"""
Global context for application components.
Avoids circular imports and ensures all modules access the same instances.
"""

# Agents
cm_agent = None
cs_agent = None
planner = None

# Orchestrator
state = None
emitter = None
executor = None
orchestrator_fsm = None

# Memory
memory = None

# Shared references
def get_state(): return state
def get_emitter(): return emitter
def get_executor(): return executor
def get_cm_agent(): return cm_agent
def get_cs_agent(): return cs_agent
def get_planner(): return planner
def get_memory(): return memory
def get_fsm(): return orchestrator_fsm
