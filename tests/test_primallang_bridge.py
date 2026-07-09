"""Tests for PrimalLang bridge and kernel tools."""

from __future__ import annotations

import pytest

from symbolic_recursion.integrations.primallang_bridge import PrimalLangBridge
from symbolic_recursion.tools.kernel_tools import KernelToolRunner, TOOL_NAMES


@pytest.fixture
def bridge() -> PrimalLangBridge:
    return PrimalLangBridge()


def test_primallang_available(bridge: PrimalLangBridge) -> None:
    assert bridge.available, "PrimalLang interpreter should be on this machine"


def test_list_examples(bridge: PrimalLangBridge) -> None:
    examples = bridge.list_examples(category="cymatics")
    assert len(examples) > 0
    assert any("chladni" in e["name"] for e in examples)


def test_run_cymatics(bridge: PrimalLangBridge) -> None:
    result = bridge.run_cymatics(freq_hz=528.0)
    assert result.ok, result.error
    assert "f_mn" in result.context.get("nodes", {})
    assert result.stdout


def test_run_script_default(bridge: PrimalLangBridge) -> None:
    result = bridge.run_script("examples/alein/cymatics/run_41_528hz_chladni.primal")
    assert result.ok, result.error
    nodes = result.context.get("nodes", {})
    assert "eta" in nodes


def test_fuse_q_series(bridge: PrimalLangBridge) -> None:
    q = [0.1, 0.2, 0.15, 0.3, 0.25]
    result = bridge.fuse_q_series(q, dt=3600.0)
    assert result.ok, result.error
    assert "src_fusion" in result.context


def test_tool_names_include_primallang() -> None:
    assert "primallang_run" in TOOL_NAMES
    assert "primallang_cymatics" in TOOL_NAMES


def test_detect_primallang_tools() -> None:
    runner = KernelToolRunner()
    tools = runner.detect_tools("run primallang cymatics at 528 hz")
    assert "primallang_cymatics" in tools
    assert "primallang_examples" in tools


def test_run_primallang_cymatics_tool() -> None:
    import asyncio

    runner = KernelToolRunner()
    data = asyncio.run(runner.run("primallang_cymatics", freq_hz=440.0))
    assert data["ok"]
    assert data["freq_hz"] == 440.0