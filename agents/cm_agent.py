"""
CM Agent – Communication & Monitoring Agent (Gemini API).
Handles user-facing communication, intent classification, and execution monitoring.
"""

import os
import asyncio
from typing import Dict, Optional, List


class CMAgent:
    """
    Communication & Monitoring Agent.

    Responsibilities:
    - Classify user intent and produce a friendly acknowledgement
    - Monitor execution for drift / unexpected behaviour
    - Summarise results back to the user
    """

    def __init__(self):
        self._model = None
        self._init_gemini()

    # ------------------------------------------------------------------
    # Initialisation
    # ------------------------------------------------------------------

    def _init_gemini(self):
        try:
            import google.generativeai as genai
            key = os.getenv("CM_AGENT_API_KEY")
            model_name = os.getenv("GEMINI_MODEL_NAME", "gemini-2.5-flash")
            
            if key:
                genai.configure(api_key=key)
                self._model = genai.GenerativeModel(model_name)
                print(f"✅ CM Agent: Gemini connected ({model_name})")
            else:
                print("⚠️ CM Agent: CM_AGENT_API_KEY not set – using fallback mode")
        except Exception as e:
            print(f"⚠️ CM Agent: Gemini unavailable ({e}) – using fallback mode")

    # ------------------------------------------------------------------
    # Core API
    # ------------------------------------------------------------------

    async def process_message(self, user_message: str, context: Optional[Dict] = None) -> str:
        """Produce a friendly response acknowledging the user's intent."""
        if not self._model:
            return self._fallback_response(user_message)

        try:
            prompt = (
                "You are the CM Agent (Communication & Monitoring) for a PC automation system.\n"
                f'The user said: "{user_message}"\n\n'
                "Respond in a friendly, concise way (2-3 sentences max) explaining what you will do.\n"
                "Use technical terms but keep it understandable.\n"
                "Do NOT use markdown.\n"
            )
            response = await asyncio.to_thread(self._model.generate_content, prompt)
            return response.text.strip()
        except Exception:
            return self._fallback_response(user_message)

    async def classify_intent(self, user_message: str) -> Dict:
        """Return structured intent dict from user message."""
        if not self._model:
            return {"intent": user_message, "category": "general", "confidence": 0.5}

        try:
            prompt = (
                "Classify this PC automation request into a JSON object with keys: "
                "intent (short verb-noun), category (system/files/process/network/external), "
                f"confidence (0-1).\n\nRequest: \"{user_message}\"\nJSON:"
            )
            resp = await asyncio.to_thread(self._model.generate_content, prompt)
            import json
            text = resp.text.strip()
            if "```" in text:
                text = text.split("```")[1].split("```")[0]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text.strip())
        except Exception:
            return {"intent": user_message, "category": "general", "confidence": 0.5}

    async def monitor_step(self, step_result: Dict) -> Dict:
        """Check a step result for drift or unexpected behaviour."""
        status = step_result.get("status", "unknown")
        if status == "error":
            return {
                "drift_detected": True,
                "severity": "high",
                "message": f"Step failed: {step_result.get('message', 'unknown error')}",
                "recommendation": "pause",
            }
        return {"drift_detected": False}

    async def summarize_execution(self, results: List[Dict]) -> str:
        """Summarise completed execution results for the user."""
        successes = sum(1 for r in results if r.get("status") == "success")
        failures = len(results) - successes

        if not self._model:
            if failures == 0:
                return f"All {successes} steps completed successfully."
            return f"Completed {successes}/{len(results)} steps. {failures} failed."

        try:
            import json
            prompt = (
                "Summarize these tool execution results in 1-2 friendly sentences:\n"
                f"{json.dumps(results, default=str)[:2000]}"
            )
            resp = await asyncio.to_thread(self._model.generate_content, prompt)
            return resp.text.strip()
        except Exception:
            if failures == 0:
                return f"All {successes} steps completed successfully."
            return f"Completed {successes}/{len(results)} steps. {failures} failed."

    # ------------------------------------------------------------------
    # Fallback
    # ------------------------------------------------------------------

    @staticmethod
    def _fallback_response(message: str) -> str:
        msg = message.lower()
        if any(w in msg for w in ("cpu", "memory", "ram", "disk", "system")):
            return f"I'll check your system status now. Analysing: {message}"
        if any(w in msg for w in ("file", "organiz", "download", "folder")):
            return f"I'll help with your files. Processing: {message}"
        if any(w in msg for w in ("process", "kill", "running")):
            return f"I'll look at your running processes. Working on: {message}"
        if any(w in msg for w in ("network", "internet", "dns", "connect")):
            return f"I'll diagnose your network. Checking: {message}"
        return f"I'll help you with: {message}. Analysing your request..."
