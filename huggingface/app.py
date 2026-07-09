"""
Symbolic Recursion Coherence — Hugging Face Space

Gradio chat UI with kernel tools + PrimalLang integration.
Deploy as a Space with sdk=gradio.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

# Python 3.13 removed stdlib audioop; Gradio/pydub need it via pyaudioop
try:
    import audioop  # noqa: F401
except ModuleNotFoundError:
    try:
        import pyaudioop as audioop
        sys.modules["audioop"] = audioop
    except ModuleNotFoundError:
        pass

# Ensure package is importable when run from Space root
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import gradio as gr

from symbolic_recursion.inference.chat_engine import CoherenceChatEngine
from symbolic_recursion.integrations.primallang_bridge import PrimalLangBridge
from symbolic_recursion.tools.kernel_tools import KernelToolRunner

_engine = CoherenceChatEngine()
_tools = KernelToolRunner()
_primallang = PrimalLangBridge()


def _run_async(coro):
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


async def _chat(message: str, history: list, session_id: str) -> tuple[str, list]:
    if not message.strip():
        return "", history
    result = await _engine.chat(message, session_id=session_id or "hf-space")
    tools_note = f"\n\n---\n*Model: {result.model} | Tools: {', '.join(result.tools_used)}*"
    if result.semantic_coherence is not None:
        tools_note += f" | Semantic coherence: {result.semantic_coherence:.2%}"
    reply = result.reply + tools_note
    history = history + [(message, reply)]
    return "", history


def chat_fn(message: str, history: list, session_id: str) -> tuple[str, list]:
    return _run_async(_chat(message, history, session_id))


async def _run_tool(tool: str, freq: float, hours: int) -> str:
    import json

    if tool == "primallang_cymatics":
        data = await _tools.run("primallang_cymatics", freq_hz=freq)
    elif tool == "primallang_fuse_q":
        data = await _tools.run("primallang_fuse_q", hours=int(hours))
    else:
        data = await _tools.run(tool, hours=int(hours))
    return json.dumps(data, default=str, indent=2)


def tool_fn(tool: str, freq: float, hours: int) -> str:
    return _run_async(_run_tool(tool, freq, hours))


def build_ui() -> gr.Blocks:
    with gr.Blocks(title="Symbolic Recursion Coherence") as demo:
        gr.Markdown(
            "# Symbolic Recursion Coherence Kernel\n"
            "Dx(t) + O(f)(t) with live sensors, Atlas fusion, PrimalLang cymatics, and MCP tools.\n\n"
            f"**PrimalLang:** {'available' if _primallang.available else 'not found'} | "
            f"**HF token:** {'set' if os.getenv('HF_TOKEN') or os.getenv('HUGGINGFACE_API_KEY') else 'not set (local-kernel fallback)'}"
        )
        with gr.Tab("Chat"):
            session = gr.Textbox(label="Session ID", value="hf-space", scale=1)
            chatbot = gr.Chatbot(label="Coherence Chat", height=420)
            msg = gr.Textbox(label="Message", placeholder="Ask about Q(t), coherence, cymatics, Atlas fusion...")
            with gr.Row():
                send = gr.Button("Send", variant="primary")
                clear = gr.Button("Clear")
            send.click(chat_fn, [msg, chatbot, session], [msg, chatbot])
            msg.submit(chat_fn, [msg, chatbot, session], [msg, chatbot])
            clear.click(lambda: ([], ""), outputs=[chatbot, msg])

        with gr.Tab("Kernel Tools"):
            tool_sel = gr.Dropdown(
                choices=[
                    "live_sensors",
                    "coherence_analysis",
                    "benchmark",
                    "atlas",
                    "primallang_cymatics",
                    "primallang_fuse_q",
                    "primallang_examples",
                ],
                value="live_sensors",
                label="Tool",
            )
            freq = gr.Slider(100, 1000, value=528, step=1, label="Cymatics freq (Hz)")
            hours = gr.Slider(1, 48, value=12, step=1, label="Sensor hours")
            run_btn = gr.Button("Run Tool", variant="primary")
            tool_out = gr.Code(label="Tool Output", language="json")
            run_btn.click(tool_fn, [tool_sel, freq, hours], tool_out)

        with gr.Tab("PrimalLang"):
            gr.Markdown("Run inline PrimalLang v3 code or browse examples.")
            examples = gr.JSON(
                label="Example scripts",
                value=_primallang.list_examples(category="cymatics")[:10] if _primallang.available else [],
            )
            code = gr.Code(
                label="PrimalLang code",
                language="python",
                value=(
                    "universe Demo = create()\n"
                    "signal drive = source sin freq=528.0 amp=1.0 len=1.0 dt=0.001\n"
                    "node plate = plate L=0.3 W=0.3 h=0.0073 density=2700 E=7e10 nu=0.33\n"
                    "node f_mn = eigenfreq plate=plate m=1 n=1\n"
                    "print f_mn\n"
                ),
            )
            pl_run = gr.Button("Run PrimalLang")
            pl_out = gr.Textbox(label="Output", lines=16)

            def run_pl(c: str) -> str:
                r = _primallang.run_code(c)
                parts = []
                if r.stdout:
                    parts.append(r.stdout)
                if r.error:
                    parts.append(f"ERROR: {r.error}")
                if r.context:
                    import json
                    parts.append(json.dumps(r.context, indent=2, default=str))
                return "\n".join(parts) or "(no output)"

            pl_run.click(run_pl, code, pl_out)

    return demo


demo = build_ui()

if __name__ == "__main__":
    demo.launch()