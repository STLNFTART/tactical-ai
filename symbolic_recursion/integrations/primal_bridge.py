"""Bridge to primal-trading / primallang physics engines."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from ..kernel import MetaOperator, SymbolicRecursionKernel, composite_q


def _import_primal_trading():
    root = Path(__file__).resolve().parents[2].parent / "primal-trading"
    if root.exists() and str(root) not in sys.path:
        sys.path.insert(0, str(root))
    try:
        from primal_trading.primal_kernel import EWICIntegrator, primal_closed, saturate
        from primal_trading.constants import ALPHA, LAMBDA, MU
        return EWICIntegrator, primal_closed, saturate, ALPHA, LAMBDA, MU
    except ImportError:
        return None


def _import_primallang_physics():
    candidates = [
        Path(__file__).resolve().parents[2].parent
        / "primal-lang-evolution"
        / "sources"
        / "local-downloads"
        / "extracted"
        / "primallang_v3"
        / "primallang_v3",
    ]
    for root in candidates:
        if root.exists() and str(root) not in sys.path:
            sys.path.insert(0, str(root))
    try:
        from primallang.physics import (
            QuantumState,
            ripple_field,
            modal_response,
            plate_eigenfrequency,
            PlateConfig,
        )
        return QuantumState, ripple_field, modal_response, plate_eigenfrequency, PlateConfig
    except ImportError:
        return None


class PrimalBridge:
    """Unifies symbolic recursion with existing Primal Logic kernels."""

    def __init__(self, *, a: float = 1.0, b: float = 0.091, mu: float = 0.16905):
        self.kernel = SymbolicRecursionKernel(a=a, mu=mu)
        self.meta = MetaOperator(b=b, mu=mu)
        self._trading = _import_primal_trading()
        self._physics = _import_primallang_physics()

    @property
    def engines_available(self) -> Dict[str, bool]:
        return {
            "primal_trading": self._trading is not None,
            "primallang_physics": self._physics is not None,
        }

    def process_q_series(self, q_values: List[float], *, dt: float = 3600.0) -> Dict[str, Any]:
        q = np.asarray(q_values, dtype=float)
        dx = self.kernel.integrate_series(q, dt=dt)
        of = self.meta.apply_series(q, dt=dt)

        result: Dict[str, Any] = {
            "dx_final": float(dx[-1]),
            "of_final": float(of[-1]),
            "coherence_trajectory": dx.tolist(),
        }

        if self._trading:
            EWICIntegrator, primal_closed, saturate, ALPHA, LAMBDA, MU = self._trading
            ewic = EWICIntegrator(lam=LAMBDA)
            spatial_weights = []
            for i, qv in enumerate(q_values):
                r_norm = abs(qv) / (max(abs(v) for v in q_values) + 1e-9)
                pw = primal_closed(r_norm, i * dt, alpha=ALPHA, lam=LAMBDA)
                spatial_weights.append(pw)
                ewic.step(qv, theta=pw, dt=dt / 3600.0)
            result["ewic_control"] = ewic.integral
            result["spatial_weights_mean"] = float(np.mean(spatial_weights))

        if self._physics:
            QuantumState, ripple_field, modal_response, plate_eigenfrequency, PlateConfig = self._physics
            plate = PlateConfig()
            f_11 = plate_eigenfrequency(1, 1, plate)
            drive = 2 * math.pi * f_11
            ripple = [ripple_field(r=0.1 * i, t=i * 0.01, freq=f_11) for i in range(min(20, len(q)))]
            modal = modal_response(drive, f_11)
            result["physics"] = {
                "eigenfrequency_hz": f_11,
                "modal_response": modal,
                "ripple_sample": ripple[:5],
                "quantum_probabilities": QuantumState.from_bloch(0.5, 0.3).probabilities(),
            }

        return result

    def from_sensor_snapshots(self, snapshots: List[Any], *, dt: float = 3600.0) -> Dict[str, Any]:
        q_values = [s.q_t for s in snapshots]
        return self.process_q_series(q_values, dt=dt)