"""
Primal Logic recursive Kalman-style coherence filter.

Ported from primal-verification-agent (src/utils/kalman.ts + server.ts):

  ν_k = z_k − x_{k−1}
  y_k = e^(−ℓ* Δt) y_{k−1} + (ℓ_fact / ℓ*) (1 − e^(−ℓ* Δt)) ν_k
  x_k = clip(x_{k−1} + K · y_k, 0, 1)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class KalmanParams:
    l_star: float = 0.5  # forgetting / decay
    l_fact: float = 1.0  # gain / importance
    gain_k: float = 0.8  # Kalman gain K
    dt: float = 1.0


@dataclass
class KalmanStep:
    xk: float
    yk: float
    innovation: float
    zk: float


def update_primal_kalman(
    prev_xk: float,
    prev_yk: float,
    zk: float,
    params: KalmanParams | None = None,
) -> KalmanStep:
    p = params or KalmanParams()
    l_star = max(p.l_star, 1e-9)
    innovation = float(zk) - float(prev_xk)
    exp_decay = __import__("math").exp(-l_star * p.dt)
    factor = p.l_fact / l_star
    yk = exp_decay * prev_yk + factor * (1.0 - exp_decay) * innovation
    xk = prev_xk + p.gain_k * yk
    xk = max(0.0, min(1.0, xk))
    return KalmanStep(xk=xk, yk=yk, innovation=innovation, zk=float(zk))


class PrimalKalmanFilter:
    """Sequential claim-coherence tracker across a session."""

    def __init__(self, params: KalmanParams | None = None, x0: float = 1.0):
        self.params = params or KalmanParams()
        self.xk = float(x0)
        self.yk = 0.0
        self.history: List[KalmanStep] = []

    def observe(self, zk: float) -> KalmanStep:
        step = update_primal_kalman(self.xk, self.yk, zk, self.params)
        self.xk, self.yk = step.xk, step.yk
        self.history.append(step)
        return step

    def observe_sequence(self, scores: List[float]) -> List[KalmanStep]:
        return [self.observe(z) for z in scores]

    def reset(self, x0: float = 1.0) -> None:
        self.xk = float(x0)
        self.yk = 0.0
        self.history.clear()

    def status_from_zk(self, zk: float) -> str:
        if zk < 0.4:
            return "HALLUCINATION"
        if zk < 0.8:
            return "SUSPECT"
        return "VERIFIED"
