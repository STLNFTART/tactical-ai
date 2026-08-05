"""
Symbolic Recursion Coherence — Hugging Face Space (Gradio 5)
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

if "audioop" not in sys.modules:
    try:
        import audioop  # noqa: F401
    except ModuleNotFoundError:
        for _mod in ("audioop_lts", "pyaudioop"):
            try:
                sys.modules["audioop"] = __import__(_mod)
                break
            except ModuleNotFoundError:
                continue

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_VENDOR = ROOT / "vendor" / "primallang_v3"
if _VENDOR.is_dir() and str(_VENDOR) not in sys.path:
    sys.path.insert(0, str(_VENDOR))
    os.environ.setdefault("PRIMALLANG_ROOT", str(_VENDOR))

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
        if loop.is_running():
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                return pool.submit(asyncio.run, coro).result()
        return loop.run_until_complete(coro)
    except RuntimeError:
        return asyncio.run(coro)


def chat_fn(message: str, history: list, session_id: str):
    """Gradio 5 messages format: [{role, content}, ...]."""
    history = list(history or [])
    if not (message or "").strip():
        return "", history

    async def _go():
        return await _engine.chat(message, session_id=session_id or "hf-space")

    result = _run_async(_go())
    tools_note = f"\n\n---\n*Model: {result.model} | Tools: {', '.join(result.tools_used)}*"
    if result.semantic_coherence is not None:
        tools_note += f" | Semantic coherence: {result.semantic_coherence:.2%}"
    reply = (result.reply or "") + tools_note
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": reply})
    return "", history


def tool_fn(tool: str, freq: float, hours: float) -> str:
    async def _go():
        if tool == "primallang_cymatics":
            return await _tools.run("primallang_cymatics", freq_hz=float(freq))
        if tool == "primallang_fuse_q":
            return await _tools.run("primallang_fuse_q", hours=int(hours))
        return await _tools.run(tool, hours=int(hours))

    return json.dumps(_run_async(_go()), default=str, indent=2)


def run_pl(code: str) -> str:
    r = _primallang.run_code(code or "")
    parts = []
    if r.stdout:
        parts.append(r.stdout)
    if r.error:
        parts.append(f"ERROR: {r.error}")
    if r.context:
        parts.append(json.dumps(r.context, indent=2, default=str))
    return "\n".join(parts) or "(no output)"


def amyloid_run() -> str:
    """Run Amyloid beta-42 package mode (no medical claims)."""
    try:
        from symbolic_recursion.models.amyloid_beta import (
            AmyloidBeta42Model,
            verify_package_integrity,
        )

        integrity = verify_package_integrity()
        model = AmyloidBeta42Model()
        result = model.run(use_package=True)
        # Keep circuit available but do not flood the UI with 37k chars by default
        circuit_preview = (model.full_circuit or "")[:1200]
        payload = {
            "claim_boundary": result.get("claim_boundary"),
            "status": result.get("status"),
            "integrity": {
                "all_core_match": integrity.get("all_core_match"),
                "matched": integrity.get("matched"),
                "checked": integrity.get("checked"),
            },
            "circuit_embedded_in_model": True,
            "circuit_moments": model.circuit_moments,
            "circuit_sha256": model.circuit_sha256,
            "spectrum": result.get("spectrum"),
            "state_energy": result.get("state_energy"),
            "tvd_bit_reversed": result.get("tvd_samples_vs_statevector_bit_reversed"),
            "entropy_bits": result.get("entropy_bits"),
            "z_expectations": result.get("z_expectations"),
            "circuit_preview_head": circuit_preview,
            "note": "Full circuit is on the model (model.full_circuit) and in the GitHub package.",
        }
        return json.dumps(payload, indent=2, default=str)
    except Exception as e:
        return json.dumps({"error": str(e)}, indent=2)


def amyloid_full_circuit() -> str:
    try:
        from symbolic_recursion.models.amyloid_beta import AmyloidBeta42Model

        return AmyloidBeta42Model().full_circuit
    except Exception as e:
        return f"ERROR: {e}"


def build_ui() -> gr.Blocks:
    with gr.Blocks(title="Symbolic Recursion Coherence") as demo:
        gr.Markdown(
            "# Symbolic Recursion Coherence Kernel\n"
            "Dx(t) + O(f)(t) · live Q(t) · Amyloid β-42 prototype · PrimalLang · MCP tools\n\n"
            f"**PrimalLang:** {'available' if _primallang.available else 'not found'} | "
            f"**HF token:** {'set' if os.getenv('HF_TOKEN') or os.getenv('HUGGINGFACE_API_KEY') else 'not set (local-kernel fallback)'}\n\n"
            "> **Claim boundary:** Amyloid exhibit is a **4-qubit truncated prototype**, "
            "not a full biological model and not medical advice."
        )

        with gr.Tab("Chat"):
            session = gr.Textbox(label="Session ID", value="hf-space")
            chatbot = gr.Chatbot(label="Coherence Chat", height=420, type="messages")
            msg = gr.Textbox(
                label="Message",
                placeholder="Ask about Q(t), coherence, cymatics, Atlas fusion...",
            )
            with gr.Row():
                send = gr.Button("Send", variant="primary")
                clear = gr.Button("Clear")
            send.click(chat_fn, [msg, chatbot, session], [msg, chatbot])
            msg.submit(chat_fn, [msg, chatbot, session], [msg, chatbot])
            clear.click(lambda: ([], ""), outputs=[chatbot, msg])

        with gr.Tab("Kernel Tools"):
            tool_sel = gr.Dropdown(
                choices=[
                    "health",
                    "live_sensors",
                    "coherence_analysis",
                    "benchmark",
                    "atlas",
                    "compute",
                    "worked_examples",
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
            tool_out = gr.Textbox(label="Tool Output", lines=20)
            run_btn.click(tool_fn, [tool_sel, freq, hours], tool_out)

        with gr.Tab("PrimalLang"):
            gr.Markdown("Run inline PrimalLang v3 code.")
            code = gr.Textbox(
                label="PrimalLang code",
                lines=10,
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
            pl_run.click(run_pl, code, pl_out)

        with gr.Tab("Amyloid β-42"):
            gr.Markdown(
                "## Amyloid beta-42 quantum prototype\n"
                "Open 4-qubit / 4-site truncated exhibit. Full circuit is **embedded in the model** "
                "(`AmyloidBeta42Model.full_circuit`). Not clinical use.\n\n"
                "GitHub: `STLNFTART/symbolic-recursion-coherence`"
            )
            ab_run = gr.Button("Run package verification", variant="primary")
            ab_out = gr.Textbox(label="Run result (metrics + integrity)", lines=22)
            ab_run.click(amyloid_run, outputs=ab_out)
            ab_circ = gr.Button("Show full circuit (complete dump)")
            ab_circ_out = gr.Textbox(label="Full circuit", lines=24)
            ab_circ.click(amyloid_full_circuit, outputs=ab_circ_out)

    return demo


demo = build_ui()

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", "7860")),
    )
