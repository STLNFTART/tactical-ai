"""
DBITS gate families 1–10 (§6.5) with Lyapunov / contraction certificates.

Maps to spine: Identity-Memory, Prepare-Memory, Forget, Feedback-Stabilize,
NonMarkov-Evolve, Memory-Read/Write, Entangle-Memory, Decay-Bounded, Lyapunov-Reset.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Tuple

import numpy as np

from .core import DbitParams, lyapunov_V, step_dbit


def _f1_identity(x: float, m: float, **kw) -> Tuple[float, float]:
    return x, m


def _f2_write(x: float, m: float, *, lam: float = 0.3, y: float = 0.0, **kw) -> Tuple[float, float]:
    # Prepare/Write memory toward target y
    return x, (1 - lam) * m + lam * y


def _f3_feedback(x: float, m: float, *, delta: float = 0.3, kappa: float = 0.05, **kw) -> Tuple[float, float]:
    return (1 - delta) * x + kappa * m, m


def _f4_forget(x: float, m: float, *, gamma: float = 0.25, **kw) -> Tuple[float, float]:
    return x, (1 - gamma) * m


def _f5_cross_memory(x: float, m: float, *, a11=0.2, a12=0.08, a21=0.04, a22=0.2, **kw) -> Tuple[float, float]:
    # Multi-dbit memory block on scalar proxy (x,m)
    xn = a11 * x + a12 * m
    mn = a21 * x + a22 * m
    return xn, mn


def _f6_entangle(x: float, m: float, *, theta: float = 0.3, **kw) -> Tuple[float, float]:
    # unitary rotation on (x,m) plane — Lyapunov-neutral on V for SO(2)
    c, s = np.cos(theta), np.sin(theta)
    return c * x - s * m, s * x + c * m


def _f7_reservoir(x: float, m: float, *, Wm: float = 0.7, Wy: float = 0.2, y: float = 0.0, **kw) -> Tuple[float, float]:
    return x, Wm * m + Wy * y


def _f8_dissipative(x: float, m: float, *, eta_Q: float = 0.85, **kw) -> Tuple[float, float]:
    return eta_Q * x, m


def _f9_kernel(x: float, m: float, *, p: DbitParams | None = None, **kw) -> Tuple[float, float]:
    return step_dbit(x, m, p or DbitParams())


def _f10_measurement(x: float, m: float, *, lam: float = 0.3, gamma: float = 0.2, y: float = 0.0, **kw) -> Tuple[float, float]:
    # write ∘ forget
    m_w = (1 - lam) * m + lam * y
    m_f = (1 - gamma) * m_w
    return x, m_f


GATE_FAMILIES: Dict[str, Dict[str, Any]] = {
    "F1_identity_memory": {
        "id": 1,
        "name": "Identity-Memory",
        "spine": "piqb.gate.identity_memory",
        "claim": "Lyapunov-neutral (ΔV=0)",
        "fn": _f1_identity,
        "equation": "§6.5 Family 1",
    },
    "F2_prepare_write": {
        "id": 2,
        "name": "Prepare-Memory / Write",
        "spine": "piqb.gate.prepare_memory",
        "claim": "η_M=1-λ < 1 memory contraction toward target",
        "fn": _f2_write,
        "equation": "§6.5 Family 2",
    },
    "F3_feedback_stabilize": {
        "id": 3,
        "name": "Feedback-Stabilize",
        "spine": "piqb.gate.feedback_stabilize",
        "claim": "|x'| ≤ |1-δ||x| + |κ||m|",
        "fn": _f3_feedback,
        "equation": "§6.5 Family 3",
    },
    "F4_forget": {
        "id": 4,
        "name": "Forget-Gate",
        "spine": "piqb.gate.forget_gate",
        "claim": "η_M=1-γ pure memory contraction",
        "fn": _f4_forget,
        "equation": "§6.5 Family 4",
    },
    "F5_cross_memory": {
        "id": 5,
        "name": "NonMarkov / Cross-Memory",
        "spine": "piqb.gate.nonmarkov_evolve",
        "claim": "||A||_2 < 1 multi-dbit memory",
        "fn": _f5_cross_memory,
        "equation": "§6.5 Family 5",
    },
    "F6_entangle_memory": {
        "id": 6,
        "name": "Entangle-Memory",
        "spine": "piqb.gate.entangle_memory",
        "claim": "memory-neutral entangler Lyapunov-neutral on z-mode",
        "fn": _f6_entangle,
        "equation": "§6.5 Family 6",
    },
    "F7_reservoir": {
        "id": 7,
        "name": "Memory-Read / Reservoir",
        "spine": "piqb.gate.memory_read",
        "claim": "|Wm|<1 reservoir contraction",
        "fn": _f7_reservoir,
        "equation": "§6.5 Family 7",
    },
    "F8_decay_bounded": {
        "id": 8,
        "name": "Decay-Bounded / Dissipative",
        "spine": "piqb.gate.decay_bounded",
        "claim": "η_Q<1 quantum mode contraction",
        "fn": _f8_dissipative,
        "equation": "§6.5 Family 8",
    },
    "F9_pl_kernel": {
        "id": 9,
        "name": "Memory-Write / PL Kernel",
        "spine": "piqb.gate.memory_write",
        "claim": "full PL map ρ(J)<1 inside Eq.107 box",
        "fn": _f9_kernel,
        "equation": "§6.5 Family 9 / Eq.101–107",
    },
    "F10_lyapunov_reset": {
        "id": 10,
        "name": "Lyapunov-Reset / Measurement",
        "spine": "piqb.gate.lyapunov_reset",
        "claim": "write∘forget gain (1-γ)(1-λ)<1",
        "fn": _f10_measurement,
        "equation": "§6.5 Family 10",
    },
}


def list_gates() -> List[Dict[str, Any]]:
    return [
        {
            "key": k,
            "id": v["id"],
            "name": v["name"],
            "spine": v["spine"],
            "claim": v["claim"],
            "equation": v["equation"],
        }
        for k, v in GATE_FAMILIES.items()
    ]


def apply_gate(
    name: str,
    x: float = 0.5,
    m: float = 0.2,
    **kwargs,
) -> Dict[str, Any]:
    if name not in GATE_FAMILIES:
        # allow short names F1..F10
        for k, v in GATE_FAMILIES.items():
            if name.upper() == f"F{v['id']}" or name == str(v["id"]):
                name = k
                break
    if name not in GATE_FAMILIES:
        raise KeyError(f"Unknown gate {name}. Use one of: {list(GATE_FAMILIES)}")
    meta = GATE_FAMILIES[name]
    xn, mn = meta["fn"](float(x), float(m), **kwargs)
    return {
        "gate": name,
        "id": meta["id"],
        "name": meta["name"],
        "spine": meta["spine"],
        "equation": meta["equation"],
        "claim": meta["claim"],
        "input": {"x": x, "m": m},
        "output": {"x": xn, "m": mn},
        "V_in": lyapunov_V(x, m),
        "V_out": lyapunov_V(xn, mn),
        "dV": lyapunov_V(xn, mn) - lyapunov_V(x, m),
    }
