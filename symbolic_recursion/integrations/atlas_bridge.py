"""
3IA Atlas repository bridge — recursive exponential memory kernel.

From main.tex:
  ∂n/∂t = -λn + β ∫ K(τ) n(t-τ) dτ + S(ω,T)
  K(τ) = α e^{-α τ}
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List

import numpy as np


@dataclass
class AtlasParameters:
    """Constants from 3IA Atlas / gateway STK."""
    lambda_decay: float = 0.16905  # μ ≈ Lightfoot constant
    beta: float = 0.091
    alpha_memory: float = 0.52
    d_attractor: float = 149.999
    s_ratio: float = 23.0983417
    scaling_s: float = -7.915


class AtlasBridge:
    """Recursive Planck / integro-differential model from 3IA Atlas."""

    def __init__(self, params: AtlasParameters | None = None):
        self.p = params or AtlasParameters()

    def memory_kernel(self, tau: np.ndarray) -> np.ndarray:
        return self.p.alpha_memory * np.exp(-self.p.alpha_memory * tau)

    def recursive_convolution(self, signal: np.ndarray, *, dt: float = 0.01) -> np.ndarray:
        """Discrete approximation of β ∫ K(τ) n(t-τ) dτ."""
        n = len(signal)
        tau = np.arange(n) * dt
        k = self.memory_kernel(tau)
        k /= np.sum(k) + 1e-12
        conv = np.convolve(signal, k, mode="full")[:n]
        return self.p.beta * conv * dt

    def evolve(self, source: np.ndarray, *, dt: float = 0.01) -> np.ndarray:
        """
        ∂n/∂t = -λn + β∫K(τ)n(t-τ)dτ + S
        Euler integration over source term S.
        """
        n_out = np.empty_like(source)
        state = 0.0
        for i, s in enumerate(source):
            memory = 0.0
            for j in range(i + 1):
                tau = (i - j) * dt
                memory += self.memory_kernel(np.array([tau]))[0] * (n_out[j] if j < i else state)
            memory *= self.p.beta * dt
            dndt = -self.p.lambda_decay * state + memory + s
            state += dndt * dt
            n_out[i] = state
        return n_out

    def spectral_envelope(self, omega: np.ndarray) -> np.ndarray:
        """R(ω) cryptical envelope from 3IA Atlas."""
        a = -omega**2 + self.p.alpha_memory * (self.p.lambda_decay - self.p.beta)
        b = omega * (self.p.alpha_memory + self.p.lambda_decay)
        return (omega**2 + self.p.alpha_memory**2) / (a**2 + b**2 + 1e-12)

    def fuse_with_symbolic_recursion(
        self,
        q_series: np.ndarray,
        dx_series: np.ndarray,
    ) -> dict:
        """Fuse Atlas recursive memory with symbolic recursion output."""
        atlas_evolution = self.evolve(q_series)
        envelope_peak = float(np.max(self.spectral_envelope(np.linspace(0.1, 10, 100))))
        offset = abs(float(dx_series[-1]) - self.p.d_attractor)
        converged = offset < 1e-2 or abs(float(dx_series[-1])) < self.p.d_attractor

        return {
            "atlas_final_state": float(atlas_evolution[-1]),
            "dx_final": float(dx_series[-1]),
            "attractor": self.p.d_attractor,
            "offset_from_attractor": offset,
            "converged": converged,
            "envelope_peak": envelope_peak,
            "scaling_bound": self.p.scaling_s * math.log(self.p.s_ratio),
        }