"""
Coherence Chat Inference — clean user-facing answers + optional kernel tools.

Rules:
  - Users see natural language only (never raw Kalman/fatigue/LLP dumps).
  - Conceptual questions skip tools and answer directly.
  - Tools run only on explicit intent; results summarized for the LLM, not echoed.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

from ..tools.kernel_tools import KernelToolRunner
from .huggingface_client import hf_chat_completion, hf_embeddings, load_hf_token, semantic_distance

log = logging.getLogger("uvicorn.error")

SYSTEM_PROMPT = """You are a clear, helpful AI assistant for Donte Lightfoot's Symbolic Recursive Engine research stack.

HOW TO ANSWER:
- Write natural, professional prose a normal person can read.
- Answer the user's question directly first (1–3 short paragraphs).
- Do NOT dump internal diagnostics, JSON, Kalman filters, fatigue scores, RIE layers, or protocol state tables.
- Do NOT label the user's question as SUSPECT/HALLUCINATION unless they asked you to fact-check a claim.
- Do NOT invent live sensor readings.
- Only mention Lightfoot-Lambda / verification tools if the user asked about them or if a one-sentence technical aside truly helps.

You can reason about AGI, LLMs, context windows, science, and product strategy without running tools."""

_CONCEPT_HINTS = (
    "agi",
    "intelligence",
    "context window",
    "token",
    "llm",
    "language model",
    "scaling",
    "transformer",
    "retrieval",
    "rag",
    "opinion",
    "think",
    "why ",
    "what is",
    "are ",
    "should ",
    "better",
    "future",
    "philosophy",
    "meaning",
    "moving us closer",
    "information retrieval",
)

# Patterns that mean the model (or a bug) leaked internal tool dumps to the user
_LEAK_MARKERS = (
    "claims analysis",
    "kalman filter",
    "fatigue analysis",
    "semantic fatigue",
    "wave integrator",
    "echo integrand",
    "beta intent",
    "collapse factor",
    "lightfoot-lambda protocol (llp)",
    "rie pipeline",
    "x_k:",
    "y_k:",
    "innovation:",
    "raw text:",
    "entry point:",
    "phi function",
    "**status:**",
    "scored by offline heuristic",
)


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


def _is_conceptual(message: str) -> bool:
    m = message.lower()
    if any(
        w in m
        for w in (
            "verify",
            "sensor",
            "live q",
            "lambda protocol",
            "run tool",
            "benchmark",
            "cymatics",
            "hallucination",
            "fact check",
            "fact-check",
        )
    ):
        return False
    return any(h in m for h in _CONCEPT_HINTS)


def _looks_like_tool_dump(text: str) -> bool:
    low = (text or "").lower()
    hits = sum(1 for m in _LEAK_MARKERS if m in low)
    return hits >= 2 or "kalman filter" in low or "wave integrator" in low


def _clean_conceptual_answer(question: str) -> str:
    """Guaranteed user-safe answer for the AGI / context-window class of questions."""
    q = question.lower()
    if "agi" in q or "context" in q or "token" in q or "retrieval" in q:
        return (
            "Expanding context windows and token capacity is mostly **extending the limits of "
            "in-context information retrieval and continuity**, not by itself a clear path to AGI.\n\n"
            "What larger context actually buys you:\n"
            "• Longer documents, transcripts, and tool logs in one shot\n"
            "• Better multi-step tasks without reloading state every turn\n"
            "• Stronger “working memory” inside a single session\n\n"
            "What it does **not** automatically give you:\n"
            "• New reasoning algorithms or reliable causal world models\n"
            "• Continuous learning outside the prompt\n"
            "• Agency, goals, or grounded action in the real world\n"
            "• Guaranteed truthfulness (more tokens can also mean more fluent nonsense)\n\n"
            "A practical framing: context size is **capacity**. AGI needs capacity **plus** "
            "architecture, training objectives, memory beyond the window, verification, and "
            "evaluation under real distribution shift. Bigger windows help products and research "
            "workflows; they are not synonymous with general intelligence.\n\n"
            "Bottom line: treat long context as a powerful retrieval/coordination upgrade, "
            "not as proof of AGI."
        )
    return (
        "I can answer that directly. Rephrase if you want a deeper technical breakdown, "
        "or ask me to run a specific tool (sensors, verification, Lightfoot-Lambda)."
    )


def _summarize_tools_for_llm(tool_context: Dict[str, Any]) -> str:
    """Compact, non-JSON briefing so the model does not parrot internals."""
    if not tool_context:
        return ""
    bits: List[str] = []
    if "live_sensors" in tool_context:
        s = tool_context["live_sensors"]
        if not s.get("timeout_or_fail"):
            bits.append(
                f"Live sensors: Q(t)≈{s.get('Q_t', 'n/a')}, Dx≈{s.get('dx_instant', 'n/a')}, "
                f"source={s.get('source', 'n/a')}."
            )
    if "verify_claims" in tool_context:
        v = tool_context["verify_claims"]
        if not v.get("timeout_or_fail"):
            bits.append(f"Verification summary: {v.get('summary', 'done')}.")
    if "lambda_protocol" in tool_context:
        lp = tool_context["lambda_protocol"]
        st = lp.get("state") or {}
        if st:
            bits.append(
                f"LLP snapshot: mode={st.get('mode')}, command_ok={st.get('C')}, "
                f"stable={st.get('stable')} (do not dump full state)."
            )
    if "coherence_analysis" in tool_context:
        c = tool_context["coherence_analysis"]
        if not c.get("timeout_or_fail"):
            bits.append(f"Coherence: {c.get('diagnosis', c.get('recursion_integrity', ''))}.")
    if not bits:
        return ""
    return (
        "Internal tool notes (for your reasoning only — NEVER paste this block or raw JSON "
        "to the user):\n- " + "\n- ".join(bits)
    )


class CoherenceChatEngine:
    def __init__(self):
        _load_dotenv()
        self._tools = KernelToolRunner()
        self._sessions: Dict[str, List[ChatMessage]] = {}
        self._centroids: Dict[str, List[float]] = {}

    def _select_tools(self, message: str) -> List[str]:
        if _is_conceptual(message):
            return []

        tools = [t for t in self._tools.detect_tools(message) if t != "health"]
        m = message.lower()
        if any(w in m for w in ("verify", "hallucination", "fact check", "fact-check", "is this true")):
            if "verify_claims" not in tools:
                tools.append("verify_claims")
        if any(w in m for w in ("fatigue", "redundancy", "srec")) and "semantic_fatigue" not in tools:
            tools.append("semantic_fatigue")

        priority = [
            "verify_claims",
            "live_sensors",
            "lambda_protocol",
            "coherence_analysis",
            "equation_catalog",
            "semantic_fatigue",
            "primallang_cymatics",
            "benchmark",
        ]
        ordered = [t for t in priority if t in tools]
        for t in tools:
            if t not in ordered:
                ordered.append(t)
        return ordered[:3]

    async def _run_tool_safe(self, name: str, message: str) -> tuple[str, Any]:
        try:
            if name == "lambda_protocol":
                coro = self._tools.run(name, mode="guardian", message="authorize hold relay")
            elif name in ("verify_claims", "semantic_fatigue"):
                coro = self._tools.run(name, text=message, message=message)
            else:
                coro = self._tools.run(name)
            result = await asyncio.wait_for(coro, timeout=8.0)
            return name, result
        except Exception as e:
            log.warning("tool %s failed/timeout: %s", name, e)
            return name, {"error": str(e), "timeout_or_fail": True}

    async def _infer_hf(
        self,
        message: str,
        tool_brief: str,
        history: List[ChatMessage],
    ) -> tuple[str, str]:
        hist = "\n".join(f"{m.role}: {m.content[:300]}" for m in history[-4:])
        user_content = (
            f"{tool_brief}\n\n" if tool_brief else ""
        ) + f"Conversation:\n{hist}\n\nUser question:\n{message}\n\nRespond in clear prose only."
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ]
        result = await asyncio.wait_for(
            hf_chat_completion(messages, max_tokens=700, temperature=0.6),
            timeout=40.0,
        )
        return result["text"].strip(), result.get("model", "huggingface")

    async def _infer_gemini(self, message: str, tool_brief: str, history: List[ChatMessage]) -> str:
        key = _load_gemini_key()
        if not key:
            raise RuntimeError("No Gemini key")
        hist = "\n".join(f"{m.role}: {m.content[:300]}" for m in history[-4:])
        user_block = (
            f"{tool_brief}\n\n" if tool_brief else ""
        ) + f"Conversation:\n{hist}\n\nUser question:\n{message}\n\nRespond in clear prose only."
        async with httpx.AsyncClient(timeout=25.0) as client:
            for model in ("gemini-2.0-flash", "gemini-1.5-flash"):
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                resp = await client.post(
                    url,
                    params={"key": key},
                    json={
                        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                        "contents": [{"role": "user", "parts": [{"text": user_block}]}],
                        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 1200},
                    },
                )
                if resp.status_code == 404:
                    continue
                resp.raise_for_status()
                parts = resp.json()["candidates"][0]["content"]["parts"]
                return "".join(p["text"] for p in parts if "text" in p)
        raise RuntimeError("Gemini unavailable")

    def _finalize_reply(self, message: str, reply: str) -> str:
        reply = (reply or "").strip()
        if not reply or _looks_like_tool_dump(reply):
            log.warning("Replacing leaked/empty model reply with clean conceptual answer")
            return _clean_conceptual_answer(message)
        # Strip accidental leading ANALYSIS: labels
        reply = re.sub(r"^(ANALYSIS|CLAIM CONFIDENCE|KERNEL TOOLS)\s*:?\s*", "", reply, flags=re.I)
        return reply

    async def _score_semantic_coherence(self, session_id: str, reply: str) -> Optional[float]:
        try:
            emb = await asyncio.wait_for(hf_embeddings([reply]), timeout=4.0)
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

        conceptual = _is_conceptual(message)
        tools = [] if conceptual else self._select_tools(message)
        tool_context: Dict[str, Any] = {}

        if tools:
            results = await asyncio.gather(*[self._run_tool_safe(t, message) for t in tools])
            tool_context = {name: data for name, data in results}

        tool_brief = _summarize_tools_for_llm(tool_context)
        model = "local-kernel"
        reply = ""

        # Conceptual path: answer first without tool theater
        if conceptual and not tools:
            if load_hf_token():
                try:
                    reply, model = await self._infer_hf(message, "", self._sessions[session_id])
                except Exception as e:
                    log.warning("HF conceptual chat failed: %s", e)
            if not reply:
                try:
                    reply = await self._infer_gemini(message, "", self._sessions[session_id])
                    model = "gemini"
                except Exception:
                    reply = _clean_conceptual_answer(message)
                    model = "local-kernel"
        else:
            if load_hf_token():
                try:
                    reply, model = await self._infer_hf(message, tool_brief, self._sessions[session_id])
                except Exception as e:
                    log.warning("HF chat failed: %s", e)
            if not reply:
                try:
                    reply = await self._infer_gemini(message, tool_brief, self._sessions[session_id])
                    model = "gemini"
                except Exception:
                    reply = _clean_conceptual_answer(message) if conceptual else (
                        "I could not reach the language model. "
                        "Try again, or ask a specific tool question (sensors / verify / lambda)."
                    )
                    model = "local-kernel"

        reply = self._finalize_reply(message, reply)
        # Skip embedding score on conceptual answers (saves latency; optional later)
        sem_coh = None if conceptual else await self._score_semantic_coherence(session_id, reply)

        self._sessions[session_id].append(ChatMessage("user", message))
        self._sessions[session_id].append(ChatMessage("assistant", reply, tools_used=tools))

        return ChatResponse(
            reply=reply,
            tools_used=tools,
            kernel_state={},  # never expose raw kernel dumps to API clients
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
