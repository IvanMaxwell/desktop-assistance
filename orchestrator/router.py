"""
Semantic Shortcut Router.
Uses sentence-transformers/all-MiniLM-L12-v2 for fast command matching.
Falls back to keyword matching when the model is not installed.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple

from utils.constants import (
    SHORTCUT_CONFIDENCE_THRESHOLD,
    EMBEDDING_MODEL_NAME,
)


# ── Shortcut definitions (SAFE, zero/static-param tools only) ────────────────

SHORTCUT_DEFINITIONS: List[Dict] = [
    {
        "phrases": [
            "check my internet",
            "is my internet working",
            "test connection",
            "check connectivity",
            "am I connected to the internet",
        ],
        "tool": "check_internet_connection",
        "parameters": {},
    },
    {
        "phrases": [
            "show cpu usage",
            "what is my cpu",
            "how much cpu am I using",
            "cpu percent",
            "check cpu",
        ],
        "tool": "get_cpu_usage",
        "parameters": {},
    },
    {
        "phrases": [
            "show memory usage",
            "how much ram am I using",
            "check memory",
            "ram usage",
            "memory status",
        ],
        "tool": "get_memory_usage",
        "parameters": {},
    },
    {
        "phrases": [
            "how much disk space",
            "check disk space",
            "disk usage",
            "storage space available",
            "drive space",
        ],
        "tool": "get_disk_space",
        "parameters": {},
    },
    {
        "phrases": [
            "list running processes",
            "show running processes",
            "what processes are running",
            "running apps",
            "show processes",
        ],
        "tool": "get_running_processes",
        "parameters": {},
    },
    {
        "phrases": [
            "what is my ip",
            "show network config",
            "network configuration",
            "show my ip address",
            "network interfaces",
        ],
        "tool": "get_network_config",
        "parameters": {},
    },
]


class SemanticRouter:
    """
    Routes simple SAFE commands directly to tools, bypassing the full pipeline.

    If sentence-transformers is installed: uses cosine similarity on embeddings.
    Otherwise: falls back to simple keyword overlap scoring.
    """

    def __init__(self):
        self._model = None
        self._embeddings: Optional[np.ndarray] = None
        self._phrase_to_shortcut: List[Tuple[str, Dict]] = []
        self._ready = False
        self._init()

    def _init(self):
        """Load model and pre-compute embeddings."""
        # Build flat phrase → shortcut mapping
        for shortcut in SHORTCUT_DEFINITIONS:
            for phrase in shortcut["phrases"]:
                self._phrase_to_shortcut.append((phrase.lower(), shortcut))

        # Try loading sentence-transformers
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(EMBEDDING_MODEL_NAME)

            phrases = [p for p, _ in self._phrase_to_shortcut]
            self._embeddings = self._model.encode(phrases, convert_to_numpy=True)
            self._ready = True
            print(f"✅ Semantic Router: {EMBEDDING_MODEL_NAME} loaded, {len(phrases)} phrases indexed")
        except ImportError:
            print("⚠️ Semantic Router: sentence-transformers not installed, using keyword fallback")
        except Exception as e:
            print(f"⚠️ Semantic Router: model load failed ({e}), using keyword fallback")

    @property
    def is_model_loaded(self) -> bool:
        return self._model is not None and self._ready

    def match(self, command: str) -> Optional[Dict]:
        """
        Try to match a command to a shortcut.

        Returns dict {"tool": ..., "parameters": ..., "confidence": ...} or None.
        """
        if not command or not command.strip():
            return None

        cmd = command.lower().strip()

        if self._model and self._ready:
            return self._semantic_match(cmd)

        return self._keyword_match(cmd)

    # ── Semantic matching (embeddings) ───────────────────────────────────────

    def _semantic_match(self, cmd: str) -> Optional[Dict]:
        query_emb = self._model.encode([cmd], convert_to_numpy=True)
        # Cosine similarity
        similarities = np.dot(self._embeddings, query_emb.T).flatten()
        norms = np.linalg.norm(self._embeddings, axis=1) * np.linalg.norm(query_emb)
        norms = np.where(norms == 0, 1, norms)
        cosine_scores = similarities / norms

        best_idx = int(np.argmax(cosine_scores))
        best_score = float(cosine_scores[best_idx])

        if best_score >= SHORTCUT_CONFIDENCE_THRESHOLD:
            _, shortcut = self._phrase_to_shortcut[best_idx]
            return {
                "tool": shortcut["tool"],
                "parameters": shortcut["parameters"],
                "confidence": best_score,
                "matched_phrase": self._phrase_to_shortcut[best_idx][0],
            }

        return None

    # ── Keyword fallback ─────────────────────────────────────────────────────

    def _keyword_match(self, cmd: str) -> Optional[Dict]:
        cmd_words = set(cmd.split())
        best_score = 0.0
        best_shortcut = None

        for phrase, shortcut in self._phrase_to_shortcut:
            phrase_words = set(phrase.split())
            if not phrase_words:
                continue
            overlap = len(cmd_words & phrase_words) / len(phrase_words)
            if overlap > best_score:
                best_score = overlap
                best_shortcut = shortcut

        if best_score >= SHORTCUT_CONFIDENCE_THRESHOLD and best_shortcut:
            return {
                "tool": best_shortcut["tool"],
                "parameters": best_shortcut["parameters"],
                "confidence": best_score,
                "matched_phrase": "(keyword match)",
            }

        return None

    def add_shortcut(self, shortcut: Dict):
        """Add a new shortcut at runtime (re-encodes if model available)."""
        SHORTCUT_DEFINITIONS.append(shortcut)
        for phrase in shortcut.get("phrases", []):
            self._phrase_to_shortcut.append((phrase.lower(), shortcut))

        if self._model and self._ready:
            new_phrases = [p.lower() for p in shortcut.get("phrases", [])]
            new_embs = self._model.encode(new_phrases, convert_to_numpy=True)
            self._embeddings = np.vstack([self._embeddings, new_embs])
