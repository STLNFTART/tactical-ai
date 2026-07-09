"""Full PrimalLang v3 interpreter bridge for Symbolic Recursion Coherence."""

from __future__ import annotations

import io
import sys
from contextlib import redirect_stdout
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

_PRIMALLANG_ROOTS = [
    Path(__file__).resolve().parents[2] / "vendor" / "primallang_v3",
    Path(__file__).resolve().parents[2].parent
    / "primal-lang-evolution"
    / "sources"
    / "local-downloads"
    / "extracted"
    / "primallang_v3"
    / "primallang_v3",
    Path(__file__).resolve().parents[2].parent
    / "primal-lang-evolution"
    / "repo",
]


def _resolve_primallang_root() -> Optional[Path]:
    for root in _PRIMALLANG_ROOTS:
        if (root / "primallang" / "interpreter.py").exists():
            return root
    env = Path(__file__).resolve().parents[2] / "config" / "resources.json"
    if env.exists():
        import json

        try:
            data = json.loads(env.read_text(encoding="utf-8"))
            p = Path(data.get("engines", {}).get("primallang_physics", {}).get("path", ""))
            if p.exists():
                return p
        except Exception:
            pass
    return None


def _ensure_import() -> Any:
    root = _resolve_primallang_root()
    if root is None:
        return None
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    try:
        from primallang.interpreter import (
            DataType,
            MU,
            D0,
            run_script,
            run_string,
        )
        return run_script, run_string, DataType, MU, D0, root
    except ImportError:
        return None


def _serialize_typed(data: Any, dtype_enum: Any) -> Dict[str, Any]:
    dtype = data.dtype.value if hasattr(data.dtype, "value") else str(data.dtype)
    out: Dict[str, Any] = {"dtype": dtype, "repr": repr(data)}
    if data.dtype == dtype_enum.SCALAR:
        out["value"] = float(data.value)
    elif data.dtype == dtype_enum.VECTOR:
        out["value"] = [float(v) for v in data.value]
    elif data.dtype == dtype_enum.TIME_SERIES:
        t, y = data.value
        out["value"] = {
            "t": [float(v) for v in t[:50]],
            "y": [float(v) for v in y[:50]],
            "n": len(y),
            "y_mean": float(np.mean(y)) if y else 0.0,
            "y_std": float(np.std(y)) if len(y) > 1 else 0.0,
        }
    elif data.dtype == dtype_enum.QUANTUM_STATE:
        p0, p1 = data.value.probabilities()
        out["value"] = {"p0": float(p0), "p1": float(p1)}
    elif data.dtype == dtype_enum.PLATE:
        plate = data.value
        out["value"] = {
            "L": getattr(plate, "L", None),
            "W": getattr(plate, "W", None),
            "h": getattr(plate, "h", None),
        }
    else:
        out["value"] = str(data.value)
    if data.metadata:
        out["metadata"] = {k: str(v) for k, v in data.metadata.items()}
    return out


def _serialize_context(ctx: Any, dtype_enum: Any) -> Dict[str, Any]:
    return {
        "signals": {k: _serialize_typed(v, dtype_enum) for k, v in ctx.signals.items()},
        "nodes": {k: _serialize_typed(v, dtype_enum) for k, v in ctx.nodes.items()},
        "manifolds": list(ctx.manifolds.keys()),
        "isotopes": list(ctx.isotopes.keys()),
    }


@dataclass
class PrimalLangResult:
    ok: bool
    stdout: str = ""
    context: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    script_path: Optional[str] = None


class PrimalLangBridge:
    """Runs PrimalLang v3 scripts and integrates with SRC Q(t) series."""

    def __init__(self):
        self._imports = _ensure_import()
        self._root = self._imports[-1] if self._imports else None

    @property
    def available(self) -> bool:
        return self._imports is not None

    @property
    def root_path(self) -> Optional[str]:
        return str(self._root) if self._root else None

    def constants(self) -> Dict[str, float]:
        if not self._imports:
            return {}
        _, _, _, MU, D0, _ = self._imports
        return {"mu": MU, "D0": D0, "D_attractor": 149.999}

    def list_examples(self, category: str = "") -> List[Dict[str, str]]:
        if not self._root:
            return []
        examples_dir = self._root / "examples"
        if not examples_dir.exists():
            return []
        cat = category.lower().strip()
        scripts: List[Dict[str, str]] = []
        for path in sorted(examples_dir.rglob("*.primal")):
            rel = path.relative_to(self._root).as_posix()
            if cat and cat not in rel.lower():
                continue
            scripts.append(
                {
                    "path": rel,
                    "name": path.stem,
                    "category": path.parent.name,
                }
            )
        return scripts

    def _execute(self, runner, arg: str) -> PrimalLangResult:
        if not self._imports:
            return PrimalLangResult(ok=False, error="PrimalLang interpreter not found")
        run_script_fn, run_string_fn, DataType, *_ = self._imports
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                ctx = runner(arg)
            return PrimalLangResult(
                ok=True,
                stdout=buf.getvalue(),
                context=_serialize_context(ctx, DataType),
            )
        except Exception as e:
            return PrimalLangResult(ok=False, stdout=buf.getvalue(), error=str(e))

    def run_script(self, path: str) -> PrimalLangResult:
        if not self._imports:
            return PrimalLangResult(ok=False, error="PrimalLang interpreter not found")
        run_script_fn, *_ = self._imports
        resolved = Path(path)
        if not resolved.is_absolute() and self._root:
            candidate = self._root / path
            if candidate.exists():
                resolved = candidate
        if not resolved.exists():
            return PrimalLangResult(ok=False, error=f"Script not found: {path}")
        result = self._execute(run_script_fn, str(resolved))
        result.script_path = str(resolved)
        return result

    def run_code(self, code: str) -> PrimalLangResult:
        if not self._imports:
            return PrimalLangResult(ok=False, error="PrimalLang interpreter not found")
        _, run_string_fn, *_ = self._imports
        return self._execute(run_string_fn, code)

    def run_cymatics(self, freq_hz: float = 528.0) -> PrimalLangResult:
        code = f"""
universe AleinCymatics = create()
signal drive = source sin freq={freq_hz} amp=1.0 len=1.0 dt=0.001
node plate   = plate L=0.3 W=0.3 h=0.0073 density=2700 E=7e10 nu=0.33
node f_mn    = eigenfreq plate=plate m=1 n=1
node mode    = chladni plate=plate m=1 n=1
node eta     = modal_response input=drive f_mn=f_mn Q=50 zeta=0.01
node ripple  = ripple input=drive freq={freq_hz} lambda=0.05
print f_mn
print eta
print ripple
"""
        return self.run_code(code.strip())

    def run_quantum_state(self, theta: float = 0.5, phi: float = 0.3) -> PrimalLangResult:
        code = f"""
universe AleinQuantum = create()
node state = quantum_state theta={theta} phi={phi}
print state
"""
        return self.run_code(code.strip())

    def fuse_q_series(self, q_values: List[float], *, dt: float = 3600.0) -> PrimalLangResult:
        """Map Q(t) deviations into a PrimalLang time-series and compute modal response."""
        if not q_values:
            return PrimalLangResult(ok=False, error="Empty Q(t) series")
        q = np.asarray(q_values, dtype=float)
        n = min(len(q), 200)
        q = q[:n]
        t_end = (n - 1) * dt
        mean_q = float(np.mean(q))
        amp = max(float(np.max(np.abs(q))), 1e-6)
        freq = 440.0 + 88.0 * min(mean_q, 1.0)
        code = f"""
universe SRCFusion = create()
signal q_series = source sin freq={freq:.4f} amp={amp:.6f} len={t_end:.4f} dt={dt:.4f}
node plate      = plate L=0.3 W=0.3 h=0.0073 density=2700 E=7e10 nu=0.33
node f_mn       = eigenfreq plate=plate m=1 n=1
node eta        = modal_response input=q_series f_mn=f_mn Q=50 zeta=0.01
node ripple     = ripple input=q_series freq={freq:.4f} lambda=0.05
print q_series
print f_mn
print eta
"""
        result = self.run_code(code.strip())
        if result.ok:
            result.context["src_fusion"] = {
                "q_mean": mean_q,
                "q_n": n,
                "drive_freq_hz": freq,
                "drive_amp": amp,
            }
        return result