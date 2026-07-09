"""Shared kernel tool execution for chat engine, MCP server, and REST API."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

from ..coherence import benchmark_operators, coherence_retention
from ..data.public_feeds import PublicSensorFeed
from ..data.survey_store import STORE
from ..data.wifi_survey import scan_wifi_networks
from ..integrations.atlas_bridge import AtlasBridge
from ..integrations.gateway_client import GatewayClient
from ..integrations.primal_bridge import PrimalBridge
from ..integrations.primallang_bridge import PrimalLangBridge
from ..kernel import SymbolicRecursionKernel, run_worked_examples

TOOL_NAMES = [
    "health",
    "live_sensors",
    "sensor_series",
    "benchmark",
    "atlas",
    "worked_examples",
    "compute",
    "gateway",
    "coherence_analysis",
    "primallang_run",
    "primallang_examples",
    "primallang_cymatics",
    "primallang_fuse_q",
    "proximity_survey",
    "wifi_survey",
]


def _load_dotenv() -> None:
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


class KernelToolRunner:
    """Executes symbolic recursion kernel tools."""

    def __init__(self):
        _load_dotenv()
        self._feed = PublicSensorFeed()
        self._bridge = PrimalBridge()
        self._primallang = PrimalLangBridge()
        self._atlas = AtlasBridge()
        self._gateway = GatewayClient()

    def detect_tools(self, message: str) -> List[str]:
        m = message.lower()
        tools: List[str] = ["health"]
        if any(w in m for w in ("sensor", "live", "weather", "temperature", "wind", "pressure", "kp", "feed", "q(t)")):
            tools.append("live_sensors")
        if any(w in m for w in ("series", "trajectory", "history", "hours", "timeline", "chart")):
            tools.append("sensor_series")
        if any(w in m for w in ("benchmark", "operator", "gradient", "fourier", "wavelet", "compare", "retention")):
            tools.append("benchmark")
        if any(w in m for w in ("atlas", "3ia", "attractor", "planck", "memory")):
            tools.append("atlas")
        if any(w in m for w in ("example", "forcing", "oscillat", "fractal", "hybrid", "decay")):
            tools.append("worked_examples")
        if any(w in m for w in ("dx", "integral", "compute", "meta", "o(f)", "recursion")):
            tools.append("compute")
        if any(w in m for w in ("gateway", "psi", "rpo", "stk", "offload")):
            tools.append("gateway")
        if any(w in m for w in ("coherence", "collapse", "integrity", "stable", "diagnostic", "semantic")):
            tools.append("coherence_analysis")
        if any(
            w in m
            for w in (
                "phone",
                "proximity",
                "survey",
                "wifi",
                "wi-fi",
                "accelerometer",
                "motion",
                "orientation",
                "gps",
                "mobile",
                "device sensor",
            )
        ):
            tools.append("proximity_survey")
            if any(w in m for w in ("wifi", "wi-fi", "network", "ssid", "signal")):
                tools.append("wifi_survey")
        if any(
            w in m
            for w in (
                "primallang",
                "primal lang",
                "primal script",
                ".primal",
                "cymatics",
                "chladni",
                "quantum state",
                "alein",
            )
        ):
            tools.append("primallang_examples")
            if any(w in m for w in ("528", "440", "741", "hz", "cymatics", "chladni", "freq", "frequency")):
                tools.append("primallang_cymatics")
            elif any(w in m for w in ("fuse", "q(t)", "q series", "sensor fusion")):
                tools.append("primallang_fuse_q")
            else:
                tools.append("primallang_run")
        return list(dict.fromkeys(tools))

    async def run(
        self,
        name: str,
        *,
        script_path: str = "",
        code: str = "",
        freq_hz: float = 528.0,
        category: str = "",
        hours: int = 12,
        device_id: str = "default",
    ) -> Dict[str, Any]:
        if name == "health":
            from ..inference.huggingface_client import load_hf_token

            gw_ok = False
            try:
                await self._gateway.health()
                gw_ok = True
            except Exception:
                pass
            return {
                "engines": {
                    **self._bridge.engines_available,
                    "primallang_interpreter": self._primallang.available,
                },
                "primallang_root": self._primallang.root_path,
                "gateway_connected": gw_ok,
                "huggingface_authenticated": bool(load_hf_token()),
                "constants": {"mu": 0.16905, "a": 1.0, "b": 0.091, "D_attractor": 149.999},
            }
        if name == "live_sensors":
            snap = await self._feed.fetch_current()
            fused = STORE.fused_q(snap.q_t, device_id)
            q_use = fused["Q_total"] if fused["proximity"]["source"] != "none" else snap.q_t
            dx = SymbolicRecursionKernel().step(q_use, dt=1.0)
            return {
                "timestamp": snap.timestamp,
                "DT": snap.dt_dev,
                "DP": snap.dp_dev,
                "DEM": snap.dem_dev,
                "DW": snap.dw_dev,
                "Q_t": snap.q_t,
                "Q_total": fused["Q_total"],
                "proximity": fused["proximity"],
                "dx_instant": dx,
                "source": snap.source,
                "survey_url": "/survey",
            }
        if name == "sensor_series":
            series = await self._feed.fetch_series(hours=hours)
            q = np.array([s.q_t for s in series])
            dx = SymbolicRecursionKernel().integrate_series(q, dt=3600.0)
            primal = self._bridge.from_sensor_snapshots(series, dt=3600.0)
            return {
                "points": len(series),
                "dx_final": float(dx[-1]),
                "coherence_retention": coherence_retention(q, dx),
                "atlas_fusion": self._atlas.fuse_with_symbolic_recursion(q, dx),
                "ewic_control": primal.get("ewic_control"),
            }
        if name == "benchmark":
            rows = benchmark_operators()
            return {"operators_tested": len(rows), "top_gains": rows[:5]}
        if name == "atlas":
            series = await self._feed.fetch_series(hours=6)
            q = np.array([s.q_t for s in series])
            dx = SymbolicRecursionKernel().integrate_series(q, dt=3600.0)
            return self._atlas.fuse_with_symbolic_recursion(q, dx)
        if name == "worked_examples":
            return run_worked_examples(n_points=100)
        if name == "compute":
            return {"worked_examples": run_worked_examples(n_points=50), "meta": {"b": 0.091, "mu": 0.16905}}
        if name == "gateway":
            try:
                return {"psi": await self._gateway.compute_psi(), "constants": await self._gateway.constants()}
            except Exception as e:
                return {"error": str(e)}
        if name == "coherence_analysis":
            series = await self._feed.fetch_series(hours=hours)
            q = np.array([s.q_t for s in series])
            dx = SymbolicRecursionKernel().integrate_series(q, dt=3600.0)
            score = coherence_retention(q, dx)
            return {
                "coherence_retention": score,
                "recursion_integrity": "PRESERVED" if score > 0.4 else "BREACH_RISK",
                "dx_final": float(dx[-1]),
                "diagnosis": "Recursive alignment intact." if score > 0.5 else "Monitor sensor coupling.",
            }
        if name == "primallang_examples":
            return {
                "available": self._primallang.available,
                "constants": self._primallang.constants(),
                "examples": self._primallang.list_examples(category=category)[:20],
            }
        if name == "primallang_run":
            if code.strip():
                result = self._primallang.run_code(code)
            elif script_path.strip():
                result = self._primallang.run_script(script_path)
            else:
                default = "examples/alein/cymatics/run_41_528hz_chladni.primal"
                result = self._primallang.run_script(default)
            return {
                "ok": result.ok,
                "stdout": result.stdout,
                "context": result.context,
                "error": result.error,
                "script_path": result.script_path,
            }
        if name == "primallang_cymatics":
            result = self._primallang.run_cymatics(freq_hz=freq_hz)
            return {
                "ok": result.ok,
                "freq_hz": freq_hz,
                "stdout": result.stdout,
                "context": result.context,
                "error": result.error,
            }
        if name == "primallang_fuse_q":
            series = await self._feed.fetch_series(hours=hours)
            q = [s.q_t for s in series]
            result = self._primallang.fuse_q_series(q, dt=3600.0)
            return {
                "ok": result.ok,
                "stdout": result.stdout,
                "context": result.context,
                "error": result.error,
                "q_points": len(q),
            }
        if name == "proximity_survey":
            snap = await self._feed.fetch_current()
            prox = STORE.build_snapshot(device_id)
            fused = STORE.fused_q(snap.q_t, device_id)
            return {
                "fused": fused,
                "proximity": {
                    "DM": prox.dm_dev,
                    "DO": prox.do_dev,
                    "DWi": prox.dwi_dev,
                    "DGeo": prox.dgeo_dev,
                    "Q_proximity": prox.q_proximity,
                    "phone_readings": prox.phone_readings,
                    "wifi_networks": prox.wifi_networks,
                    "source": prox.source,
                },
                "store": STORE.status(),
                "survey_url": "http://localhost:8080/survey",
                "hint": "Open /survey on your phone to stream motion, GPS, and network sensors.",
            }
        if name == "wifi_survey":
            networks = scan_wifi_networks()
            STORE.set_wifi_scan(networks)
            return {
                "count": len(networks),
                "networks": [
                    {"ssid": n.ssid, "signal_pct": n.signal_pct, "channel": n.channel, "auth": n.auth}
                    for n in networks[:20]
                ],
                "scanned_at": STORE._wifi_scanned_at,
            }
        return {"error": f"Unknown tool: {name}"}