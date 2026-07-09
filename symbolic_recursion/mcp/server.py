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
        "Symbolic Recursion Coherence kernel — Dx(t), O(f)(t), Q(t)=DT+DP+DEM+DW. "
        "Use live_sensors and coherence_analysis for diagnostics. "
        "Use primallang_* tools for PrimalLang v3 cymatics/quantum scripts."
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