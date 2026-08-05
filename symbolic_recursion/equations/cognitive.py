"""
Cognitive overload logic — start of the Symbolic Recursion paper stack.

Source (Donte Lightfoot / data.txt, Full_Equations compilation):

  μ_T(t)  = |BPE(S_t)| / T_max          token load factor ∈ [0, 1]
  Θ'(t)   = Θ(t) · (1 − μ_T(t))         degraded composite input
  α(t)    = α₀ + κ · dμ_T/dt            optional chaos / volatility mode
  Δx(t)   = ∫₀ᵗ α(τ) · Θ'(τ) dτ         overload-aware Dx

Also:
  σ_looper = ΔT_unauthorized / T_total  focus-depletion (trauma / unauthorized load)
  sovereign reset: if R(n) ∉ S → violation
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional, Sequence

import numpy as np

from ..kernel import MU_DEFAULT, SymbolicRecursionKernel, composite_q


def token_load_factor(token_count: float, t_max: float = 128_000.0) -> float:
    """μ_T(t) = |tokens| / T_max clipped to [0, 1]."""
    if t_max <= 0:
        return 1.0
    return float(max(0.0, min(1.0, token_count / t_max)))


def degrade_theta(theta: float, mu_t: float) -> float:
    """Θ'(t) = Θ(t) · (1 − μ_T(t))."""
    return float(theta) * (1.0 - float(max(0.0, min(1.0, mu_t))))


def chaos_alpha(alpha0: float, kappa: float, d_mu_dt: float) -> float:
    """α(t) = α₀ + κ · dμ_T/dt — rapid token floods raise gain volatility."""
    return float(alpha0) + float(kappa) * float(d_mu_dt)


def sigma_looper(delta_t_unauthorized: float, t_total: float) -> float:
    """σ_looper = ΔT_unauthorized / T_total — mental-focus distortion measure."""
    if t_total <= 0:
        return 1.0
    return float(max(0.0, min(1.0, delta_t_unauthorized / t_total)))


def sovereign_reset_violation(recursion_ids: Sequence[str], sovereign_set: Sequence[str]) -> List[str]:
    """Return R(n) ∉ S — loops without permission."""
    allowed = set(sovereign_set)
    return [r for r in recursion_ids if r not in allowed]


@dataclass
class CognitiveOverloadState:
    """Snapshot of overload-aware kernel state."""

    mu_t: float
    theta: float
    theta_prime: float
    alpha: float
    dx: float
    d_mu_dt: float
    sigma_looper: float
    overload_level: str  # calm | strain | saturated | critical
    history_dx: List[float] = field(default_factory=list)


class CognitiveOverloadEngine:
    """
    First paper block: make the SRC kernel conscious of symbolic density.

    Overload degrades Θ → Θ' so Δx integrates cognitive strain, not raw signal.
    """

    def __init__(
        self,
        *,
        alpha0: float = 1.0,
        kappa: float = 0.5,
        t_max: float = 128_000.0,
        mu_kernel: float = MU_DEFAULT,
        strain_threshold: float = 0.45,
        sat_threshold: float = 0.75,
        critical_threshold: float = 0.92,
    ):
        self.alpha0 = alpha0
        self.kappa = kappa
        self.t_max = t_max
        self.strain_threshold = strain_threshold
        self.sat_threshold = sat_threshold
        self.critical_threshold = critical_threshold
        self._kernel = SymbolicRecursionKernel(a=alpha0, mu=mu_kernel)
        self._prev_mu: Optional[float] = None
        self.history: List[CognitiveOverloadState] = []

    def _level(self, mu_t: float) -> str:
        if mu_t >= self.critical_threshold:
            return "critical"
        if mu_t >= self.sat_threshold:
            return "saturated"
        if mu_t >= self.strain_threshold:
            return "strain"
        return "calm"

    def step(
        self,
        theta: float,
        *,
        token_count: float = 0.0,
        mu_t: Optional[float] = None,
        dt: float = 0.01,
        unauthorized_time: float = 0.0,
        total_time: float = 1.0,
    ) -> CognitiveOverloadState:
        """One discrete overload-aware integration step."""
        if mu_t is None:
            mu_t = token_load_factor(token_count, self.t_max)
        mu_t = float(max(0.0, min(1.0, mu_t)))

        if self._prev_mu is None:
            d_mu = 0.0
        else:
            d_mu = (mu_t - self._prev_mu) / max(dt, 1e-12)
        self._prev_mu = mu_t

        alpha = chaos_alpha(self.alpha0, self.kappa, d_mu)
        theta_p = degrade_theta(theta, mu_t)

        # Temporarily set gain for this step
        prev_a = self._kernel.a
        self._kernel.a = alpha
        dx = self._kernel.step(theta_p, dt=dt)
        self._kernel.a = prev_a

        st = CognitiveOverloadState(
            mu_t=mu_t,
            theta=float(theta),
            theta_prime=theta_p,
            alpha=alpha,
            dx=float(dx),
            d_mu_dt=float(d_mu),
            sigma_looper=sigma_looper(unauthorized_time, total_time),
            overload_level=self._level(mu_t),
            history_dx=list(self._kernel.history[-64:]),
        )
        self.history.append(st)
        return st

    def integrate_series(
        self,
        theta_series: np.ndarray,
        token_series: Optional[np.ndarray] = None,
        *,
        dt: float = 0.01,
    ) -> List[CognitiveOverloadState]:
        """Integrate Θ series under optional per-step token load."""
        self.reset()
        n = len(theta_series)
        if token_series is None:
            token_series = np.zeros(n)
        out: List[CognitiveOverloadState] = []
        for th, tok in zip(theta_series, token_series):
            out.append(self.step(float(th), token_count=float(tok), dt=dt))
        return out

    def from_q_components(
        self,
        dt_dev: float,
        dp_dev: float,
        dem_dev: float,
        dw_dev: float,
        *,
        token_count: float = 0.0,
        dt: float = 0.01,
    ) -> CognitiveOverloadState:
        """Build Θ from environmental deviations then apply overload."""
        theta = composite_q(dt_dev, dp_dev, dem_dev, dw_dev)
        return self.step(theta, token_count=token_count, dt=dt)

    def reset(self) -> None:
        self._kernel.state = 0.0
        self._kernel.history.clear()
        self._prev_mu = None
        self.history.clear()

    def diagnose(self) -> dict:
        """Paper-ready diagnosis of latest overload state."""
        if not self.history:
            return {"status": "no_data"}
        last = self.history[-1]
        return {
            "status": last.overload_level,
            "mu_T": last.mu_t,
            "theta": last.theta,
            "theta_prime": last.theta_prime,
            "alpha_effective": last.alpha,
            "dx": last.dx,
            "d_mu_dt": last.d_mu_dt,
            "sigma_looper": last.sigma_looper,
            "degradation_pct": round(100.0 * last.mu_t, 2),
            "message": {
                "calm": "Symbolic density within capacity; full Θ response.",
                "strain": "Cognitive strain rising; signal clarity reduced.",
                "saturated": "Token / symbolic saturation; model is overloaded.",
                "critical": "Critical overload — damp decisions, filter inputs.",
            }.get(last.overload_level, ""),
            "equations": [
                "mu_T = tokens / T_max",
                "Theta' = Theta * (1 - mu_T)",
                "alpha = alpha0 + kappa * d(mu_T)/dt",
                "Dx = integral alpha * Theta' dt",
            ],
        }
