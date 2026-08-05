---
title: Symbolic Recursion Coherence
emoji: 🌀
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 5.9.1
python_version: "3.12"
app_file: app.py
pinned: false
license: mit
short_description: SRC kernel + Amyloid β-42 prototype + PrimalLang
tags:
  - symbolic-recursion
  - quantum-simulation
  - amyloid-beta
  - coherence-kernel
  - primallang
---

# Symbolic Recursion Coherence Kernel

Inference stack for **Symbolic Recursion as a Meta-Operator for Coherence in Complex Systems**, plus an open **Amyloid beta-42 4-qubit quantum prototype** (full circuit embedded in the model).

## Operators

- **Dx(t)** = ∫ a·Q(t) dt — symbolic recursion integral
- **O(f)(t)** = ∫ b·f(t) dt — meta-operator
- **Q(t)** = DT + DP + DEM + DW — composite sensor deviation (Open-Meteo + NOAA K-index)

Constants: μ = 0.16905 (Lightfoot), D attractor = 149.999

## Features

| Layer | Capability |
|-------|------------|
| **Kernel** | Dx/O(f) integration, 20-operator benchmarks, worked examples |
| **Sensors** | Live weather + geomagnetic feeds (no API key) |
| **Atlas** | 3IA recursive memory kernel fusion |
| **PrimalLang** | Cymatics, quantum state, chladni plate physics scripts |
| **MCP** | 13 tools for Cursor/agents (`python -m symbolic_recursion.mcp.server`) |
| **Chat** | HF Inference API + Gemini fallback + local kernel |

## MCP Tools

```
kernel_health          live_sensors           sensor_series
benchmark_operators    atlas_fusion           worked_examples
compute_dx_meta        gateway_offload        coherence_analysis
primallang_examples    primallang_run         primallang_cymatics
primallang_fuse_q      chat_with_kernel
```

### Cursor / Claude Desktop config

```json
{
  "mcpServers": {
    "src-coherence": {
      "command": "python",
      "args": ["-m", "symbolic_recursion.mcp.server"],
      "cwd": "/path/to/symbolic-recursion-coherence"
    }
  }
}
```

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `HF_TOKEN` | Hugging Face Inference API (chat model) |
| `HF_CHAT_MODEL` | Default: `meta-llama/Llama-3.1-8B-Instruct` |
| `GATEWAY_URL` | Physics gateway (optional, default `http://localhost:3000`) |
| `SENSOR_LAT` / `SENSOR_LON` | Default sensor location |

## Local Run

```bash
pip install -e ".[hf,mcp]"
cd huggingface && python app.py
```

## API

When running the full stack (`uvicorn symbolic_recursion.server:app --port 8080`):

- `GET /health` — kernel status
- `POST /api/chat` — inference chat
- `POST /api/primallang/run` — run `.primal` scripts
- `POST /api/primallang/cymatics` — cymatics demo
- `GET /api/tools/{tool_name}` — direct tool access