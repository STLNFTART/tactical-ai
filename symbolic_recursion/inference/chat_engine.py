"""
Coherence Chat Inference — kernel tools + Hugging Face (primary) + Gemini (fallback).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

from ..tools.kernel_tools import KernelToolRunner
from .huggingface_client import hf_chat_completion, hf_embeddings, load_hf_token, semantic_distance

SYSTEM_PROMPT = """You are the Symbolic Recursion Coherence inference model (Primal Logic sovereign kernel).

Operators: Dx(t) = integral of a*Q(t) dt, O(f)(t) = integral of b*f(t) dt.
Q(t) = DT + DP + DEM + DW (temperature, pressure, geomagnetic, wind deviations).
mu = 0.16905 Lightfoot constant. D attractor = 149.999.

PrimalLang v3 tools run cymatics (chladni, eigenfreq, modal_response) and quantum state scripts.
Use ONLY the live KERNEL TOOL OUTPUTS below. Explain coherence, recursion integrity,
PrimalLang physics results, and collapse diagnostics. Be clear and authoritative. Do not invent sensor values."""


def _load_dotenv() -> None:
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


@dataclass
class ChatMessage:
    role: str
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    tools_used: List[str] = field(default_factory=list)


@dataclass
class ChatResponse:
    reply: str
    tools_used: List[str]
    kernel_state: Dict[str, Any]
    model: str
    session_id: str
    semantic_coherence: Optional[float] = None


def _load_gemini_key() -> Optional[str]:
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if key:
        return key
    env_path = Path.home() / ".config" / "google" / "accounts.env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("GEMINI_API_KEY=") and "PERSONAL" not in line:
                val = line.split("=", 1)[1].strip()
                if val:
                    return val
    return None


class CoherenceChatEngine:
    def __init__(self):
        _load_dotenv()
        self._tools = KernelToolRunner()
        self._sessions: Dict[str, List[ChatMessage]] = {}
        self._centroids: Dict[str, List[float]] = {}

    def _build_prompt(self, message: str, tool_context: Dict[str, Any], history: List[ChatMessage]) -> str:
        hist = "\n".join(f"{m.role}: {m.content[:400]}" for m in history[-4:])
        ctx = json.dumps(tool_context, default=str)[:10000]
        return (
            f"<|system|>\n{SYSTEM_PROMPT}\n\n"
            f"<|tools|>\n{ctx}\n\n"
            f"<|history|>\n{hist}\n\n"
            f"<|user|>\n{message}\n\n"
            f"<|assistant|>\n"
        )

    async def _infer_hf(
        self,
        message: str,
        tool_context: Dict[str, Any],
        history: List[ChatMessage],
    ) -> tuple[str, str]:
        ctx = json.dumps(tool_context, default=str)[:10000]
        hist = "\n".join(f"{m.role}: {m.content[:400]}" for m in history[-4:])
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"KERNEL TOOLS:\n{ctx}\n\nHISTORY:\n{hist}\n\nUSER: {message}"},
        ]
        result = await hf_chat_completion(messages, max_tokens=1024, temperature=0.7)
        return result["text"].strip(), result.get("model", "huggingface")

    async def _infer_gemini(self, message: str, tool_context: Dict[str, Any], history: List[ChatMessage]) -> str:
        key = _load_gemini_key()
        if not key:
            raise RuntimeError("No Gemini key")
        hist = "\n".join(f"{m.role}: {m.content}" for m in history[-4:])
        user_block = f"TOOLS:\n{json.dumps(tool_context, default=str)[:10000]}\n\nHISTORY:\n{hist}\n\nUSER: {message}"
        async with httpx.AsyncClient(timeout=60.0) as client:
            for model in ("gemini-2.0-flash", "gemini-1.5-flash"):
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                resp = await client.post(
                    url,
                    params={"key": key},
                    json={
                        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                        "contents": [{"role": "user", "parts": [{"text": user_block}]}],
                        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048},
                    },
                )
                if resp.status_code == 404:
                    continue
                resp.raise_for_status()
                parts = resp.json()["candidates"][0]["content"]["parts"]
                return "".join(p["text"] for p in parts if "text" in p)
        raise RuntimeError("Gemini unavailable")

    def _local_fallback(self, message: str, tool_context: Dict[str, Any]) -> str:
        lines = ["**Symbolic Recursion Kernel** (local mode)\n"]
        if "live_sensors" in tool_context:
            s = tool_context["live_sensors"]
            lines.append(f"Q(t)={s.get('Q_t', 0):.3f}, Dx={s.get('dx_instant', 0):.4f}, source={s.get('source')}")
        if "coherence_analysis" in tool_context:
            c = tool_context["coherence_analysis"]
            lines.append(f"Coherence: {c.get('coherence_retention', 0)*100:.1f}%. {c.get('diagnosis')}")
        if len(lines) == 1:
            lines.append("Ask about live sensors, benchmarks, Atlas fusion, Dx/O(f), or coherence diagnostics.")
        return "\n".join(lines)

    async def _score_semantic_coherence(self, session_id: str, reply: str) -> Optional[float]:
        try:
            emb = await hf_embeddings([reply])
            vec = emb["vectors"][0]
            if session_id in self._centroids:
                dist = semantic_distance(self._centroids[session_id], vec)
                self._centroids[session_id] = [
                    0.9 * a + 0.1 * b for a, b in zip(self._centroids[session_id], vec)
                ]
                return round(1.0 - dist, 4)
            self._centroids[session_id] = vec
            return 1.0
        except Exception:
            return None

    async def chat(self, message: str, *, session_id: str = "default") -> ChatResponse:
        message = message.strip()
        if not message:
            raise ValueError("Empty message")
        if session_id not in self._sessions:
            self._sessions[session_id] = []

        tools = self._tools.detect_tools(message)
        tool_context = {t: await self._tools.run(t) for t in tools}

        model = "local-kernel"
        reply = ""
        hf_error = ""
        if load_hf_token():
            try:
                reply, model = await self._infer_hf(message, tool_context, self._sessions[session_id])
            except Exception as e:
                hf_error = str(e)
        if not reply:
            try:
                reply = await self._infer_gemini(message, tool_context, self._sessions[session_id])
                model = "gemini"
            except Exception:
                reply = self._local_fallback(message, tool_context)
                if hf_error:
                    reply += f"\n\n_(HF note: {hf_error[:120]})_"

        sem_coh = await self._score_semantic_coherence(session_id, reply)
        self._sessions[session_id].append(ChatMessage("user", message))
        self._sessions[session_id].append(ChatMessage("assistant", reply, tools_used=tools))

        return ChatResponse(
            reply=reply,
            tools_used=tools,
            kernel_state=tool_context,
            model=model,
            session_id=session_id,
            semantic_coherence=sem_coh,
        )

    def get_history(self, session_id: str = "default") -> List[Dict[str, Any]]:
        return [
            {"role": m.role, "content": m.content, "timestamp": m.timestamp, "tools_used": m.tools_used}
            for m in self._sessions.get(session_id, [])
        ]

    def clear_session(self, session_id: str = "default") -> None:
        self._sessions.pop(session_id, None)
        self._centroids.pop(session_id, None)