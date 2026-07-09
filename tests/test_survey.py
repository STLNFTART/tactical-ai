"""Tests for phone + WiFi proximity survey."""

from __future__ import annotations

import asyncio

from symbolic_recursion.data.survey_store import STORE, SurveyStore
from symbolic_recursion.data.wifi_survey import scan_wifi_networks
from symbolic_recursion.tools.kernel_tools import KernelToolRunner


def test_phone_reading_fusion() -> None:
    store = SurveyStore()
    store.add_phone_batch(
        "test-device",
        [
            {
                "timestamp": "2026-01-01T00:00:00Z",
                "accel_x": 0.0,
                "accel_y": 0.0,
                "accel_z": 9.81,
                "alpha": 10.0,
                "beta": 45.0,
                "gamma": 0.0,
                "accuracy_m": 15.0,
                "network_rtt_ms": 40.0,
            }
        ],
    )
    snap = store.build_snapshot("test-device")
    assert snap.q_proximity >= 0
    assert snap.phone_readings == 1
    fused = store.fused_q(1.5, "test-device")
    assert fused["Q_total"] > 1.5


def test_wifi_scan_runs() -> None:
    nets = scan_wifi_networks()
    assert isinstance(nets, list)


def test_proximity_tool() -> None:
    STORE.add_phone_batch("pytest", [{"accel_z": 9.8, "network_rtt_ms": 55}])
    data = asyncio.run(KernelToolRunner().run("proximity_survey", device_id="pytest"))
    assert "fused" in data
    assert "proximity" in data