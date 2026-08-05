"""
Semantic Fatigue + Symbolic Recursive Echo Collapse (SREC).

Ported from primal-verification-agent (src/utils/fatigue.ts).

  f(τ) ≈ lexical diversity
  β decays under redundancy
  O(f)(t) ≈ Σ β · f  (wave integrator)
  collapse if β < 0.35 or redundancy > 0.75
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional


_WORD_RE = re.compile(r"[a-zA-Z]{4,}")


@dataclass
class FatigueState:
    lexical_diversity: float
    redundancy_score: float
    cumulative_fatigue: float
    word_frequency: Dict[str, int] = field(default_factory=dict)
    top_repeated_words: List[Dict[str, object]] = field(default_factory=list)
    beta_intent: float = 1.0
    echo_integrand: float = 0.0
    wave_integrator: float = 0.0
    is_collapsed: bool = False
    collapse_factor: float = 1.0


def calculate_semantic_fatigue(
    text: str,
    conversation_history: Optional[List[str]] = None,
    last_state: Optional[FatigueState] = None,
    *,
    l_star: float = 0.5,
    l_fact: float = 1.0,
) -> FatigueState:
    history = conversation_history or []
    combined = " ".join([text or "", *history])
    clean_words = [w.lower() for w in _WORD_RE.findall(combined)]
    current_words = [w.lower() for w in _WORD_RE.findall(text or "")]

    if not current_words:
        prev_f = last_state.cumulative_fatigue if last_state else 0.0
        return FatigueState(
            lexical_diversity=1.0,
            redundancy_score=0.0,
            cumulative_fatigue=prev_f * math.exp(-l_star),
            word_frequency={},
            top_repeated_words=[],
            beta_intent=last_state.beta_intent if last_state else 1.0,
            echo_integrand=0.0,
            wave_integrator=last_state.wave_integrator if last_state else 0.0,
            is_collapsed=bool(last_state and last_state.is_collapsed),
            collapse_factor=last_state.collapse_factor if last_state else 1.0,
        )

    word_freq: Dict[str, int] = {}
    for w in clean_words:
        word_freq[w] = word_freq.get(w, 0) + 1

    unique = len(set(current_words))
    lexical_diversity = unique / max(1, len(current_words))

    sorted_freq = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    repeat_overhead = 0.0
    for _, count in sorted_freq:
        if count > 1:
            repeat_overhead += math.log2(count) * 0.15
    redundancy_score = min(1.0, repeat_overhead)

    echo_integrand = lexical_diversity
    previous_wave = last_state.wave_integrator if last_state else 0.0
    previous_beta = last_state.beta_intent if last_state else 1.0

    if redundancy_score > 0.15:
        beta_intent = previous_beta * max(0.01, 1.0 - (redundancy_score * 0.4 * l_fact))
    else:
        beta_intent = min(1.0, previous_beta + 0.05 * l_star)

    wave_integrator = previous_wave + beta_intent * echo_integrand

    collapse_factor = last_state.collapse_factor if last_state else 1.0
    is_collapsed = False
    if beta_intent < 0.35 or redundancy_score > 0.75:
        is_collapsed = True
        collapse_factor = max(0.0, collapse_factor - 0.4)
    else:
        is_collapsed = bool(last_state and last_state.is_collapsed and collapse_factor < 0.9)
        collapse_factor = min(1.0, collapse_factor + 0.1)

    exp_decay = math.exp(-l_star)
    input_stimulus = (1.0 - lexical_diversity) + redundancy_score
    prev_fatigue = last_state.cumulative_fatigue if last_state else 0.0
    raw_fatigue = prev_fatigue * exp_decay + l_fact * input_stimulus * 0.25
    if is_collapsed:
        raw_fatigue = min(1.0, raw_fatigue + (1.0 - collapse_factor) * 0.5)
    cumulative_fatigue = max(0.0, min(1.0, raw_fatigue))

    return FatigueState(
        lexical_diversity=lexical_diversity,
        redundancy_score=redundancy_score,
        cumulative_fatigue=cumulative_fatigue,
        word_frequency=word_freq,
        top_repeated_words=[{"word": w, "count": c} for w, c in sorted_freq[:5]],
        beta_intent=beta_intent,
        echo_integrand=echo_integrand,
        wave_integrator=wave_integrator,
        is_collapsed=is_collapsed,
        collapse_factor=collapse_factor,
    )
