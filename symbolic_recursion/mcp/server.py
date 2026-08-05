"""
Symbolic Recursion Coherence — MCP Server

Exposes kernel tools (Dx/O(f), sensors, Atlas, gateway, PrimalLang) via Model Context Protocol.

Run (stdio — Cursor / Claude Desktop):
    python -m symbolic_recursion.mcp.server

Run (HTTP):
    python -m symbolic_recursion.mcp.server --http
"""

from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP

from ..tools.kernel_tools import KernelToolRunner

mcp = FastMCP(
    "symbolic-recursion-coherence",
    instructions=(
        "Symbolic Recursive Engine — public release stack. "
        "DBITS (Dynamic Quantum Bits): dbits_proofs, dbits_simulate, dbits_gate, dbits_spine, dbits_offset. "
        "Lightfoot-Lambda: lambda_protocol L=Φ(S,C,M,H,Θ). "
        "Verification: verify_claims, semantic_fatigue, primal_kalman. "
        "SRC sensors / primallang / equation_catalog also available."
    ),
)

_runner = KernelToolRunner()


def _json(data: Any) -> str:
    return json.dumps(data, default=str, indent=2)


@mcp.tool()
async def kernel_health() -> str:
    """Check SRC kernel health, engine availability, and gateway connection."""
    return _json(await _runner.run("health"))


@mcp.tool()
async def live_sensors() -> str:
    """Fetch live Q(t) from Open-Meteo + NOAA K-index and compute instant Dx."""
    return _json(await _runner.run("live_sensors"))


@mcp.tool()
async def sensor_series(hours: int = 12) -> str:
    """Fetch sensor time series, integrate Dx trajectory, Atlas fusion, and EWIC control."""
    return _json(await _runner.run("sensor_series", hours=hours))


@mcp.tool()
async def benchmark_operators() -> str:
    """Run 20-operator coherence benchmark table (gradient, Fourier, wavelet, etc.)."""
    return _json(await _runner.run("benchmark"))


@mcp.tool()
async def atlas_fusion() -> str:
    """Fuse 3IA Atlas recursive memory kernel with symbolic recursion trajectory."""
    return _json(await _runner.run("atlas"))


@mcp.tool()
async def worked_examples() -> str:
    """Run five forcing-function worked examples (oscillatory, fractal, hybrid, decay)."""
    return _json(await _runner.run("worked_examples"))


@mcp.tool()
async def compute_dx_meta() -> str:
    """Compute Dx/O(f) meta-operator examples with Lightfoot constants."""
    return _json(await _runner.run("compute"))


@mcp.tool()
async def gateway_offload() -> str:
    """Offload psi/RPO compute to the physics gateway (port 3000)."""
    return _json(await _runner.run("gateway"))


@mcp.tool()
async def coherence_analysis(hours: int = 12) -> str:
    """Diagnose recursion integrity and coherence retention from live sensor series."""
    return _json(await _runner.run("coherence_analysis", hours=hours))


@mcp.tool()
async def primallang_examples(category: str = "") -> str:
    """List available PrimalLang v3 example scripts (cymatics, quantum, alein)."""
    return _json(await _runner.run("primallang_examples", category=category))


@mcp.tool()
async def primallang_run(
    script_path: str = "",
    code: str = "",
) -> str:
    """Run a PrimalLang v3 script by path or inline code. Defaults to 528Hz cymatics demo."""
    return _json(await _runner.run("primallang_run", script_path=script_path, code=code))


@mcp.tool()
async def primallang_cymatics(freq_hz: float = 528.0) -> str:
    """Run PrimalLang cymatics demo: chladni plate, eigenfreq, modal response at given Hz."""
    return _json(await _runner.run("primallang_cymatics", freq_hz=freq_hz))


@mcp.tool()
async def primallang_fuse_q(hours: int = 12) -> str:
    """Fuse live Q(t) sensor series into PrimalLang time-series physics simulation."""
    return _json(await _runner.run("primallang_fuse_q", hours=hours))


@mcp.tool()
async def proximity_survey(device_id: str = "default") -> str:
    """Fuse phone motion/GPS/network + host WiFi into Q_proximity layered on environmental Q(t)."""
    return _json(await _runner.run("proximity_survey", device_id=device_id))


@mcp.tool()
async def wifi_survey() -> str:
    """Scan nearby WiFi networks from the host machine (Windows netsh)."""
    return _json(await _runner.run("wifi_survey"))


@mcp.tool()
async def lambda_protocol(
    mode: str = "guardian",
    message: str = "authorize hold relay",
    biometric_ok: bool = True,
    timestamp_ok: bool = True,
) -> str:
    """
    Lightfoot-Lambda Protocol eval: L=Φ(S,C,M,H,Θ).
    Modes: guardian | override | blacksite. Command integrity SHA-512 + human verify, mesh, harmonic H, env Θ/Dx.
    """
    return _json(
        await _runner.run(
            "lambda_protocol",
            mode=mode,
            message=message,
            biometric_ok=biometric_ok,
            timestamp_ok=timestamp_ok,
        )
    )


@mcp.tool()
async def equation_catalog(family: str = "", eq_id: str = "") -> str:
    """List Lightfoot-Lambda equations (L01–L35 formal, O01–O25 operational). Filter by family or eq_id (e.g. L01)."""
    return _json(await _runner.run("equation_catalog", family=family, eq_id=eq_id))


@mcp.tool()
async def verify_claims(text: str) -> str:
    """
    Primal Verification Agent: split text into claims, score confidence,
    run Primal Kalman coherence filter, flag VERIFIED/SUSPECT/HALLUCINATION.
    """
    return _json(await _runner.run("verify_claims", text=text, message=text))


@mcp.tool()
async def semantic_fatigue(text: str) -> str:
    """Semantic fatigue + SREC collapse (β intent, wave integrator, redundancy)."""
    return _json(await _runner.run("semantic_fatigue", text=text, message=text))


@mcp.tool()
async def primal_kalman(scores: str = "0.95,0.9,0.2,0.85") -> str:
    """Run Primal Kalman over a comma-separated list of observation confidences z_k."""
    vals = [float(x.strip()) for x in scores.split(",") if x.strip()]
    return _json(await _runner.run("primal_kalman", scores=vals))


@mcp.tool()
async def dbits_proofs(proof: str = "") -> str:
    """
    Run DBITS paper proof certificates (6/6): jacobian, lyapunov, gates, continuous_pl, cpl, scale.
    Empty proof = run all. Paper: Dynamic Quantum Bits — Donte Lightfoot 2025.
    """
    return _json(await _runner.run("dbits_proofs", proof=proof))


@mcp.tool()
async def dbits_simulate(steps: int = 150, n_agents: int = 32, x0: float = 0.5, m0: float = 0.2) -> str:
    """Simulate single dbit PL trajectory + multi-dbit scale energy decay."""
    return _json(await _runner.run("dbits_simulate", steps=steps, n_agents=n_agents, x0=x0, m0=m0))


@mcp.tool()
async def dbits_gate(gate: str = "F9_pl_kernel", x0: float = 0.5, m0: float = 0.2) -> str:
    """Apply one of 10 DBITS gate families (F1–F10 / named gates)."""
    return _json(await _runner.run("dbits_gate", gate=gate, x0=x0, m0=m0))


@mcp.tool()
async def dbits_spine() -> str:
    """Return PIQB DBITS spine ontology nodes + gate list + μ/D0 constants."""
    return _json(await _runner.run("dbits_spine"))


@mcp.tool()
async def dbits_offset(t_end: float = 4.0, n_points: int = 40, x0: float = 150.0) -> str:
    """Continuous dbit offset simulator → D0 attractor (gateway-compatible)."""
    return _json(await _runner.run("dbits_offset", t_end=t_end, n_points=n_points, x0=x0))


@mcp.tool()
async def amyloid_beta() -> str:
    """Run Amyloid beta-42 4-qubit quantum prototype (Hamiltonian evolution + measurement stats)."""
    return _json(await _runner.run("amyloid_beta"))


@mcp.tool()
async def chat_with_kernel(message: str, session_id: str = "mcp") -> str:
    """Chat with the SRC inference model using automatic kernel tool selection."""
    from ..inference.chat_engine import CoherenceChatEngine

    engine = CoherenceChatEngine()
    result = await engine.chat(message, session_id=session_id)
    return _json(
        {
            "reply": result.reply,
            "model": result.model,
            "tools_used": result.tools_used,
            "semantic_coherence": result.semantic_coherence,
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="SRC MCP Server")
    parser.add_argument("--http", action="store_true", help="Use streamable HTTP transport")
    parser.add_argument("--port", type=int, default=8090, help="HTTP port (default 8090)")
    args = parser.parse_args()
    if args.http:
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()