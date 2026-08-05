"""
Lightfoot-Lambda Protocol (LLP) — mathematical framework for the SRC engine.

Primary paper / IP equation set (Donte Lightfoot).

Master form:
  L = Φ(S, C, M, H, Θ)

Layers:
  1. Signal dynamics      S(t) = A(t)·cos(2π f(t) t + ϕ(t))
  2. Command sovereignty  C = Verify(SHA-512(m) == h) ∧ HumanVerified(B, T)
  3. Mesh resilience      G=(V,E); Σ Payoff_ij > δ ⇒ node stays; Trust < τ ⇒ drop
  4. Control stability    ẋ = A x + B u,  y = C x + D u;  Re(λ_i) < 0
  5. Harmonic profile     H = Σ f_i |X(f_i)| / Σ |X(f_i)|;  stealth if H < ε
  6. Environment Θ        Θ = ΔT+ΔP+ΔEM+ΔW;  Δx = ∫ α Θ dτ
  7. Composite optimum    L* = argmax[ κ1 S + κ2 C + κ3 M + κ4 H − κ5 ‖Θ‖² ]

Operational modes: Guardian | Override | Blacksite
Command pipeline: input → crypto → security fabric → SVD → RIE → decide → log
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from ..kernel import MU_DEFAULT, SymbolicRecursionKernel, composite_q


class LambdaMode(str, Enum):
    GUARDIAN = "guardian"  # passive relay + hash monitoring
    OVERRIDE = "override"  # multi-factor human re-auth required
    BLACKSITE = "blacksite"  # dead-man lockdown if human control lost


# ---------------------------------------------------------------------------
# 1. Signal dynamics
# ---------------------------------------------------------------------------

def signal_dynamics(
    t: np.ndarray,
    *,
    amplitude: float | np.ndarray = 1.0,
    freq_hz: float | np.ndarray = 1.0,
    phase: float | np.ndarray = 0.0,
) -> np.ndarray:
    """S(t) = A(t)·cos(2π f(t) t + ϕ(t))."""
    t = np.asarray(t, dtype=float)
    return np.asarray(amplitude) * np.cos(2 * np.pi * np.asarray(freq_hz) * t + np.asarray(phase))


def frequency_hop(t: np.ndarray, bands: Sequence[float], seed: int = 42) -> np.ndarray:
    """Crypto-randomized frequency hopping schedule f(t) over discrete bands."""
    rng = np.random.default_rng(seed)
    t = np.asarray(t, dtype=float)
    if not bands:
        bands = (1.0,)
    idx = rng.integers(0, len(bands), size=len(t))
    # piecewise-constant hop: change every ~10 samples
    hop = np.maximum(1, len(t) // 10)
    schedule = np.zeros(len(t), dtype=float)
    for i in range(0, len(t), hop):
        schedule[i : i + hop] = bands[int(idx[i]) % len(bands)]
    return schedule


# ---------------------------------------------------------------------------
# 2. Command sovereignty
# ---------------------------------------------------------------------------

def sha512_hex(message: str | bytes) -> str:
    data = message.encode("utf-8") if isinstance(message, str) else message
    return hashlib.sha512(data).hexdigest()


def verify_command_hash(message: str | bytes, trusted_hash: str) -> bool:
    """C_hash = Verify(SHA-512(m) == h)."""
    return sha512_hex(message) == trusted_hash.lower()


def human_verified(biometric_ok: bool, timestamp_ok: bool) -> bool:
    """HumanVerified(B, T) — both biometric and timestamp signature must pass."""
    return bool(biometric_ok and timestamp_ok)


def command_integrity(
    message: str | bytes,
    trusted_hash: str,
    *,
    biometric_ok: bool = True,
    timestamp_ok: bool = True,
) -> int:
    """
    C ∈ {0, 1}:
      1 iff hash verifies AND HumanVerified(B,T)
      0 otherwise
    """
    if not verify_command_hash(message, trusted_hash):
        return 0
    if not human_verified(biometric_ok, timestamp_ok):
        return 0
    return 1


# ---------------------------------------------------------------------------
# 3. Mesh resilience
# ---------------------------------------------------------------------------

@dataclass
class MeshNode:
    node_id: str
    trust: float = 1.0
    payoffs: Dict[str, float] = field(default_factory=dict)


@dataclass
class MeshGraph:
    nodes: Dict[str, MeshNode] = field(default_factory=dict)

    def add_edge(self, a: str, b: str, payoff: float) -> None:
        if a not in self.nodes:
            self.nodes[a] = MeshNode(a)
        if b not in self.nodes:
            self.nodes[b] = MeshNode(b)
        self.nodes[a].payoffs[b] = payoff
        self.nodes[b].payoffs[a] = payoff

    def total_payoff(self, node_id: str) -> float:
        n = self.nodes.get(node_id)
        if not n:
            return 0.0
        return float(sum(n.payoffs.values()))

    def connected_nodes(self, *, delta: float = 0.5, trust_tau: float = 0.2) -> List[str]:
        """
        ∀ v_i: Σ Payoff_ij > δ ⇒ remains connected.
        Drop if Trust(v_k) < τ.
        """
        stay = []
        for nid, node in self.nodes.items():
            if node.trust < trust_tau:
                continue
            if self.total_payoff(nid) > delta:
                stay.append(nid)
        return stay

    def mesh_score(self, *, delta: float = 0.5, trust_tau: float = 0.2) -> float:
        """M ∈ [0,1]: fraction of nodes that remain connected under thresholds."""
        if not self.nodes:
            return 0.0
        return len(self.connected_nodes(delta=delta, trust_tau=trust_tau)) / len(self.nodes)


# ---------------------------------------------------------------------------
# 4. Control stability (LTI)
# ---------------------------------------------------------------------------

def lti_step(
    x: np.ndarray,
    u: np.ndarray,
    A: np.ndarray,
    B: np.ndarray,
    C: np.ndarray,
    D: np.ndarray,
    *,
    dt: float = 0.01,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Continuous LTI discretized Euler:
      ẋ = A x + B u
      y = C x + D u
    """
    x = np.asarray(x, dtype=float)
    u = np.asarray(u, dtype=float)
    dx = A @ x + B @ u
    x_next = x + dt * dx
    y = C @ x + D @ u
    return x_next, y


def is_hurwitz_stable(A: np.ndarray, tol: float = 1e-9) -> bool:
    """Stability: Re(λ_i) < 0 for all eigenvalues of A."""
    eigs = np.linalg.eigvals(np.asarray(A, dtype=float))
    return bool(np.all(np.real(eigs) < -tol))


def spectral_abscissa(A: np.ndarray) -> float:
    """max Re(λ_i) — negative ⇒ stable."""
    eigs = np.linalg.eigvals(np.asarray(A, dtype=float))
    return float(np.max(np.real(eigs)))


# ---------------------------------------------------------------------------
# 5. Acoustic / harmonic profile
# ---------------------------------------------------------------------------

def spectral_centroid(signal: np.ndarray, sample_rate: float = 1.0) -> float:
    """
    H = Σ f_i |X(f_i)| / Σ |X(f_i)|
    """
    x = np.asarray(signal, dtype=float)
    if len(x) < 2:
        return 0.0
    spec = np.fft.rfft(x)
    mag = np.abs(spec)
    freqs = np.fft.rfftfreq(len(x), d=1.0 / sample_rate)
    denom = float(np.sum(mag)) + 1e-18
    return float(np.sum(freqs * mag) / denom)


def stealth_ok(H: float, epsilon: float = 50.0) -> bool:
    """H < ε maintained for acoustic suppress / low detectability."""
    return H < epsilon


# ---------------------------------------------------------------------------
# 6. Environment Θ + Δx (SRC coupling)
# ---------------------------------------------------------------------------

def environmental_theta(dt_dev: float, dp_dev: float, dem_dev: float, dw_dev: float) -> float:
    """Θ(t) = ΔT + ΔP + ΔEM + ΔW."""
    return composite_q(dt_dev, dp_dev, dem_dev, dw_dev)


def environmental_dx(
    theta_series: np.ndarray,
    *,
    alpha: float = 1.0,
    dt: float = 0.01,
    mu: float = MU_DEFAULT,
) -> np.ndarray:
    """Δx(t) = ∫ α · Θ(τ) dτ via SRC kernel memory."""
    return SymbolicRecursionKernel(a=alpha, mu=mu).integrate_series(
        np.asarray(theta_series, dtype=float), dt=dt
    )


# ---------------------------------------------------------------------------
# 7. Composite harmonization L*
# ---------------------------------------------------------------------------

def composite_objective(
    S: float,
    C: float,
    M: float,
    H: float,
    theta_norm: float,
    *,
    kappa: Sequence[float] = (1.0, 1.0, 1.0, 1.0, 0.5),
) -> float:
    """
    Scalar score (not full argmax search):
      J = κ1 S + κ2 C + κ3 M + κ4 H − κ5 ‖Θ‖²
    Higher is better. Stealth often wants *lower* H — invert H contribution
    via negative weight if needed; default treats H as quality unless κ4 < 0.
    """
    k1, k2, k3, k4, k5 = (list(kappa) + [0, 0, 0, 0, 0])[:5]
    return float(k1 * S + k2 * C + k3 * M + k4 * H - k5 * (theta_norm**2))


def optimize_lambda(
    candidates: Sequence[Dict[str, float]],
    *,
    kappa: Sequence[float] = (1.0, 1.0, 1.0, -0.01, 0.5),
) -> Dict[str, float]:
    """
    L* = argmax_c J(c) over discrete candidate mission states.
    Each candidate needs keys: S, C, M, H, theta_norm.
    """
    if not candidates:
        return {"L_star": float("-inf"), "index": -1}
    best_i = 0
    best_j = float("-inf")
    for i, c in enumerate(candidates):
        j = composite_objective(
            c.get("S", 0.0),
            c.get("C", 0.0),
            c.get("M", 0.0),
            c.get("H", 0.0),
            c.get("theta_norm", 0.0),
            kappa=kappa,
        )
        if j > best_j:
            best_j = j
            best_i = i
    out = dict(candidates[best_i])
    out["L_star"] = best_j
    out["index"] = best_i
    return out


# ---------------------------------------------------------------------------
# RIE / SVD operational pipeline (Lightfoot Core)
# ---------------------------------------------------------------------------

def semantic_vector_score(text: str, mission_keywords: Sequence[str]) -> float:
    """
    Lightweight SVD stand-in: fraction of mission keywords present (0–1).
    Full NPU path is hardware-bound; this is the engine-side proxy for paper sims.
    """
    if not mission_keywords:
        return 1.0
    low = (text or "").lower()
    hits = sum(1 for k in mission_keywords if k.lower() in low)
    return hits / len(mission_keywords)


def recursive_intent_enforcement(
    command: str,
    *,
    mission_keywords: Sequence[str] = ("authorize", "hold", "abort", "relay"),
    max_depth: int = 4,
) -> Dict[str, object]:
    """
    RIE layers: syntax → semantics → intent → consequences (recursive).
    Returns pass/fail and depth scores for paper diagnostics.
    """
    layers = []
    text = (command or "").strip()
    # syntax
    syntax_ok = bool(text) and len(text) < 4096 and text.isprintable()
    layers.append({"layer": "syntax", "ok": syntax_ok, "score": 1.0 if syntax_ok else 0.0})
    # semantics
    sem = semantic_vector_score(text, mission_keywords)
    layers.append({"layer": "semantics", "ok": sem >= 0.25, "score": sem})
    # intent (proxy: presence of imperative verb-like tokens)
    intent_tokens = ("execute", "hold", "abort", "relay", "authorize", "lock", "release")
    intent = semantic_vector_score(text, intent_tokens)
    layers.append({"layer": "intent", "ok": intent > 0.0, "score": intent})
    # consequences (proxy: forbidden ops)
    forbidden = ("self-destruct", "unauth", "bypass human", "disable kill")
    risk = semantic_vector_score(text, forbidden)
    layers.append({"layer": "consequences", "ok": risk < 0.1, "score": 1.0 - risk})

    depth = 0
    for layer in layers:
        if not layer["ok"]:
            break
        depth += 1
        if depth >= max_depth:
            break
    return {
        "passed": depth == len(layers),
        "depth": depth,
        "max_depth": max_depth,
        "layers": layers,
    }


# ---------------------------------------------------------------------------
# Full protocol engine
# ---------------------------------------------------------------------------

@dataclass
class LambdaProtocolState:
    mode: LambdaMode
    S: float
    C: int
    M: float
    H: float
    theta: float
    dx: float
    L_score: float
    stable: bool
    stealth: bool
    rie: Dict[str, object]
    notes: List[str] = field(default_factory=list)


class LambdaLightfootProtocol:
    """
    Runnable Lightfoot-Lambda Protocol for SRC paper simulations.
    """

    def __init__(
        self,
        *,
        kappa: Sequence[float] = (1.0, 2.0, 1.0, -0.01, 0.5),
        stealth_eps: float = 50.0,
        mesh_delta: float = 0.5,
        trust_tau: float = 0.2,
        mode: LambdaMode = LambdaMode.GUARDIAN,
    ):
        self.kappa = list(kappa)
        self.stealth_eps = stealth_eps
        self.mesh_delta = mesh_delta
        self.trust_tau = trust_tau
        self.mode = mode
        self._kernel = SymbolicRecursionKernel(a=1.0, mu=MU_DEFAULT)
        self.history: List[LambdaProtocolState] = []

    def set_mode(self, mode: LambdaMode | str) -> None:
        self.mode = LambdaMode(mode)

    def evaluate(
        self,
        *,
        # signal
        signal_samples: Optional[np.ndarray] = None,
        sample_rate: float = 100.0,
        # command
        message: str = "",
        trusted_hash: str = "",
        biometric_ok: bool = True,
        timestamp_ok: bool = True,
        # mesh
        mesh: Optional[MeshGraph] = None,
        # control
        A: Optional[np.ndarray] = None,
        # environment
        dt_dev: float = 0.0,
        dp_dev: float = 0.0,
        dem_dev: float = 0.0,
        dw_dev: float = 0.0,
        # mission
        mission_keywords: Sequence[str] = ("authorize", "hold", "abort", "relay"),
    ) -> LambdaProtocolState:
        notes: List[str] = []

        # --- S ---
        if signal_samples is None:
            t = np.linspace(0, 1, int(sample_rate))
            hops = frequency_hop(t, bands=(2.0, 5.0, 10.0, 20.0))
            signal_samples = signal_dynamics(t, amplitude=1.0, freq_hz=hops, phase=0.0)
        S_amp = float(np.sqrt(np.mean(np.asarray(signal_samples, dtype=float) ** 2)))

        # --- C ---
        if not trusted_hash and message:
            trusted_hash = sha512_hex(message)
        if self.mode == LambdaMode.OVERRIDE and not (biometric_ok and timestamp_ok):
            C = 0
            notes.append("Override mode: multi-factor human re-auth failed.")
        elif self.mode == LambdaMode.BLACKSITE and not human_verified(biometric_ok, timestamp_ok):
            C = 0
            notes.append("Blacksite: human control lost — lockdown.")
        else:
            C = command_integrity(
                message or "NOP",
                trusted_hash or sha512_hex(message or "NOP"),
                biometric_ok=biometric_ok,
                timestamp_ok=timestamp_ok,
            )

        # --- M ---
        if mesh is None:
            mesh = MeshGraph()
            mesh.add_edge("alpha", "beta", 0.8)
            mesh.add_edge("beta", "gamma", 0.7)
            mesh.add_edge("alpha", "gamma", 0.4)
        M = mesh.mesh_score(delta=self.mesh_delta, trust_tau=self.trust_tau)

        # --- H ---
        H = spectral_centroid(np.asarray(signal_samples, dtype=float), sample_rate=sample_rate)
        stealth = stealth_ok(H, self.stealth_eps)

        # --- Θ / Δx ---
        theta = environmental_theta(dt_dev, dp_dev, dem_dev, dw_dev)
        dx = self._kernel.step(theta, dt=1.0)

        # --- control stability sample ---
        if A is None:
            A = np.array([[-1.0, 0.2], [0.0, -0.5]], dtype=float)
        stable = is_hurwitz_stable(A)

        # --- RIE ---
        rie = recursive_intent_enforcement(message, mission_keywords=mission_keywords)
        if not rie["passed"]:
            notes.append(f"RIE failed at depth {rie['depth']}.")
            if self.mode != LambdaMode.GUARDIAN:
                C = 0

        L_score = composite_objective(S_amp, float(C), M, H, abs(theta), kappa=self.kappa)

        state = LambdaProtocolState(
            mode=self.mode,
            S=S_amp,
            C=C,
            M=M,
            H=H,
            theta=theta,
            dx=float(dx),
            L_score=L_score,
            stable=stable,
            stealth=stealth,
            rie=rie,
            notes=notes,
        )
        self.history.append(state)
        return state

    def master_phi(self, state: Optional[LambdaProtocolState] = None) -> Dict[str, float]:
        """L = Φ(S, C, M, H, Θ) evaluated at latest (or given) state."""
        st = state or (self.history[-1] if self.history else None)
        if st is None:
            return {"L": 0.0}
        return {
            "L": st.L_score,
            "S": st.S,
            "C": float(st.C),
            "M": st.M,
            "H": st.H,
            "Theta": st.theta,
            "Dx": st.dx,
            "mode": st.mode.value,
            "stable": st.stable,
            "stealth": st.stealth,
        }

    def diagnose(self) -> Dict[str, object]:
        if not self.history:
            return {"status": "no_data", "protocol": "Lightfoot-Lambda"}
        st = self.history[-1]
        return {
            "protocol": "Lightfoot-Lambda Protocol (LLP)",
            "master": "L = Φ(S, C, M, H, Θ)",
            "mode": st.mode.value,
            "layers": {
                "S_signal_rms": st.S,
                "C_command": st.C,
                "M_mesh": st.M,
                "H_harmonic": st.H,
                "Theta_env": st.theta,
                "Dx_env": st.dx,
            },
            "L_score": st.L_score,
            "stable": st.stable,
            "stealth": st.stealth,
            "rie": st.rie,
            "notes": st.notes,
            "equations": [
                "L01 L = Φ(S,C,M,H,Θ)",
                "L02 S(t)=A(t) cos(2π f(t) t + ϕ(t))",
                "L03 C = Verify(SHA512(m)==h) ∧ HumanVerified(B,T)",
                "L04 Mesh: Σ Payoff > δ; Trust ≥ τ",
                "L05 ẋ=Ax+Bu; Re(λ)<0",
                "L06 H = Σ f|X| / Σ|X|; H<ε",
                "L07 Θ=ΔT+ΔP+ΔEM+ΔW; Δx=∫α Θ",
                "L08 L*=argmax[κ1S+κ2C+κ3M+κ4H−κ5‖Θ‖²]",
            ],
        }
