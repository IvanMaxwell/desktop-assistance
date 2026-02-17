// ============================================================================
// PC AUTOMATION FRAMEWORK - CLIENT APPLICATION
// ============================================================================

class PCAutomationClient {
    constructor() {
        this.ws = null;
        this.sessionId = null;
        this.currentPlanId = null;
        this.isConnected = false;
        
        this.init();
    }

    // ========================================================================
    // INITIALIZATION
    // ========================================================================

    init() {
        this.setupWebSocket();
        this.setupEventListeners();
        this.loadSystemStatus();
        this.loadTools();
        
        // Auto-create session
        this.createSession();
    }

    // ========================================================================
    // WEBSOCKET CONNECTION
    // ========================================================================

    setupWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws`;
        
        this.ws = new WebSocket(wsUrl);
        
        this.ws.onopen = () => {
            console.log('🔌 WebSocket Connected');
            this.isConnected = true;
            this.updateConnectionStatus(true);
            this.showToast('Connected to system', 'success');
        };
        
        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.handleWebSocketMessage(data);
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket Error:', error);
            this.showToast('Connection error', 'error');
        };
        
        this.ws.onclose = () => {
            console.log('🔌 WebSocket Disconnected');
            this.isConnected = false;
            this.updateConnectionStatus(false);
            this.showToast('Connection lost. Reconnecting...', 'warning');
            
            // Attempt reconnect after 3 seconds
            setTimeout(() => this.setupWebSocket(), 3000);
        };
    }

    handleWebSocketMessage(data) {
        console.log('📨 WebSocket Message:', data);
        
        switch(data.type) {
            case 'connection_established':
                this.addSystemMessage(data.message);
                break;
            
            case 'cm_agent_reply':
                this.addMessage('assistant', data.content);
                break;
            
            case 'plan_generated':
                this.currentPlanId = data.plan_id;
                this.displayPlan(data.plan);
                this.showToast('Plan generated', 'info');
                break;
            
            case 'execution_started':
                this.addLogEntry('Execution started', 'info');
                this.showExecutionControls(true);
                this.updateOrchestratorState('EXECUTING');
                break;
            
            case 'tool_called':
                this.updateStepStatus(data.step, 'active');
                this.addLogEntry(`Calling: ${data.tool}`, 'info');
                break;
            
            case 'tool_completed':
                this.updateStepStatus(null, 'completed');
                this.addLogEntry(`Completed: ${data.tool}`, 'success');
                break;
            
            case 'tool_failed':
                this.updateStepStatus(null, 'failed');
                this.addLogEntry(`Failed: ${data.tool} - ${data.error}`, 'error');
                break;
            
            case 'drift_detected':
                this.showToast('Drift detected: ' + data.message, 'warning');
                this.addLogEntry('DRIFT DETECTED: ' + data.message, 'warning');
                break;
            
            case 'execution_paused':
                this.addLogEntry('Execution paused', 'warning');
                this.showToast('Execution paused', 'info');
                this.updateOrchestratorState('PAUSED');
                break;
            
            case 'execution_resumed':
                this.addLogEntry('Execution resumed', 'info');
                this.updateOrchestratorState('EXECUTING');
                break;
            
            case 'execution_completed':
                this.addLogEntry('Execution completed successfully', 'success');
                this.showToast('Execution completed', 'success');
                this.showExecutionControls(false);
                this.updateOrchestratorState('IDLE');
                break;
            
            case 'execution_aborted':
                this.addLogEntry('Execution aborted by user', 'warning');
                this.showToast('Execution aborted', 'warning');
                this.showExecutionControls(false);
                this.updateOrchestratorState('IDLE');
                break;
        }
    }

    // ========================================================================
    // EVENT LISTENERS
    // ========================================================================

    setupEventListeners() {
        // Send message on button click
        document.getElementById('send-btn').addEventListener('click', () => {
            this.sendMessage();
        });
        
        // Send message on Enter key
        document.getElementById('message-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        // Pause execution
        document.getElementById('pause-btn').addEventListener('click', () => {
            this.pauseExecution();
        });
        
        // Abort execution
        document.getElementById('abort-btn').addEventListener('click', () => {
            this.abortExecution();
        });
    }

    // ========================================================================
    // USER ACTIONS
    // ========================================================================

    async createSession() {
        try {
            const response = await fetch('/api/session/create', {
                method: 'POST'
            });
            const data = await response.json();
            this.sessionId = data.session_id;
            console.log('Session created:', this.sessionId);
        } catch (error) {
            console.error('Failed to create session:', error);
        }
    }

    sendMessage() {
        const input = document.getElementById('message-input');
        const message = input.value.trim();
        
        if (!message) return;
        
        // Add user message to chat
        this.addMessage('user', message);
        
        // Send via WebSocket
        if (this.isConnected) {
            this.ws.send(JSON.stringify({
                type: 'user_message',
                content: message,
                session_id: this.sessionId
            }));
        }
        
        // Clear input
        input.value = '';
    }

    pauseExecution() {
        if (this.currentPlanId && this.isConnected) {
            this.ws.send(JSON.stringify({
                type: 'pause_execution',
                plan_id: this.currentPlanId
            }));
        }
    }

    abortExecution() {
        if (this.currentPlanId && this.isConnected) {
            if (confirm('Are you sure you want to abort execution?')) {
                this.ws.send(JSON.stringify({
                    type: 'abort_execution',
                    plan_id: this.currentPlanId
                }));
            }
        }
    }

    // ========================================================================
    // UI UPDATES
    // ========================================================================

    addMessage(role, content) {
        const container = document.getElementById('chat-container');
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        const label = role === 'user' ? 'USER' : 'CM AGENT';
        
        messageDiv.innerHTML = `
            <div class="message-label">${label}</div>
            <div class="message-content">${this.escapeHtml(content)}</div>
        `;
        
        container.appendChild(messageDiv);
        container.scrollTop = container.scrollHeight;
    }

    addSystemMessage(content) {
        const container = document.getElementById('chat-container');
        
        const messageDiv = document.createElement('div');
        messageDiv.className = 'system-message';
        messageDiv.textContent = content;
        
        container.appendChild(messageDiv);
        container.scrollTop = container.scrollHeight;
    }

    displayPlan(plan) {
        const planDisplay = document.getElementById('plan-display');
        const planSteps = document.getElementById('plan-steps');
        
        // Show plan display
        planDisplay.style.display = 'block';
        
        // Update plan header
        planDisplay.querySelector('.plan-id').textContent = `PLAN: ${plan.plan_id.substring(0, 8)}`;
        planDisplay.querySelector('.plan-confidence').textContent = `CONFIDENCE: ${(plan.confidence * 100).toFixed(0)}%`;
        
        // Clear existing steps
        planSteps.innerHTML = '';
        
        // Add steps
        plan.steps.forEach((step, index) => {
            const stepDiv = document.createElement('div');
            stepDiv.className = 'step-item';
            stepDiv.dataset.stepIndex = index;
            
            stepDiv.innerHTML = `
                <div class="step-number">${index + 1}</div>
                <div class="step-content">
                    <div class="step-tool">${step.tool}</div>
                    <div class="step-description">${step.description}</div>
                </div>
            `;
            
            planSteps.appendChild(stepDiv);
        });
        
        // Auto-execute after displaying plan
        setTimeout(() => {
            if (this.isConnected) {
                this.ws.send(JSON.stringify({
                    type: 'execute_plan',
                    plan_id: plan.plan_id
                }));
            }
        }, 1000);
    }

    updateStepStatus(stepNumber, status) {
        const steps = document.querySelectorAll('.step-item');
        
        if (stepNumber) {
            // Parse "1/5" format
            const currentStep = parseInt(stepNumber.split('/')[0]) - 1;
            
            // Remove active from all
            steps.forEach(step => step.classList.remove('active'));
            
            // Set current as active
            if (steps[currentStep]) {
                steps[currentStep].classList.add('active');
            }
        } else if (status === 'completed') {
            // Mark active as completed
            const activeStep = document.querySelector('.step-item.active');
            if (activeStep) {
                activeStep.classList.remove('active');
                activeStep.classList.add('completed');
            }
        } else if (status === 'failed') {
            // Mark active as failed
            const activeStep = document.querySelector('.step-item.active');
            if (activeStep) {
                activeStep.classList.remove('active');
                activeStep.classList.add('failed');
            }
        }
    }

    addLogEntry(message, level = 'info') {
        const logContainer = document.getElementById('execution-log');
        
        // Remove empty state
        const emptyState = logContainer.querySelector('.log-empty');
        if (emptyState) {
            emptyState.remove();
        }
        
        const logEntry = document.createElement('div');
        logEntry.className = `log-entry ${level}`;
        
        const now = new Date();
        const timeStr = now.toLocaleTimeString('en-US', { 
            hour12: false, 
            hour: '2-digit', 
            minute: '2-digit', 
            second: '2-digit' 
        });
        
        logEntry.innerHTML = `
            <div class="log-time">${timeStr}</div>
            <div class="log-message">${this.escapeHtml(message)}</div>
        `;
        
        logContainer.appendChild(logEntry);
        logContainer.scrollTop = logContainer.scrollHeight;
    }

    showExecutionControls(show) {
        const controls = document.getElementById('execution-controls');
        controls.style.display = show ? 'flex' : 'none';
    }

    updateConnectionStatus(connected) {
        const indicator = document.getElementById('ws-status');
        if (connected) {
            indicator.classList.add('connected');
        } else {
            indicator.classList.remove('connected');
        }
    }

    updateOrchestratorState(state) {
        document.getElementById('orchestrator-state').textContent = state;
    }

    showToast(message, type = 'info') {
        const toast = document.getElementById('toast');
        toast.textContent = message;
        toast.classList.add('show');
        
        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }

    // ========================================================================
    // DATA LOADING
    // ========================================================================

    async loadSystemStatus() {
        try {
            const response = await fetch('/api/system/status');
            const data = await response.json();
            
            document.getElementById('orchestrator-state').textContent = data.orchestrator_state;
            document.getElementById('cpu-usage').textContent = data.cpu.toFixed(1) + '%';
            document.getElementById('memory-usage').textContent = data.memory;
            
            // Poll every 5 seconds
            setTimeout(() => this.loadSystemStatus(), 5000);
        } catch (error) {
            console.error('Failed to load system status:', error);
        }
    }

    async loadTools() {
        try {
            const response = await fetch('/api/system/tools');
            const data = await response.json();
            
            const toolsGrid = document.getElementById('tools-grid');
            const toolsCount = document.getElementById('tools-count');
            
            toolsCount.textContent = data.tools.length;
            
            toolsGrid.innerHTML = '';
            
            data.tools.forEach(tool => {
                const toolCard = document.createElement('div');
                toolCard.className = 'tool-card';
                
                toolCard.innerHTML = `
                    <div class="tool-name">${tool.name}</div>
                    <span class="tool-risk ${tool.risk.toLowerCase()}">${tool.risk}</span>
                `;
                
                toolsGrid.appendChild(toolCard);
            });
        } catch (error) {
            console.error('Failed to load tools:', error);
        }
    }

    // ========================================================================
    // UTILITIES
    // ========================================================================

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// ============================================================================
// INITIALIZE APPLICATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    window.app = new PCAutomationClient();
    console.log('🚀 PC Automation Framework initialized');
});
