"""Tests for Lightfoot-Lambda Protocol equation catalog."""

from __future__ import annotations

import asyncio

import numpy as np

from symbolic_recursion.equations import (
    LambdaLightfootProtocol,
    LambdaMode,
    get_equation,
    list_equations,
    signal_dynamics,
)
from symbolic_recursion.equations.catalog import catalog_stats
from symbolic_recursion.equations.lambda_protocol import (
    MeshGraph,
    command_integrity,
    composite_objective,
    is_hurwitz_stable,
    optimize_lambda,
    sha512_hex,
    spectral_centroid,
    verify_command_hash,
)
from symbolic_recursion.tools.kernel_tools import KernelToolRunner


def test_catalog_is_lambda_protocol() -> None:
    stats = catalog_stats()
    assert any("Lightfoot-Lambda" in p for p in stats["protocols"])
    assert any("DBITS" in p for p in stats["protocols"])
    assert stats["total"] >= 80
    assert "lambda" in stats["by_family"]
    assert "dbits" in stats["by_family"]
    assert stats["master_llp"] == "L = Φ(S, C, M, H, Θ)"
    rows = list_equations(family="lambda")
    assert any(r["id"] == "L01" for r in rows)
    assert any(r["id"] == "L02" for r in rows)


def test_signal_dynamics() -> None:
    t = np.linspace(0, 1, 100)
    s = signal_dynamics(t, amplitude=1.0, freq_hz=5.0, phase=0.0)
    assert len(s) == 100
    assert np.isfinite(s).all()


def test_command_integrity_sha512() -> None:
    msg = "authorize hold"
    h = sha512_hex(msg)
    assert verify_command_hash(msg, h)
    assert command_integrity(msg, h, biometric_ok=True, timestamp_ok=True) == 1
    assert command_integrity(msg, h, biometric_ok=False, timestamp_ok=True) == 0
    assert command_integrity("tampered", h, biometric_ok=True, timestamp_ok=True) == 0


def test_mesh_resilience() -> None:
    g = MeshGraph()
    g.add_edge("a", "b", 0.8)
    g.add_edge("b", "c", 0.7)
    g.nodes["c"].trust = 0.05  # below tau
    stay = g.connected_nodes(delta=0.5, trust_tau=0.2)
    assert "c" not in stay
    assert g.mesh_score(delta=0.5, trust_tau=0.2) > 0


def test_hurwitz_and_centroid() -> None:
    A = np.array([[-1.0, 0.0], [0.0, -2.0]])
    assert is_hurwitz_stable(A)
    A_bad = np.array([[0.5, 0.0], [0.0, -1.0]])
    assert not is_hurwitz_stable(A_bad)
    sig = np.sin(2 * np.pi * 10 * np.linspace(0, 1, 256))
    H = spectral_centroid(sig, sample_rate=256.0)
    assert H > 0


def test_composite_and_argmax() -> None:
    j = composite_objective(1.0, 1.0, 1.0, 10.0, 0.5, kappa=(1, 1, 1, -0.01, 0.5))
    assert isinstance(j, float)
    best = optimize_lambda(
        [
            {"S": 0.2, "C": 1, "M": 0.5, "H": 80, "theta_norm": 1.0},
            {"S": 0.9, "C": 1, "M": 0.9, "H": 20, "theta_norm": 0.2},
        ]
    )
    assert best["index"] == 1


def test_protocol_engine() -> None:
    proto = LambdaLightfootProtocol(mode=LambdaMode.GUARDIAN)
    msg = "authorize hold relay"
    st = proto.evaluate(message=msg, trusted_hash=sha512_hex(msg))
    assert st.C == 1
    assert st.mode == LambdaMode.GUARDIAN
    diag = proto.diagnose()
    assert diag["protocol"].startswith("Lightfoot-Lambda")
    assert "L01" in diag["equations"][0] or "L =" in diag["master"]


def test_override_requires_human() -> None:
    proto = LambdaLightfootProtocol(mode=LambdaMode.OVERRIDE)
    msg = "authorize hold"
    st = proto.evaluate(
        message=msg,
        trusted_hash=sha512_hex(msg),
        biometric_ok=False,
        timestamp_ok=True,
    )
    assert st.C == 0


def test_equation_lookup() -> None:
    eq = get_equation("L02")
    assert "cos" in eq.latex
    eq2 = get_equation("L20")
    assert "Theta" in eq2.latex or "theta" in eq2.latex.lower() or "Delta" in eq2.latex or "int" in eq2.latex


def test_tool_lambda_protocol() -> None:
    data = asyncio.run(
        KernelToolRunner().run("lambda_protocol", mode="guardian", message="authorize hold relay")
    )
    assert data["protocol"].startswith("Lightfoot-Lambda")
    assert data["master"] == "L = Φ(S, C, M, H, Θ)"
    assert "state" in data
    assert data["catalog_stats"]["total"] >= 50


def test_tool_equation_catalog() -> None:
    data = asyncio.run(KernelToolRunner().run("equation_catalog", family="lambda", eq_id="L01"))
    assert any("Lightfoot-Lambda" in p for p in data["stats"]["protocols"])
    assert data["detail"]["id"] == "L01"
