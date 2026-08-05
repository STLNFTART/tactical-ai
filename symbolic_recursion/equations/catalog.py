"""
Equation catalog — Lightfoot-Lambda Protocol primary set.

Source: *Compiled Mathematical Framework: Lambda-Lightfoot Protocol*
        Lambda-Lightfoot Protocol Overview (Donte Lightfoot)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence

import numpy as np

from ..kernel import D_ATTRACTOR, MU_DEFAULT, MetaOperator, SymbolicRecursionKernel, composite_q
from .lambda_protocol import (
    LambdaLightfootProtocol,
    MeshGraph,
    command_integrity,
    composite_objective,
    environmental_dx,
    environmental_theta,
    frequency_hop,
    human_verified,
    is_hurwitz_stable,
    lti_step,
    optimize_lambda,
    recursive_intent_enforcement,
    semantic_vector_score,
    sha512_hex,
    signal_dynamics,
    spectral_abscissa,
    spectral_centroid,
    stealth_ok,
    verify_command_hash,
)


@dataclass
class EquationSpec:
    id: str
    name: str
    latex: str
    family: str  # lambda | core | operational
    description: str
    source: str = "Lightfoot-Lambda Protocol"
    eval: Optional[Callable[..., Any]] = field(default=None, repr=False)


def _lambda_equations() -> List[EquationSpec]:
    return [
        EquationSpec(
            "L01",
            "Master protocol map",
            r"L=\Phi(S,C,M,H,\Theta)",
            "lambda",
            "Composite Lightfoot-Lambda system over signal, command, mesh, harmonic, environment.",
        ),
        EquationSpec(
            "L02",
            "Signal dynamics",
            r"S(t)=A(t)\cdot\cos(2\pi f(t)\,t+\phi(t))",
            "lambda",
            "Fourier-driven time-domain signal with amplitude, hop frequency, phase.",
            eval=lambda t, A=1.0, f=1.0, phi=0.0: signal_dynamics(
                np.asarray(t, dtype=float), amplitude=A, freq_hz=f, phase=phi
            ),
        ),
        EquationSpec(
            "L03",
            "Amplitude modulation",
            r"A(t)\ \text{Fourier-controlled amplitude}",
            "lambda",
            "Amplitude schedule for S(t).",
            eval=lambda t, a0=1.0, depth=0.2, fm=0.1: a0
            * (1 + depth * np.sin(2 * np.pi * fm * np.asarray(t, dtype=float))),
        ),
        EquationSpec(
            "L04",
            "Frequency hopping",
            r"f(t)\in\{f_1,\ldots,f_K\}\ \text{crypto-randomized}",
            "lambda",
            "Hop schedule over multi-band HF/UHF/VHF/SATCOM-class bands.",
            eval=lambda t, bands=(2.0, 5.0, 10.0), seed=42: frequency_hop(
                np.asarray(t, dtype=float), bands, seed=seed
            ),
        ),
        EquationSpec(
            "L05",
            "Phase synchronization",
            r"\phi(t)\ \text{from synchronization matrix}",
            "lambda",
            "Phase controlled by mesh sync / PLL-like coupling.",
            eval=lambda t, omega=0.0: omega * np.asarray(t, dtype=float),
        ),
        EquationSpec(
            "L06",
            "SHA-512 command verify",
            r"C_{\mathrm{hash}}=\mathrm{Verify}(\mathrm{SHA}_{512}(m)=h)",
            "lambda",
            "Command integrity hash gate.",
            eval=lambda m, h: verify_command_hash(m, h),
        ),
        EquationSpec(
            "L07",
            "Human verification gate",
            r"\mathrm{HumanVerified}(B,T)\in\{0,1\}",
            "lambda",
            "Biometric B and timestamp signature T both required.",
            eval=lambda b=True, t=True: human_verified(b, t),
        ),
        EquationSpec(
            "L08",
            "Command sovereignty C",
            r"C=\begin{cases}1 & \mathrm{hash}\land\mathrm{HumanVerified}\\0 & \mathrm{else}\end{cases}",
            "lambda",
            "Binary command pass: cryptographic + human sovereignty.",
            eval=lambda m, h, b=True, t=True: command_integrity(m, h, biometric_ok=b, timestamp_ok=t),
        ),
        EquationSpec(
            "L09",
            "Mesh graph",
            r"G=(V,E)",
            "lambda",
            "Lambda node mesh topology.",
        ),
        EquationSpec(
            "L10",
            "Mesh payoff retention",
            r"\forall v_i\in V:\ \sum_j \mathrm{Payoff}_{ij}>\delta \Rightarrow v_i\ \mathrm{connected}",
            "lambda",
            "Game-theoretic mesh resilience threshold.",
        ),
        EquationSpec(
            "L11",
            "Trust drop condition",
            r"\exists v_k:\ \mathrm{Trust}(v_k)<\tau \Rightarrow \mathrm{drop}",
            "lambda",
            "Nodes fall offline under trust failure.",
        ),
        EquationSpec(
            "L12",
            "Mesh score M",
            r"M=|V_{\mathrm{stay}}|/|V|",
            "lambda",
            "Fraction of nodes remaining under δ, τ.",
            eval=lambda: MeshGraph(),
        ),
        EquationSpec(
            "L13",
            "LTI plant dynamics",
            r"\dot{x}(t)=Ax(t)+Bu(t)",
            "lambda",
            "Drone / platform continuous-time linear dynamics.",
            eval=lambda x, u, A, B, C, D, dt=0.01: lti_step(
                np.asarray(x), np.asarray(u), np.asarray(A), np.asarray(B), np.asarray(C), np.asarray(D), dt=dt
            ),
        ),
        EquationSpec(
            "L14",
            "LTI output map",
            r"y(t)=Cx(t)+Du(t)",
            "lambda",
            "Observation equation for platform state.",
        ),
        EquationSpec(
            "L15",
            "Hurwitz stability",
            r"\mathrm{Re}(\lambda_i)<0\ \forall\lambda_i\in\mathrm{eig}(A)",
            "lambda",
            "Control stability certificate.",
            eval=lambda A: is_hurwitz_stable(np.asarray(A, dtype=float)),
        ),
        EquationSpec(
            "L16",
            "Spectral abscissa",
            r"\alpha(A)=\max_i \mathrm{Re}(\lambda_i)",
            "lambda",
            "Continuous-time stability margin indicator.",
            eval=lambda A: spectral_abscissa(np.asarray(A, dtype=float)),
        ),
        EquationSpec(
            "L17",
            "Spectral centroid H",
            r"H=\frac{\sum_i f_i\,|X(f_i)|}{\sum_i |X(f_i)|}",
            "lambda",
            "Acoustic / harmonic profile for detectability control.",
            eval=lambda sig, sr=1.0: spectral_centroid(np.asarray(sig, dtype=float), sample_rate=sr),
        ),
        EquationSpec(
            "L18",
            "Stealth condition",
            r"H<\varepsilon",
            "lambda",
            "Harmonic suppression threshold (RPM / emission feedback).",
            eval=lambda H, eps=50.0: stealth_ok(H, eps),
        ),
        EquationSpec(
            "L19",
            "Environmental composite Θ",
            r"\Theta(t)=\Delta T+\Delta P+\Delta EM+\Delta W",
            "lambda",
            "Thermodynamic, pressure, EM, wind deviations.",
            eval=lambda dt=0.0, dp=0.0, dem=0.0, dw=0.0: environmental_theta(dt, dp, dem, dw),
        ),
        EquationSpec(
            "L20",
            "Environmental response Δx",
            r"\Delta x(t)=\int_0^t \alpha\cdot\Theta(\tau)\,d\tau",
            "lambda",
            "Platform adaptation integral under environmental load (SRC-coupled).",
            eval=lambda theta_series, alpha=1.0, dt=0.01: environmental_dx(
                np.asarray(theta_series, dtype=float), alpha=alpha, dt=dt
            ),
        ),
        EquationSpec(
            "L21",
            "Composite objective J",
            r"J=\kappa_1 S+\kappa_2 C+\kappa_3 M+\kappa_4 H-\kappa_5\|\Theta\|^2",
            "lambda",
            "Weighted mission score under adversarial perturbation.",
            eval=lambda S, C, M, H, th, kappa=(1, 1, 1, -0.01, 0.5): composite_objective(
                S, C, M, H, th, kappa=kappa
            ),
        ),
        EquationSpec(
            "L22",
            "Optimal protocol state L*",
            r"L^*=\arg\max[J]",
            "lambda",
            "Discrete argmax over candidate mission states.",
            eval=lambda cands, kappa=(1, 2, 1, -0.01, 0.5): optimize_lambda(cands, kappa=kappa),
        ),
        EquationSpec(
            "L23",
            "SHA-512 digest",
            r"h=\mathrm{SHA}_{512}(m)",
            "lambda",
            "Trusted hash construction for command channel.",
            eval=lambda m: sha512_hex(m),
        ),
        EquationSpec(
            "L24",
            "Semantic vector decision (SVD proxy)",
            r"\sigma_{\mathrm{SVD}}=\#\{\mathrm{kw}\cap\mathrm{cmd}\}/\#\mathrm{kw}",
            "lambda",
            "Mission-context semantic score (engine-side proxy for NPU SVD).",
            eval=lambda text, kws: semantic_vector_score(text, kws),
        ),
        EquationSpec(
            "L25",
            "Recursive Intent Enforcement",
            r"\mathrm{RIE}:\ \mathrm{syntax}\to\mathrm{semantics}\to\mathrm{intent}\to\mathrm{consequences}",
            "lambda",
            "Multi-layer recursive command validation (Lightfoot Core).",
            eval=lambda cmd, kws=("authorize", "hold", "abort"): recursive_intent_enforcement(
                cmd, mission_keywords=kws
            ),
        ),
        EquationSpec(
            "L26",
            "Guardian mode predicate",
            r"\mathrm{mode}=\mathrm{Guardian}\Rightarrow \mathrm{relay}+\mathrm{hash\ monitor}",
            "lambda",
            "Passive relay with continuous hash monitoring.",
        ),
        EquationSpec(
            "L27",
            "Override mode predicate",
            r"\mathrm{Override}\Rightarrow \mathrm{MFA\ HumanVerified}",
            "lambda",
            "Requires multi-factor human re-authentication.",
        ),
        EquationSpec(
            "L28",
            "Blacksite mode predicate",
            r"\neg\mathrm{HumanControl}\Rightarrow \mathrm{lockdown}",
            "lambda",
            "Dead-man switch signal lockdown.",
        ),
        EquationSpec(
            "L29",
            "Command latency budget",
            r"t_{\mathrm{validate}}<50\,\mathrm{ms}",
            "lambda",
            "Hardware target for Lightfoot Core validation path.",
        ),
        EquationSpec(
            "L30",
            "Crypto channel AES-256",
            r"\mathrm{AES}_{256}(\mathrm{payload})",
            "lambda",
            "Mesh / uplink encryption standard for Lambda nodes.",
        ),
        # Core SRC duals used inside LLP layer 6
        EquationSpec(
            "L31",
            "SRC kernel discrete step",
            r"x_{n+1}=e^{-\mu\Delta t}x_n+\alpha Q_n\Delta t",
            "core",
            "SRC memory recursion implementing Δx under Θ.",
            source="SRC + LLP coupling",
            eval=lambda q, state=0.0, a=1.0, mu=MU_DEFAULT, dt=0.01: float(
                np.exp(-mu * dt) * state + a * q * dt
            ),
        ),
        EquationSpec(
            "L32",
            "Lightfoot constant μ",
            r"\mu\approx 0.16905",
            "core",
            "Memory decay shared across LLP and SRC.",
            eval=lambda: MU_DEFAULT,
        ),
        EquationSpec(
            "L33",
            "D attractor",
            r"D_{\mathrm{attr}}\approx 149.999",
            "core",
            "Bound / collapse threshold for recursive integrals.",
            eval=lambda: D_ATTRACTOR,
        ),
        EquationSpec(
            "L34",
            "Meta-operator O(f)",
            r"O(f)(t)=\int_0^t b\,f(\tau)\,d\tau",
            "core",
            "Intent modulation channel (b≈0.091) usable inside RIE scoring.",
            eval=lambda f_series, dt=0.01, b=0.091: MetaOperator(b=b).apply_series(
                np.asarray(f_series, dtype=float), dt=dt
            ),
        ),
        EquationSpec(
            "L35",
            "Composite Q alias",
            r"Q(t)\equiv\Theta(t)=\Delta T+\Delta P+\Delta EM+\Delta W",
            "core",
            "SRC notation for LLP environmental layer.",
            eval=lambda dt=0.0, dp=0.0, dem=0.0, dw=0.0: composite_q(dt, dp, dem, dw),
        ),
    ]


def _operational_equations() -> List[EquationSpec]:
    """Expanded operational identities for paper tables (pipeline + node)."""
    specs = []
    pipeline = [
        ("O01", "Command input reception", r"m\leftarrow\mathrm{LoRa|SDR|ATAK|GPIO}"),
        ("O02", "Cryptographic validation", r"\mathrm{Decrypt}+\mathrm{CertChain}(m)"),
        ("O03", "Security fabric check", r"\mathrm{TPM}\land\mathrm{Bio}\land\mathrm{Deadman}\land\mathrm{Geo}"),
        ("O04", "Semantic analysis SVD", r"v=\mathrm{SVD}(m;\mathrm{mission})"),
        ("O05", "RIE recursive loop", r"\mathrm{RIE}^{(k+1)}=\mathrm{RIE}^{(k)}(\mathrm{context})"),
        ("O06", "Autonomous decision", r"u=\mathrm{Execute}(m)\ \mathrm{if}\ C\cdot\mathrm{RIE}=1"),
        ("O07", "Audit log", r"\mathrm{Log}=\mathrm{AES}(\mathrm{trail})"),
        ("O08", "Kill-switch authority", r"u=0\ \mathrm{if}\ \mathrm{KillSwitch}"),
        ("O09", "FHE optional uplink", r"\mathrm{Eval}_f(\mathrm{Enc}(m))"),
        ("O10", "EMP shell integrity", r"\mathrm{Faraday}(\mathrm{node})=\mathrm{true}"),
        ("O11", "Power hybrid constraint", r"P_{\mathrm{solar}}+P_{\mathrm{cap}}\ge P_{\mathrm{min}}"),
        ("O12", "Mesh multi-hop routing", r"\mathrm{path}(s,t)=\arg\min \mathrm{cost}"),
        ("O13", "DDIL operation", r"\mathrm{store{-}forward}\ \mathrm{if}\ \mathrm{link}<\ell_{\min}"),
        ("O14", "Human command station", r"u_{\mathrm{human}}\to\mathrm{Encrypt}\to\mathrm{uplink}"),
        ("O15", "Execution platform", r"\mathrm{drone|server}\leftarrow u\ \mathrm{iff}\ C=1"),
        ("O16", "Payoff edge weight", r"\mathrm{Payoff}_{ij}=w_t T_{ij}+w_b B_{ij}"),
        ("O17", "Trust update", r"T_i\leftarrow \gamma T_i+(1-\gamma)\mathrm{obs}"),
        ("O18", "Geo-fence predicate", r"(x,y)\in\mathcal{G}"),
        ("O19", "Temporal auth window", r"t\in[t_0,t_0+\Delta_{\mathrm{auth}}]"),
        ("O20", "Mission context matrix", r"\mathrm{Auth}=A_{\mathrm{role}}\times A_{\mathrm{region}}"),
        ("O21", "Signal RMS energy", r"S_{\mathrm{rms}}=\sqrt{\langle S^2\rangle}"),
        ("O22", "Theta norm", r"\|\Theta\|=\sqrt{\Delta T^2+\Delta P^2+\Delta EM^2+\Delta W^2}"),
        ("O23", "Priority weights simplex", r"\sum_{i=1}^{5}\kappa_i=1,\ \kappa_i\ge 0\ \mathrm{(optional)}"),
        ("O24", "Adversarial jamming term", r"S\leftarrow S\cdot(1-j),\ j\in[0,1]"),
        ("O25", "Spoof residual", r"r_{\mathrm{spoof}}=\|h-\mathrm{SHA}(m')\|"),
    ]
    for eid, name, latex in pipeline:
        specs.append(
            EquationSpec(
                eid,
                name,
                latex,
                "operational",
                f"LLP operational identity: {name}.",
                source="Lightfoot-Lambda Protocol / Lightfoot Core pipeline",
            )
        )
    return specs


def _dbits_equations() -> List[EquationSpec]:
    """Full DBITS paper equation set (Dynamic Quantum Bits — Donte Lightfoot 2025)."""
    return [
        EquationSpec(
            "D01",
            "Canonical dbit state",
            r"(x,m)\in\mathbb{R}^2,\quad H_Q\times M(t)",
            "dbits",
            "Primary quantum mode x + coupled memory m (Vol I).",
            source="DBITS paper / PIQB spine",
        ),
        EquationSpec(
            "D02",
            "Discrete PL map",
            r"x'=(1-\delta)x+\kappa m,\quad m'=(1-\lambda)m+\lambda a_c x",
            "dbits",
            "Paper discrete Primal-Logic kernel step (Eq.86–100).",
            source="DBITS Eq.86–100",
        ),
        EquationSpec(
            "D03",
            "Jacobian J",
            r"J=\begin{pmatrix}1-\delta&\kappa\\\lambda a_c&1-\lambda\end{pmatrix}",
            "dbits",
            "Linearization Jacobian (Eq.101–104).",
            source="DBITS Eq.101–104",
        ),
        EquationSpec(
            "D04",
            "Spectral radius stability",
            r"\rho(J)<1",
            "dbits",
            "Asymptotic stability certificate.",
            source="DBITS Eq.105–106",
        ),
        EquationSpec(
            "D05",
            "Stability box Eq.107",
            r"\delta,\lambda\in[0.2,0.4],\ |a_c\kappa|\le 0.1",
            "dbits",
            "Engineered parameter box guaranteeing ρ(J)<1.",
            source="DBITS Eq.107",
        ),
        EquationSpec(
            "D06",
            "Lyapunov V",
            r"V=a x^2+b m^2",
            "dbits",
            "Quadratic Lyapunov function (Eq.34–48).",
            source="DBITS Eq.34,41,42,48",
        ),
        EquationSpec(
            "D07",
            "ΔV contraction",
            r"\Delta V\le 0\ \text{along trajectories}",
            "dbits",
            "Monotone energy decay near origin for stable params.",
            source="DBITS Eq.34–48",
        ),
        EquationSpec(
            "D08",
            "Gate F1 Identity-Memory",
            r"(x,m)\mapsto(x,m),\ \Delta V=0",
            "dbits",
            "§6.5 Family 1 Lyapunov-neutral.",
            source="DBITS §6.5 F1",
        ),
        EquationSpec(
            "D09",
            "Gate F2 Write",
            r"m'=(1-\lambda)m+\lambda y,\ \eta_M=1-\lambda",
            "dbits",
            "§6.5 Family 2 memory write contraction.",
            source="DBITS §6.5 F2",
        ),
        EquationSpec(
            "D10",
            "Gate F3 Feedback",
            r"x'=(1-\delta)x+\kappa m",
            "dbits",
            "§6.5 Family 3 bounded feedback gain.",
            source="DBITS §6.5 F3",
        ),
        EquationSpec(
            "D11",
            "Gate F4 Forget",
            r"m'=(1-\gamma)m",
            "dbits",
            "§6.5 Family 4 pure memory forget.",
            source="DBITS §6.5 F4",
        ),
        EquationSpec(
            "D12",
            "Gate F5 Cross-Memory",
            r"\|A\|_2<1",
            "dbits",
            "§6.5 Family 5 multi-dbit contractive memory.",
            source="DBITS §6.5 F5",
        ),
        EquationSpec(
            "D13",
            "Gate F6 Entangle",
            r"R_\theta\in SO(2)\ \text{on }(x,m)",
            "dbits",
            "§6.5 Family 6 entangling / rotation-neutral.",
            source="DBITS §6.5 F6",
        ),
        EquationSpec(
            "D14",
            "Gate F7 Reservoir",
            r"m'=W_m m+W_y y,\ |W_m|<1",
            "dbits",
            "§6.5 Family 7 reservoir / memory-read.",
            source="DBITS §6.5 F7",
        ),
        EquationSpec(
            "D15",
            "Gate F8 Dissipative",
            r"x'=\eta_Q x,\ \eta_Q<1",
            "dbits",
            "§6.5 Family 8 quantum-mode decay bound.",
            source="DBITS §6.5 F8",
        ),
        EquationSpec(
            "D16",
            "Gate F9 PL Kernel",
            r"(x,m)\mapsto J\begin{pmatrix}x\\m\end{pmatrix}",
            "dbits",
            "§6.5 Family 9 full PL kernel gate.",
            source="DBITS §6.5 F9",
        ),
        EquationSpec(
            "D17",
            "Gate F10 Measurement reset",
            r"m''=(1-\gamma)((1-\lambda)m+\lambda y)",
            "dbits",
            "§6.5 Family 10 write∘forget Lyapunov reset.",
            source="DBITS §6.5 F10",
        ),
        EquationSpec(
            "D18",
            "Continuous E_PL",
            r"\dot E_{PL}=-\lambda E_{PL}+\Theta_{\max} E",
            "dbits",
            "Continuous PL energy filter (Eq.134–136).",
            source="DBITS Eq.134–136",
        ),
        EquationSpec(
            "D19",
            "Composite continuous Lyapunov",
            r"V=V_0+\gamma E_{PL},\ \mu=\alpha-k(\beta+\gamma\Theta_{\max})>0",
            "dbits",
            "Design constraint Eq.139–143.",
            source="DBITS Eq.139–143",
        ),
        EquationSpec(
            "D20",
            "Primal-Heisenberg C_PL",
            r"C_{PL}(t)=a_X a_P\frac{1-e^{-(\lambda_X+\lambda_P)t}}{\lambda_X+\lambda_P}",
            "dbits",
            "Positivity & bounds Thm 9.3 / Eq.150–161.",
            source="DBITS Eq.150–161, Thm.9.3",
        ),
        EquationSpec(
            "D21",
            "Multi-dbit scale",
            r"N\text{ agents + mean-field coup; }E\to 0",
            "dbits",
            "Scale certificate Eq.65 / Thm 6.7.",
            source="DBITS Eq.65, Thm.6.7",
        ),
        EquationSpec(
            "D22",
            "D₀ attractor continuous offset",
            r"s(t)=D_0-(x_0-D_0)e^{-0.82t}-5\sin(1.8t)e^{-0.55t}",
            "dbits",
            "Gateway continuous dbit offset → D₀≈149.999.",
            source="Physics gateway / dbit simulator",
        ),
        EquationSpec(
            "D23",
            "Lightfoot μ on memory kernel",
            r"\mu=0.16905",
            "dbits",
            "Physical memory decay maps to design λ≈μ.",
            source="PIQB / DBITS spine",
        ),
        EquationSpec(
            "D24",
            "D₀ constant",
            r"D_0=149.9992314",
            "dbits",
            "Attractor / boson-normalized design constant.",
            source="PIQB / DBITS spine",
        ),
    ]


def _build_catalog() -> Dict[str, EquationSpec]:
    all_specs = _lambda_equations() + _operational_equations() + _dbits_equations()
    return {s.id: s for s in all_specs}


EQUATION_CATALOG: Dict[str, EquationSpec] = _build_catalog()


def list_equations(family: Optional[str] = None) -> List[Dict[str, str]]:
    rows = []
    for s in EQUATION_CATALOG.values():
        if family and s.family != family:
            continue
        rows.append(
            {
                "id": s.id,
                "name": s.name,
                "family": s.family,
                "latex": s.latex,
                "description": s.description,
                "source": s.source,
                "callable": s.eval is not None,
            }
        )
    return rows


def get_equation(eq_id: str) -> EquationSpec:
    if eq_id not in EQUATION_CATALOG:
        raise KeyError(
            f"Unknown equation id: {eq_id}. "
            "Sets: Lightfoot-Lambda L*, operational O*, DBITS D01–D24."
        )
    return EQUATION_CATALOG[eq_id]


def catalog_stats() -> Dict[str, Any]:
    by_family: Dict[str, int] = {}
    for s in EQUATION_CATALOG.values():
        by_family[s.family] = by_family.get(s.family, 0) + 1
    return {
        "total": len(EQUATION_CATALOG),
        "by_family": by_family,
        "protocols": [
            "Lightfoot-Lambda Protocol (LLP)",
            "Dynamic Quantum Bits (DBITS)",
        ],
        "entry_point": "DBITS D01–D24 + proofs; LLP L=Φ(S,C,M,H,Θ)",
        "master_llp": "L = Φ(S, C, M, H, Θ)",
        "master_dbits": "dbit (x,m) + ρ(J)<1 + 10 gates + C_PL + multi-dbit scale",
        "paper": "Dynamic Quantum Bits (dbits) — Donte Lightfoot 2025",
        "constants": {"mu": 0.16905, "D0": 149.9992314},
    }
