"""
Planner Client – interfaces with the local DeepSeek GGUF model OR a cloud API
to generate structured execution plans from user intent.
"""

import os
import json
import asyncio
from typing import Dict, List, Optional


class PlannerClient:
    """
    Generates structured execution plans from natural-language intent.

    Tries (in order):
    1. Local GGUF model via llama-cpp-python
    2. Cloud Planner API (Hugging Face Space)
    3. Rule-based fallback
    """

    def __init__(self, model_path: Optional[str] = None, api_url: Optional[str] = None):
        self._llm = None
        self._gemini = None
        self._api_url = api_url or os.getenv("PLANNER_API_URL")

        # Try loading local model
        if model_path:
            self._load_local_model(model_path)
            
        # Try initialising Gemini
        self._init_gemini()

    def _init_gemini(self):
        try:
            import google.generativeai as genai
            # Use CM agent's key for planner as well, or a generic one
            key = os.getenv("CM_AGENT_API_KEY") or os.getenv("GEMINI_API_KEY")
            model_name = os.getenv("GEMINI_MODEL_NAME", "gemini-2.5-flash")
            
            if key:
                genai.configure(api_key=key)
                self._gemini = genai.GenerativeModel(model_name)
                print(f"✅ Planner: Gemini connected ({model_name})")
        except Exception as e:
            print(f"⚠️ Planner: Gemini unavailable ({e})")

    # ------------------------------------------------------------------
    # Model loading
    # ------------------------------------------------------------------

    def _load_local_model(self, path: str):
        try:
            from llama_cpp import Llama
            self._llm = Llama(
                model_path=path,
                n_ctx=2048,
                n_threads=4,
                n_gpu_layers=0,
                verbose=False,
            )
            print(f"✅ Planner: Local model loaded from {path}")
        except Exception as e:
            print(f"⚠️ Planner: Could not load local model ({e})")

    @property
    def is_ready(self) -> bool:
        return self._llm is not None or self._api_url is not None

    # ------------------------------------------------------------------
    # Plan generation
    # ------------------------------------------------------------------

    async def generate_plan(
        self,
        user_intent: str,
        available_tools: List[str],
        context: Optional[Dict] = None,
    ) -> Dict:
        """
        Generate a plan dict with keys: confidence, reasoning, steps.

        Each step: {"tool": str, "parameters": dict, "description": str}
        """
        # 1. Local model
        if self._llm:
            return await self._generate_local(user_intent, available_tools, context)

        # 2. Gemini Cloud
        if self._gemini:
            return await self._generate_gemini(user_intent, available_tools, context)

        # 3. Cloud API (Legacy/HF)
        if self._api_url:
            return await self._generate_cloud(user_intent, available_tools, context)

        # 4. Fallback
        return self._generate_fallback(user_intent, available_tools)

    # ------------------------------------------------------------------
    # Gemini Cloud generation
    # ------------------------------------------------------------------

    async def _generate_gemini(self, intent: str, tools: List[str], context: Optional[Dict]) -> Dict:
        tools_csv = ", ".join(tools)
        ctx_str = json.dumps(context or {}, default=str)

        prompt = (
            "You are a task planning AI for a PC automation system.\n"
            f'User Intent: "{intent}"\n'
            f"Available Tools: {tools_csv}\n"
            f"Context: {ctx_str}\n\n"
            "Task: Create a structured execution plan to fulfill the user intent.\n"
            "Respond ONLY with a single JSON object (no markdown, no backticks):\n"
            '{"confidence": 0.0-1.0, "reasoning": "...", "steps": [{"tool": "name", "parameters": {}, "description": "..."}]}\n'
        )

        try:
            resp = await asyncio.to_thread(self._gemini.generate_content, prompt)
            text = resp.text.strip()
            if "```" in text:
                text = text.split("```")[1].split("```")[0]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text.strip())
        except Exception as e:
            print(f"Planner Gemini error: {e}")
            return self._generate_fallback(intent, tools)

    # ------------------------------------------------------------------
    # Local GGUF inference
    # ------------------------------------------------------------------

    async def _generate_local(self, intent: str, tools: List[str], context: Optional[Dict]) -> Dict:
        tools_csv = ", ".join(tools[:15])
        ctx_str = json.dumps(context or {}, default=str)[:300]

        prompt = (
            "You are a task planning AI for PC automation.\n\n"
            f"User Request: {intent}\n"
            f"Available Tools: {tools_csv}\n"
            f"System Context: {ctx_str}\n\n"
            "Generate a JSON execution plan:\n"
            '{"confidence":0.85,"reasoning":"...","steps":[{"tool":"name","parameters":{},"description":"..."}]}\n\n'
            "Plan:"
        )

        try:
            resp = await asyncio.to_thread(
                self._llm, prompt, max_tokens=500, temperature=0.7, stop=["```", "\n\n\n"]
            )
            text = resp["choices"][0]["text"].strip()
            return self._parse_plan_json(text, intent)
        except Exception as e:
            print(f"Planner local error: {e}")
            return self._generate_fallback(intent, tools)

    # ------------------------------------------------------------------
    # Cloud API call
    # ------------------------------------------------------------------

    async def _generate_cloud(self, intent: str, tools: List[str], context: Optional[Dict]) -> Dict:
        try:
            import urllib.request
            payload = json.dumps({
                "user_intent": intent,
                "available_tools": tools,
                "system_context": context or {},
            }).encode()

            req = urllib.request.Request(
                f"{self._api_url}/api/plan",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )

            resp = await asyncio.to_thread(
                lambda: urllib.request.urlopen(req, timeout=15).read().decode()
            )
            return json.loads(resp)
        except Exception as e:
            print(f"Planner cloud error: {e}")
            return self._generate_fallback(intent, tools)

    # ------------------------------------------------------------------
    # Rule-based fallback
    # ------------------------------------------------------------------

    # Intent keyword → tool mapping
    _KEYWORD_MAP = {
        "cpu": "get_cpu_usage",
        "memory": "get_memory_usage",
        "ram": "get_memory_usage",
        "disk": "get_disk_space",
        "process": "get_running_processes",
        "running": "get_running_processes",
        "internet": "check_internet_connection",
        "connection": "check_internet_connection",
        "network": "get_network_config",
        "file": "list_files",
        "folder": "list_files",
        "download": "organize_downloads",
        "organiz": "organize_downloads",
        "kill": "kill_process",
        "stop": "kill_process",
        "dns": "flush_dns",
        "search": "web_search",
        "temp": "clear_temp_files",
        "large": "find_large_files",
        "big": "find_large_files",
        "summariz": "summarize_text",
    }

    def _generate_fallback(self, intent: str, tools: List[str]) -> Dict:
        words = intent.lower()
        matched = []

        for keyword, tool_name in self._KEYWORD_MAP.items():
            if keyword in words and tool_name in tools:
                matched.append({
                    "tool": tool_name,
                    "parameters": {},
                    "description": f"Execute {tool_name} (matched keyword '{keyword}')",
                })

        if not matched:
            # Default: system info
            default = "get_cpu_usage" if "get_cpu_usage" in tools else tools[0] if tools else "sys.get_info"
            matched.append({
                "tool": default,
                "parameters": {},
                "description": "Gather system information",
            })

        return {
            "confidence": 0.60 if len(matched) == 1 else 0.50,
            "reasoning": f"Fallback: matched keywords in '{intent}'",
            "steps": matched,
        }

    # ------------------------------------------------------------------
    # JSON parsing helper
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_plan_json(text: str, intent: str) -> Dict:
        """Extract JSON plan from LLM output text."""
        try:
            if "{" in text:
                start = text.index("{")
                end = text.rindex("}") + 1
                return json.loads(text[start:end])
        except (json.JSONDecodeError, ValueError):
            pass

        return {
            "confidence": 0.50,
            "reasoning": f"Could not parse LLM output for: {intent}",
            "steps": [{"tool": "get_cpu_usage", "parameters": {}, "description": "Fallback action"}],
        }
