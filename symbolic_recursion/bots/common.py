"""Shared bot logic for Slack and Telegram."""

from __future__ import annotations

import re
from typing import Optional

from ..inference.chat_engine import ChatResponse, CoherenceChatEngine
from ..tools.kernel_tools import KernelToolRunner

MAX_REPLY_LEN = 3900

HELP_TEXT = """*Symbolic Recursive Engine*

Ask anything about Q(t), Dx, coherence, PrimalLang cymatics, or Atlas fusion.

*Quick commands:*
• `/sensors` — live Q(t) + Dx
• `/coherence` — recursion integrity diagnosis
• `/cymatics [hz]` — PrimalLang plate physics (default 528)
• `/survey` — phone + WiFi proximity sensors
• `/wifi` — scan nearby WiFi from host
• `/clear` — reset conversation
• `/help` — this message

Phone survey page: http://localhost:8080/survey
Or just type a question in plain English."""


def format_reply(result: ChatResponse, *, include_meta: bool = True) -> str:
    text = result.reply.strip()
    if include_meta:
        meta = f"\n\n_Model: {result.model}_"
        if result.tools_used:
            meta += f" | _Tools: {', '.join(result.tools_used)}_"
        if result.semantic_coherence is not None:
            meta += f" | _Coherence: {result.semantic_coherence:.0%}_"
        text += meta
    if len(text) > MAX_REPLY_LEN:
        text = text[: MAX_REPLY_LEN - 20] + "\n\n…(truncated)"
    return text


class BotAgent:
    """Platform-agnostic coherence agent."""

    def __init__(self):
        self.engine = CoherenceChatEngine()
        self.tools = KernelToolRunner()

    def session_id(self, platform: str, user_id: str, channel_id: str = "") -> str:
        return f"{platform}:{channel_id or 'dm'}:{user_id}"

    async def handle(self, platform: str, user_id: str, text: str, channel_id: str = "") -> str:
        raw = (text or "").strip()
        if not raw:
            return "Send a message or /help for commands."

        sid = self.session_id(platform, user_id, channel_id)
        cmd = raw.lower().split()[0] if raw.startswith("/") else ""

        if cmd in ("/help", "/start"):
            return HELP_TEXT
        if cmd == "/clear":
            self.engine.clear_session(sid)
            return "Session cleared. Ask about Q(t), coherence, or cymatics."

        if cmd == "/sensors":
            data = await self.tools.run("live_sensors")
            q = data.get("Q_t", 0)
            dx = data.get("dx_instant", 0)
            return (
                f"*Live sensors*\n"
                f"Q(t) = {q:.4f}\n"
                f"Dx instant = {dx:.6f}\n"
                f"DT={data.get('DT', 0):.3f} DP={data.get('DP', 0):.3f} "
                f"DEM={data.get('DEM', 0):.3f} DW={data.get('DW', 0):.3f}\n"
                f"Source: {data.get('source', 'unknown')}"
            )

        if cmd == "/coherence":
            data = await self.tools.run("coherence_analysis")
            score = data.get("coherence_retention", 0)
            return (
                f"*Coherence analysis*\n"
                f"Retention: {score:.1%}\n"
                f"Integrity: {data.get('recursion_integrity', 'UNKNOWN')}\n"
                f"Dx final: {data.get('dx_final', 0):.4f}\n"
                f"{data.get('diagnosis', '')}"
            )

        if cmd == "/survey":
            data = await self.tools.run("proximity_survey", device_id=sid)
            p = data.get("proximity", {})
            f = data.get("fused", {})
            if p.get("source") == "none":
                return (
                    "*No phone data yet.*\n"
                    "Open http://localhost:8080/survey on your phone and tap Start.\n"
                    f"WiFi networks visible: {p.get('wifi_networks', 0)}"
                )
            return (
                f"*Proximity survey*\n"
                f"Q_total = {f.get('Q_total', 0):.4f}\n"
                f"DM={p.get('DM')} DO={p.get('DO')} DWi={p.get('DWi')} DGeo={p.get('DGeo')}\n"
                f"Source: {p.get('source')} | readings: {p.get('phone_readings', 0)}"
            )

        if cmd == "/wifi":
            data = await self.tools.run("wifi_survey")
            nets = data.get("networks", [])
            if not nets:
                return "No WiFi networks found (scan requires Windows host with WiFi)."
            lines = [f"*{n['ssid']}* — {n['signal_pct']}%" for n in nets[:8]]
            return f"*WiFi survey* ({data.get('count', 0)} networks)\n" + "\n".join(lines)

        if cmd.startswith("/cymatics"):
            parts = raw.split()
            freq = 528.0
            if len(parts) > 1:
                try:
                    freq = float(parts[1])
                except ValueError:
                    pass
            data = await self.tools.run("primallang_cymatics", freq_hz=freq)
            if not data.get("ok"):
                return f"Cymatics failed: {data.get('error', 'unknown')}"
            ctx = data.get("context", {}).get("nodes", {})
            f_mn = ctx.get("f_mn", {}).get("value", "?")
            eta = ctx.get("eta", {}).get("value", "?")
            return f"*Cymatics @ {freq} Hz*\nEigenfreq f_11 = {f_mn} Hz\nModal η = {eta}"

        # Strip bot mention for Slack (<@U123> hello)
        message = re.sub(r"<@[A-Z0-9]+>\s*", "", raw).strip() or raw
        result = await self.engine.chat(message, session_id=sid)
        return format_reply(result)