"""
BCI integral kernel bank — Primal Logic × BCI (50 public forms).

Source: *Primal Logic x BCI Logic: 50 Mathematical Integration Examples*
(Donte Lightfoot, June 30, 2025). Redacted proprietary scales are replaced
with publishable defaults so the catalog can run in the SRC engine for paper prep.
"""

from __future__ import annotations

from typing import Callable, Dict

import numpy as np


KernelFn = Callable[[np.ndarray, np.ndarray], np.ndarray]


def _integrate(y: np.ndarray, x: np.ndarray) -> float:
    """Trapezoidal integral compatible with NumPy 1.x and 2.x."""
    trap = getattr(np, "trapezoid", None) or getattr(np, "trapz")
    return float(trap(y, x))


def _make_bank() -> Dict[str, KernelFn]:
    """Named kernels K_j(lag) used as Θ(τ)·K(t−τ)."""

    def wrap(name: str, k_of_lag: Callable[[np.ndarray], np.ndarray]) -> KernelFn:
        def fn(theta: np.ndarray, t: np.ndarray) -> np.ndarray:
            n = len(t)
            out = np.zeros(n, dtype=float)
            for i in range(1, n):
                lag = t[i] - t[: i + 1]
                out[i] = _integrate(theta[: i + 1] * k_of_lag(lag), t[: i + 1])
            return out

        fn.__name__ = name
        return fn

    mu = 0.16905
    bank: Dict[str, KernelFn] = {
        "exp_smooth": wrap("exp_smooth", lambda L: np.exp(-mu * L)),
        "inv_sqrt": wrap("inv_sqrt", lambda L: 1.0 / np.sqrt(L + 1e-6)),
        "cos_res": wrap("cos_res", lambda L: np.cos(2 * np.pi * 0.5 * L)),
        "sin_phase": wrap("sin_phase", lambda L: np.sin(2 * np.pi * 0.5 * L)),
        "exp_scale": wrap("exp_scale", lambda L: np.exp(-2 * mu * L)),
        "window_center": wrap("window_center", lambda L: np.exp(-((L - 0.5) ** 2) / 0.05)),
        "poly_ramp": wrap("poly_ramp", lambda L: L**2),
        "sigmoid_gate": wrap("sigmoid_gate", lambda L: 1.0 / (1.0 + np.exp(-(L - 0.5) * 10))),
        "band_limit": wrap("band_limit", lambda L: np.sinc(2 * L)),
        "tanh_sat": wrap("tanh_sat", lambda L: np.tanh(L)),
        "gaussian_erp": wrap("gaussian_erp", lambda L: np.exp(-(L**2) / (2 * 0.1**2))),
        "ramp_decay": wrap("ramp_decay", lambda L: np.maximum(0.0, 1.0 - L) * np.exp(-mu * L)),
        "frac_memory": wrap("frac_memory", lambda L: 1.0 / ((L + 1e-6) ** 0.3)),
        "log_drift": wrap("log_drift", lambda L: np.log1p(L)),
        "sinc_band": wrap("sinc_band", lambda L: np.sinc(L)),
        "sym_exp": wrap("sym_exp", lambda L: np.exp(-mu * np.abs(L - 0.25))),
        "cum_rise": wrap("cum_rise", lambda L: 1.0 - np.exp(-3 * L)),
        "gauss_center": wrap("gauss_center", lambda L: np.exp(-((L - 0.2) ** 2) / 0.02)),
        "lorentz": wrap("lorentz", lambda L: 1.0 / (1.0 + (L / 0.15) ** 2)),
        "combined_decay": wrap("combined_decay", lambda L: np.exp(-mu * L) * (1 + 0.2 * L)),
        "osc_burst": wrap("osc_burst", lambda L: np.exp(-mu * L) * np.sin(4 * np.pi * L)),
        "laplacian_decay": wrap("laplacian_decay", lambda L: np.exp(-np.abs(L) / 0.1)),
        "sigmoid_soft": wrap("sigmoid_soft", lambda L: 1.0 / (1.0 + np.exp(-5 * (L - 0.3)))),
        "arctan_sat": wrap("arctan_sat", lambda L: np.arctan(L)),
        "gamma_delay": wrap("gamma_delay", lambda L: (L**2) * np.exp(-3 * L)),
        "hyperbolic": wrap("hyperbolic", lambda L: 1.0 / np.cosh(2 * L + 1e-6)),
        "sinc_sq": wrap("sinc_sq", lambda L: np.sinc(L) ** 2),
        "log_decay": wrap("log_decay", lambda L: 1.0 / (1.0 + np.log1p(5 * L))),
        "nl_accum": wrap("nl_accum", lambda L: np.tanh(2 * L) * L),
        "damped_cos": wrap("damped_cos", lambda L: np.exp(-mu * L) * np.cos(2 * np.pi * L)),
        "band_reg": wrap("band_reg", lambda L: np.sinc(L) * np.exp(-0.5 * L)),
        "exp_poly": wrap("exp_poly", lambda L: np.exp(-mu * L) * (1 + L + 0.5 * L**2)),
        "ctrl_ramp": wrap("ctrl_ramp", lambda L: np.clip(L / 0.5, 0, 1) * np.exp(-mu * L)),
        "abs_sin": wrap("abs_sin", lambda L: np.abs(np.sin(2 * np.pi * L))),
        "lorentz_osc": wrap("lorentz_osc", lambda L: np.cos(2 * np.pi * L) / (1 + (L / 0.2) ** 2)),
        "soft_root": wrap("soft_root", lambda L: 1.0 / np.sqrt(1 + L)),
        "gauss_osc": wrap("gauss_osc", lambda L: np.exp(-(L**2) / 0.08) * np.sin(3 * np.pi * L)),
        "exp_log_norm": wrap("exp_log_norm", lambda L: np.exp(-mu * L) / (1 + np.log1p(L))),
        "power_law": wrap("power_law", lambda L: 1.0 / ((1 + L) ** 1.5)),
        "double_exp": wrap("double_exp", lambda L: np.exp(-mu * L) - np.exp(-3 * mu * L)),
        "raised_cos": wrap("raised_cos", lambda L: 0.5 * (1 + np.cos(np.pi * np.clip(L / 1.0, 0, 1)))),
        "mexican_hat": wrap(
            "mexican_hat",
            lambda L: (1 - (L / 0.15) ** 2) * np.exp(-0.5 * (L / 0.15) ** 2),
        ),
        "butter_like": wrap("butter_like", lambda L: 1.0 / (1 + (L / 0.25) ** 4)),
        "exp_sin2": wrap("exp_sin2", lambda L: np.exp(-mu * L) * np.sin(np.pi * L) ** 2),
        "tri_window": wrap("tri_window", lambda L: np.maximum(0.0, 1.0 - np.abs(L - 0.3) / 0.3)),
        "cauchy": wrap("cauchy", lambda L: 1.0 / (np.pi * 0.1 * (1 + (L / 0.1) ** 2))),
        "softplus": wrap("softplus", lambda L: np.log1p(np.exp(3 * (0.4 - L)))),
        "bessel_like": wrap("bessel_like", lambda L: np.exp(-mu * L) * np.cos(np.sqrt(np.maximum(L, 0)) * 4)),
        "harmonic": wrap("harmonic", lambda L: np.sin(2 * np.pi * L) / (L + 0.05)),
        "unit_box": wrap("unit_box", lambda L: ((L >= 0) & (L <= 0.25)).astype(float)),
    }
    return bank


BCI_KERNELS: Dict[str, KernelFn] = _make_bank()


def list_bci_kernels() -> list:
    return sorted(BCI_KERNELS.keys())


def apply_bci_kernel(name: str, theta: np.ndarray, t: np.ndarray) -> np.ndarray:
    if name not in BCI_KERNELS:
        raise KeyError(f"Unknown BCI kernel: {name}. Available: {list_bci_kernels()}")
    return BCI_KERNELS[name](np.asarray(theta, dtype=float), np.asarray(t, dtype=float))
