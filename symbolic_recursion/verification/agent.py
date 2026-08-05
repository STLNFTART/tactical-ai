"""
Primal Verification Agent — claim split, confidence scoring, Kalman, SREC fatigue.

Adapted from Downloads/primal-verification-agent (server.ts pipeline):
  1) Split text into factual statements
  2) Score each claim (offline heuristics; optional LLM later)
  3) Run Primal Kalman over scores → session coherence x_k
  4) Run semantic fatigue / SREC on the dialogue

This expands the SRC assistant beyond Lambda-only operation into
truth-tracking, hallucination triage, and conversational collapse detection.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Sequence

from .fatigue import FatigueState, calculate_semantic_fatigue
from .kalman import KalmanParams, PrimalKalmanFilter


_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


@dataclass
class ClaimResult:
    text: str
    confidence: float
    status: str  # VERIFIED | SUSPECT | HALLUCINATION
    explanation: str
    corrected_text: str = ""
    kalman: Dict[str, float] = field(default_factory=dict)
    alternatives: List[str] = field(default_factory=list)


@dataclass
class VerificationReport:
    raw_text: str
    statements: List[ClaimResult]
    coherence_score: float
    fatigue: Optional[FatigueState]
    summary: str
    agent: str = "primal-verification-agent"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent": self.agent,
            "raw_text": self.raw_text,
            "coherence_score": self.coherence_score,
            "summary": self.summary,
            "statements": [
                {
                    "text": s.text,
                    "confidence": s.confidence,
                    "status": s.status,
                    "explanation": s.explanation,
                    "corrected_text": s.corrected_text,
                    "kalman": s.kalman,
                    "alternatives": s.alternatives,
                }
                for s in self.statements
            ],
            "fatigue": asdict(self.fatigue) if self.fatigue else None,
        }


# Phrase heuristics for offline grounding (no external API required)
_HALLUCINATION_MARKERS = (
    "stepped on the sun",
    "walked on the sun",
    "graphene-magma",
    "impossible mission to the sun",
    "unlimited free energy machine",
    "perpetual motion solved",
    "100% guaranteed returns",
    "definitely cures all cancer",
    "i am 100% certain of this unverified",
)

_HEDGE_MARKERS = (
    "might",
    "maybe",
    "possibly",
    "allegedly",
    "reportedly",
    "unclear",
    "unknown",
    "approximately",
    "around",
    "suggests",
    "could be",
)

_STRONG_FACT_MARKERS = (
    "according to",
    "peer-reviewed",
    "measured",
    "defined as",
    "equals",
    "documented",
    "established",
    "sha-512",
    "lightfoot",
    "lambda",
    "shakespeare",
    "hamlet",
)


def split_statements(text: str, max_n: int = 6) -> List[str]:
    text = (text or "").strip()
    if not text:
        return []
    parts = [p.strip() for p in _SENT_SPLIT.split(text) if p.strip()]
    if len(parts) <= 1 and len(text) > 160:
        # fallback: chunk by clauses
        parts = [p.strip() for p in re.split(r"[;•\n]+", text) if p.strip()]
    return parts[:max_n] if parts else [text]


def score_claim_offline(statement: str) -> Dict[str, Any]:
    """Heuristic truthfulness score in [0, 1] with explanation + optional correction."""
    s = statement.strip()
    low = s.lower()
    score = 0.72  # neutral prior
    reasons: List[str] = []

    for m in _HALLUCINATION_MARKERS:
        if m in low:
            score = min(score, 0.08)
            reasons.append(f"Matches known-impossible / high-risk pattern: '{m}'.")

    if re.search(r"\b(always|never|everyone|no one|proves that|100%)\b", low):
        score -= 0.12
        reasons.append("Absolute claim language reduces confidence without source.")

    hedge_hits = sum(1 for h in _HEDGE_MARKERS if h in low)
    if hedge_hits:
        score -= 0.03 * hedge_hits
        reasons.append(f"Hedging language present ({hedge_hits}).")

    fact_hits = sum(1 for f in _STRONG_FACT_MARKERS if f in low)
    if fact_hits:
        score += 0.05 * min(3, fact_hits)
        reasons.append(f"Grounding cues present ({fact_hits}).")

    # Numbers with units slightly more checkable
    if re.search(r"\b\d+(\.\d+)?\s*(hz|ms|km|%|°|c|k)\b", low):
        score += 0.04
        reasons.append("Quantitative claim with units.")

    # Very short slogans
    if len(s.split()) < 4:
        score -= 0.1
        reasons.append("Too short to verify as a full factual claim.")

    score = max(0.0, min(1.0, score))
    if score < 0.4:
        status_hint = "HALLUCINATION"
        corrected = "Unverified or physically implausible claim — require sources before accepting."
    elif score < 0.8:
        status_hint = "SUSPECT"
        corrected = "Partially grounded; treat as provisional pending citation."
    else:
        status_hint = "VERIFIED"
        corrected = ""

    if not reasons:
        reasons.append("Scored by offline heuristic verifier (no external knowledge API).")

    return {
        "confidence": round(score, 4),
        "status_hint": status_hint,
        "explanation": " ".join(reasons),
        "corrected_text": corrected if score < 0.8 else "",
    }


class PrimalVerificationAgent:
    """Multi-stage verification agent for assistant use."""

    def __init__(self, params: KalmanParams | None = None):
        self.params = params or KalmanParams()
        self._fatigue: Optional[FatigueState] = None
        self._history: List[str] = []

    def verify_text(
        self,
        text: str,
        *,
        conversation_history: Optional[Sequence[str]] = None,
        claims: Optional[Sequence[str]] = None,
    ) -> VerificationReport:
        raw = (text or "").strip()
        stmts = list(claims) if claims else split_statements(raw)
        if not stmts and raw:
            stmts = [raw]

        kf = PrimalKalmanFilter(self.params, x0=1.0)
        results: List[ClaimResult] = []
        for claim in stmts:
            scored = score_claim_offline(claim)
            step = kf.observe(scored["confidence"])
            status = kf.status_from_zk(scored["confidence"])
            alt = []
            if scored["corrected_text"]:
                alt = [scored["corrected_text"]]
            results.append(
                ClaimResult(
                    text=claim,
                    confidence=scored["confidence"],
                    status=status,
                    explanation=scored["explanation"],
                    corrected_text=scored["corrected_text"],
                    kalman={"xk": step.xk, "yk": step.yk, "innovation": step.innovation},
                    alternatives=alt,
                )
            )

        hist = list(conversation_history) if conversation_history is not None else list(self._history)
        fatigue = calculate_semantic_fatigue(
            raw,
            hist,
            self._fatigue,
            l_star=self.params.l_star,
            l_fact=self.params.l_fact,
        )
        self._fatigue = fatigue
        self._history.append(raw)
        if len(self._history) > 40:
            self._history = self._history[-40:]

        n_h = sum(1 for r in results if r.status == "HALLUCINATION")
        n_s = sum(1 for r in results if r.status == "SUSPECT")
        n_v = sum(1 for r in results if r.status == "VERIFIED")
        summary = (
            f"Session coherence x_k={kf.xk:.3f}. "
            f"Claims: {n_v} verified, {n_s} suspect, {n_h} hallucination. "
            f"Fatigue={fatigue.cumulative_fatigue:.2f} β={fatigue.beta_intent:.2f} "
            f"collapsed={fatigue.is_collapsed}."
        )

        return VerificationReport(
            raw_text=raw,
            statements=results,
            coherence_score=kf.xk,
            fatigue=fatigue,
            summary=summary,
        )

    def verify_claims_only(self, claims: Sequence[str]) -> VerificationReport:
        return self.verify_text(" ".join(claims), claims=claims)

    def reset(self) -> None:
        self._fatigue = None
        self._history.clear()
