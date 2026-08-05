"""Build scholarship portfolio markdown including the full circuit (no truncation)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "models" / "amyloid_beta"


def main() -> None:
    circuit = (PKG / "Amyloid_beta-42_circuit.txt").read_text(encoding="utf-8")
    ham = (PKG / "Amyloid_beta-42_qubit_hamiltonian.txt").read_text(encoding="utf-8")
    sha = hashlib.sha256((PKG / "Amyloid_beta-42_circuit.txt").read_bytes()).hexdigest()
    cjson = json.loads((PKG / "Amyloid_beta-42_circuit.json").read_text(encoding="utf-8"))
    n_moments = len(cjson.get("moments", []))
    n_qubits = cjson.get("n_qubits", 4)

    lines = [
        "# Amyloid beta-42 — Portfolio Exhibit (Scholarship-safe)",
        "",
        "**Author:** Donte Lightfoot",
        "**Purpose:** Reproducible technical exhibit for academic review. Not a product pitch.",
        "",
        "## One-sentence summary",
        "",
        (
            "Open, reproducible **4-qubit / 4-site** Amyloid β-42–labeled quantum "
            "simulation prototype with original circuit, Hamiltonian, statevector, "
            "samples, and SHA-256 integrity checks."
        ),
        "",
        "## What this is",
        "",
        "- Compact quantum simulation package (4 qubits, 4096 shots, 48 Trotter steps, dt = 0.05)",
        "- Original artifacts: statevector, samples, **full circuit** (below), qubit + fermion Hamiltonians",
        "- Verified consistency: sample distribution vs statevector after bit-order reconciliation (TVD ≈ 0.0288)",
        "- Spectrum (from package analysis): eig_min ≈ −2.1907, eig_max ≈ 1.0606, state energy ≈ −0.2208",
        "",
        "## What this is not (claim boundary)",
        "",
        "- Not a full biological Amyloid beta-42 molecular model",
        "- Not clinical evidence, medical advice, diagnosis, or treatment guidance",
        "- Not a claim of peer review completion, IP ownership proof, or commercial valuation",
        "- Not a large language model or fine-tuned Gemini download",
        "",
        "## Why include this in an application",
        "",
        (
            "It shows completed technical work that can be **inspected and re-run**: "
            "hashes match, metrics are reported, limits are stated. That is the standard "
            "I am aiming for as I seek serious research training and a better path for my family."
        ),
        "",
        "## How to run",
        "",
        "```python",
        "from symbolic_recursion.models.amyloid_beta import (",
        "    AmyloidBeta42Model,",
        "    verify_package_integrity,",
        "    load_full_circuit,",
        ")",
        'assert verify_package_integrity()["all_core_match"] is True',
        "print(AmyloidBeta42Model().run(use_package=True))",
        "print(load_full_circuit())  # full circuit text, not truncated",
        "```",
        "",
        "Package path: `models/amyloid_beta/`",
        "",
        "## Circuit metadata",
        "",
        "| Field | Value |",
        "|-------|-------|",
        "| File | `Amyloid_beta-42_circuit.txt` |",
        "| Also | `Amyloid_beta-42_circuit.json` (structured) |",
        f"| SHA-256 | `{sha}` |",
        "| Size | 70018 bytes |",
        f"| n_qubits | {n_qubits} |",
        f"| Moments | {n_moments} |",
        "| Gate counts (from analysis) | Rz 336, CNOT 288, H 196, Rx 192, Measurement 1 |",
        "",
        "## Qubit Hamiltonian (full)",
        "",
        "```",
        ham.strip(),
        "```",
        "",
        "## Full quantum circuit (complete dump — not truncated)",
        "",
        (
            "The diagram below is the **entire** original circuit text file, "
            "byte-identical to the peer-review package artifact (SHA-256 above)."
        ),
        "",
        "```",
        circuit.rstrip(),
        "```",
        "",
        "## Related review assets",
        "",
        "- Evidence PDF: `Amyloid_beta42_full_spectrum_evidence_analysis.pdf`",
        "- Dashboard: `Amyloid_beta42_full_spectrum_dashboard.html`",
        "- Statevector: `Amyloid_beta-42_statevector.npy`",
        "- Samples: `Amyloid_beta-42_samples.csv`",
        "- Analysis: `full_spectrum_analysis/`",
        "- Standalone full circuit file: `Amyloid_beta-42_circuit.txt`",
        "",
        "## Contact framing (optional)",
        "",
        (
            "Seeking constructive technical feedback and opportunities for formal "
            "research training. Happy to walk through methods, limits, and next experiments."
        ),
        "",
    ]

    out = PKG / "SCHOLARSHIP_PORTFOLIO.md"
    text = "\n".join(lines)
    out.write_text(text, encoding="utf-8")
    if circuit.rstrip() not in text:
        raise SystemExit("full circuit not embedded")
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    print(f"circuit_sha256={sha}")
    print(f"moments={n_moments}")


if __name__ == "__main__":
    main()
