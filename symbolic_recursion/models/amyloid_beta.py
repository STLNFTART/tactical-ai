"""
Amyloid beta-42 quantum prototype — 4-qubit truncated model.

Full peer-review package:
  models/amyloid_beta/  (from Amyloid_beta42_full_spectrum_peer_review_package)

Includes:
  - Original statevector.npy, samples.csv, circuit, Hamiltonians
  - Full circuit embedded in the model (amyloid_beta_circuit_data.FULL_CIRCUIT)
  - Full-spectrum analysis charts/tables
  - SHA-256 integrity checks against source_file_hash_manifest.csv

NOT a full biological Aβ42 molecular simulation.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

from ..kernel import MU_DEFAULT
from .amyloid_beta_circuit_data import (
    CIRCUIT_BYTES,
    CIRCUIT_JSON_TEXT,
    CIRCUIT_MOMENTS,
    CIRCUIT_N_QUBITS,
    CIRCUIT_SHA256,
    FULL_CIRCUIT,
)

PACKAGE_DIR = Path(__file__).resolve().parents[2] / "models" / "amyloid_beta"

# Full circuit is part of the model module (not a truncated preview).
EMBEDDED_FULL_CIRCUIT = FULL_CIRCUIT
EMBEDDED_CIRCUIT_SHA256 = CIRCUIT_SHA256
EMBEDDED_CIRCUIT_MOMENTS = CIRCUIT_MOMENTS
MANIFEST_PATH = (
    PACKAGE_DIR / "full_spectrum_analysis" / "tables" / "source_file_hash_manifest.csv"
)
ANALYSIS_SUMMARY_PATH = PACKAGE_DIR / "full_spectrum_analysis" / "analysis_summary.json"

# Compact coefficients (high precision from qubit Hamiltonian text)
HAMILTONIAN_TERMS = [
    ("I", -0.5271230478827224),
    ("X0X1", 0.3034241609689804),
    ("Y0Y1", 0.3034241609689804),
    ("Z0", 0.1521657028082849),
    ("Z0Z1", 0.03792802012112255),
    ("Z1", 0.3620823582560146),
    ("Z2", 0.4792159460674378),
    ("Z3", -0.5042689793701375),
]

PAULI_I = np.array([[1, 0], [0, 1]], dtype=complex)
PAULI_X = np.array([[0, 1], [1, 0]], dtype=complex)
PAULI_Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
PAULI_Z = np.array([[1, 0], [0, -1]], dtype=complex)

CORE_ARTIFACTS = [
    "Amyloid_beta-42_summary.json",
    "Amyloid_beta-42_statevector.npy",
    "Amyloid_beta-42_samples.csv",
    "Amyloid_beta-42_sim_expectations.csv",
    "Amyloid_beta-42_circuit.txt",
    "Amyloid_beta-42_circuit.json",
    "Amyloid_beta-42_qubit_hamiltonian.txt",
    "Amyloid_beta-42_fermion_hamiltonian.txt",
    "Amyloid_beta-42_amino_features.csv",
    "Amyloid_beta-42_notes.txt",
]


def _kron_n(ops: List[np.ndarray]) -> np.ndarray:
    out = ops[0]
    for op in ops[1:]:
        out = np.kron(out, op)
    return out


def _pauli_string(n: int, mapping: Dict[int, np.ndarray]) -> np.ndarray:
    ops = [PAULI_I] * n
    for i, p in mapping.items():
        ops[i] = p
    return _kron_n(ops)


def build_hamiltonian(n_qubits: int = 4) -> np.ndarray:
    """Build 16x16 complex Hamiltonian for Aβ42 4-qubit prototype."""
    dim = 2**n_qubits
    H = np.zeros((dim, dim), dtype=complex)
    for term, c in HAMILTONIAN_TERMS:
        if term == "I":
            H += c * np.eye(dim, dtype=complex)
        elif term == "X0X1":
            H += c * _pauli_string(n_qubits, {0: PAULI_X, 1: PAULI_X})
        elif term == "Y0Y1":
            H += c * _pauli_string(n_qubits, {0: PAULI_Y, 1: PAULI_Y})
        elif term == "Z0":
            H += c * _pauli_string(n_qubits, {0: PAULI_Z})
        elif term == "Z0Z1":
            H += c * _pauli_string(n_qubits, {0: PAULI_Z, 1: PAULI_Z})
        elif term == "Z1":
            H += c * _pauli_string(n_qubits, {1: PAULI_Z})
        elif term == "Z2":
            H += c * _pauli_string(n_qubits, {2: PAULI_Z})
        elif term == "Z3":
            H += c * _pauli_string(n_qubits, {3: PAULI_Z})
    return H


def parse_qubit_hamiltonian_file(path: Optional[Path] = None) -> List[Dict[str, Any]]:
    path = path or (PACKAGE_DIR / "Amyloid_beta-42_qubit_hamiltonian.txt")
    if not path.exists():
        return [{"term": t, "c": c} for t, c in HAMILTONIAN_TERMS]
    text = path.read_text(encoding="utf-8")
    terms: List[Dict[str, Any]] = []
    for part in re.split(r"\s*\+\s*", text.strip()):
        m = re.match(r"\(([^)]+)\)\s*\[([^\]]*)\]", part.strip())
        if not m:
            continue
        coef = complex(m.group(1).replace(" ", ""))
        ops = m.group(2).strip()
        label = "I" if not ops else ops.replace(" ", "")
        terms.append({"term": label, "c": float(coef.real)})
    return terms or [{"term": t, "c": c} for t, c in HAMILTONIAN_TERMS]


def load_statevector(path: Optional[Path] = None) -> np.ndarray:
    path = path or (PACKAGE_DIR / "Amyloid_beta-42_statevector.npy")
    if not path.exists():
        raise FileNotFoundError(f"statevector missing: {path}")
    psi = np.load(path)
    psi = np.asarray(psi, dtype=complex).reshape(-1)
    nrm = np.linalg.norm(psi)
    if nrm > 0:
        psi = psi / nrm
    return psi


def load_samples(path: Optional[Path] = None) -> List[int]:
    path = path or (PACKAGE_DIR / "Amyloid_beta-42_samples.csv")
    if not path.exists():
        raise FileNotFoundError(f"samples missing: {path}")
    out: List[int] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        key = None
        for row in reader:
            if key is None:
                for cand in (
                    "BITSTRING_INT_LITTLE_ENDIAN",
                    "bitstring_int",
                    "state",
                    "outcome",
                ):
                    if cand in row:
                        key = cand
                        break
                if key is None:
                    # fallback: second column
                    key = list(row.keys())[1]
            out.append(int(row[key]))
    return out


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_package_integrity() -> Dict[str, Any]:
    """Verify core artifacts against peer-review SHA-256 manifest."""
    expected: Dict[str, str] = {}
    if MANIFEST_PATH.exists():
        with MANIFEST_PATH.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                expected[row["filename"]] = row["sha256"].lower()

    results = []
    matched = 0
    checked = 0
    for name in CORE_ARTIFACTS:
        path = PACKAGE_DIR / name
        entry: Dict[str, Any] = {"file": name, "present": path.exists()}
        if not path.exists():
            entry["status"] = "MISSING"
            results.append(entry)
            continue
        digest = _sha256_file(path)
        entry["sha256"] = digest
        exp = expected.get(name)
        if exp:
            checked += 1
            ok = digest == exp
            entry["expected"] = exp
            entry["status"] = "MATCH" if ok else "MISMATCH"
            if ok:
                matched += 1
        else:
            entry["status"] = "PRESENT_NO_MANIFEST"
        results.append(entry)

    return {
        "manifest": str(MANIFEST_PATH) if MANIFEST_PATH.exists() else None,
        "checked": checked,
        "matched": matched,
        "all_core_match": checked > 0 and matched == checked,
        "results": results,
    }


def load_package_summary() -> Dict[str, Any]:
    p = PACKAGE_DIR / "Amyloid_beta-42_summary.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"error": "summary missing", "path": str(p)}


def load_full_circuit() -> str:
    """Return the complete original circuit diagram text (not truncated).

    Prefer the circuit embedded in the model module so the model is self-contained.
    Falls back to the package file if present and hashes match.
    """
    path = PACKAGE_DIR / "Amyloid_beta-42_circuit.txt"
    if path.exists():
        on_disk = path.read_text(encoding="utf-8")
        if hashlib.sha256(path.read_bytes()).hexdigest() == CIRCUIT_SHA256:
            return on_disk
    return FULL_CIRCUIT


def load_circuit_json() -> Dict[str, Any]:
    """Return structured circuit JSON (moments / qubits)."""
    path = PACKAGE_DIR / "Amyloid_beta-42_circuit.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return json.loads(CIRCUIT_JSON_TEXT)


def circuit_metadata() -> Dict[str, Any]:
    text = load_full_circuit()
    data = text.encode("utf-8")
    meta: Dict[str, Any] = {
        "embedded_in_model": True,
        "path": str(PACKAGE_DIR / "Amyloid_beta-42_circuit.txt"),
        "present": True,
        "json_path": str(PACKAGE_DIR / "Amyloid_beta-42_circuit.json"),
        "bytes": len(data),
        "chars": len(text),
        "lines": text.count("\n") + (0 if text.endswith("\n") else 1),
        "sha256": hashlib.sha256(data).hexdigest(),
        "embedded_sha256": CIRCUIT_SHA256,
        "embedded_bytes": CIRCUIT_BYTES,
        "n_qubits": CIRCUIT_N_QUBITS,
        "moments": CIRCUIT_MOMENTS,
    }
    try:
        cj = load_circuit_json()
        meta["n_qubits"] = cj.get("n_qubits", CIRCUIT_N_QUBITS)
        meta["moments"] = len(cj.get("moments") or []) or CIRCUIT_MOMENTS
        meta["qubits"] = cj.get("qubits")
    except Exception:
        pass
    return meta


def load_analysis_summary() -> Dict[str, Any]:
    if ANALYSIS_SUMMARY_PATH.exists():
        return json.loads(ANALYSIS_SUMMARY_PATH.read_text(encoding="utf-8"))
    return {}


def package_inventory() -> Dict[str, Any]:
    files = []
    if PACKAGE_DIR.exists():
        for f in sorted(PACKAGE_DIR.iterdir()):
            if f.is_file():
                files.append({"name": f.name, "bytes": f.stat().st_size})
    analysis_n = 0
    charts_n = 0
    tables_n = 0
    images_n = 0
    analysis_dir = PACKAGE_DIR / "full_spectrum_analysis"
    if analysis_dir.exists():
        analysis_n = sum(1 for _ in analysis_dir.rglob("*") if _.is_file())
        charts_n = sum(1 for _ in (analysis_dir / "charts").glob("*") if _.is_file()) if (analysis_dir / "charts").exists() else 0
        tables_n = sum(1 for _ in (analysis_dir / "tables").glob("*") if _.is_file()) if (analysis_dir / "tables").exists() else 0
    if (PACKAGE_DIR / "source_images").exists():
        images_n = sum(1 for _ in (PACKAGE_DIR / "source_images").iterdir() if _.is_file())

    integrity = verify_package_integrity()
    return {
        "dir": str(PACKAGE_DIR),
        "files": files,
        "n_files_root": len(files),
        "full_spectrum_analysis_files": analysis_n,
        "charts": charts_n,
        "tables": tables_n,
        "source_images": images_n,
        "peer_review_dashboard": (PACKAGE_DIR / "Amyloid_beta42_full_spectrum_dashboard.html").exists(),
        "peer_review_pdf": (PACKAGE_DIR / "Amyloid_beta42_full_spectrum_evidence_analysis.pdf").exists(),
        "circuit": circuit_metadata(),
        "integrity": {
            "checked": integrity["checked"],
            "matched": integrity["matched"],
            "all_core_match": integrity["all_core_match"],
        },
        "summary": load_package_summary(),
        "analysis_summary": load_analysis_summary(),
    }


def reverse_bit_order(state_int: int, n_qubits: int = 4) -> int:
    """Map little-endian sample index to statevector basis (bit reverse)."""
    bits = format(state_int, f"0{n_qubits}b")
    return int(bits[::-1], 2)


@dataclass
class AmyloidBeta42Model:
    """Runnable Amyloid β-42 4-qubit prototype with original package artifacts.

    The full circuit dump is part of this model object (self.full_circuit),
    embedded from the peer-review package (674 moments, SHA-256 verified).
    """

    n_qubits: int = 4
    dt: float = 0.05
    trotter_steps: int = 48
    shots: int = 4096
    mu: float = MU_DEFAULT
    # Full circuit is always on the model (not a preview / not truncated).
    full_circuit: str = field(default_factory=lambda: FULL_CIRCUIT)
    circuit_sha256: str = CIRCUIT_SHA256
    circuit_moments: int = CIRCUIT_MOMENTS

    def __post_init__(self) -> None:
        self.H = build_hamiltonian(self.n_qubits)
        self.evals, self.evecs = np.linalg.eigh(self.H)
        # Ensure instance always carries the complete embedded circuit.
        if not self.full_circuit or len(self.full_circuit) < 1000:
            self.full_circuit = FULL_CIRCUIT
        self.circuit_json: Dict[str, Any] = load_circuit_json()
        self.circuit_meta: Dict[str, Any] = circuit_metadata()

    def spectrum(self) -> Dict[str, float]:
        e = np.real(self.evals)
        return {
            "min": float(e.min()),
            "max": float(e.max()),
            "mean": float(e.mean()),
            "ground": float(e.min()),
        }

    def evolve_state(self, psi0: Optional[np.ndarray] = None, steps: Optional[int] = None) -> np.ndarray:
        """Evolve |ψ⟩ under H with exact unitary e^{-i H t} in energy basis."""
        dim = 2**self.n_qubits
        if psi0 is None:
            psi0 = np.ones(dim, dtype=complex) / math.sqrt(dim)
        psi = psi0.astype(complex)
        n = steps if steps is not None else self.trotter_steps
        t = n * self.dt
        phases = np.exp(-1j * self.evals * t)
        coeffs = self.evecs.conj().T @ psi
        psi_t = self.evecs @ (phases * coeffs)
        return psi_t / (np.linalg.norm(psi_t) + 1e-18)

    def measure(self, psi: np.ndarray, shots: Optional[int] = None, seed: int = 42) -> Dict[str, Any]:
        probs = np.abs(psi) ** 2
        probs = probs / probs.sum()
        rng = np.random.default_rng(seed)
        n = shots or self.shots
        outcomes = rng.choice(len(probs), size=n, p=np.real(probs))
        counts = np.bincount(outcomes, minlength=len(probs))
        z_exp = []
        for q in range(self.n_qubits):
            Zq = _pauli_string(self.n_qubits, {q: PAULI_Z})
            z_exp.append(float(np.real(np.vdot(psi, Zq @ psi))))
        energy = float(np.real(np.vdot(psi, self.H @ psi)))
        entropy = float(-np.sum(probs * np.log2(probs + 1e-18)))
        return {
            "shots": n,
            "counts": counts.tolist(),
            "probs": probs.tolist(),
            "z_expectations": z_exp,
            "energy": energy,
            "entropy_bits": entropy,
            "norm": float(np.linalg.norm(psi)),
        }

    def tvd(self, counts: List[int], probs: List[float]) -> float:
        shots = sum(counts) or 1
        obs = np.array(counts, dtype=float) / shots
        exp = np.array(probs, dtype=float)
        return float(0.5 * np.sum(np.abs(obs - exp)))

    def _top_states(self, counts: List[int], k: int) -> List[Dict[str, Any]]:
        idx = np.argsort(counts)[::-1][:k]
        total = sum(counts) or 1
        out = []
        for i in idx:
            out.append(
                {
                    "state_int": int(i),
                    "bitstring": format(int(i), f"0{self.n_qubits}b"),
                    "count": int(counts[i]),
                    "prob": float(counts[i] / total),
                }
            )
        return out

    def _bit_reverse_statevector(self, psi: np.ndarray) -> np.ndarray:
        """Map package statevector endianness onto Hamiltonian / Z-label basis."""
        out = np.zeros_like(psi)
        for i in range(len(psi)):
            out[reverse_bit_order(i, self.n_qubits)] = psi[i]
        return out

    def run_from_package(self) -> Dict[str, Any]:
        """Load original statevector + samples; compute energy, TVD, integrity."""
        integrity = verify_package_integrity()
        psi_pkg = load_statevector()
        # Package analysis: Hamiltonian / Z labels use bit-reversed basis vs raw npy
        psi = self._bit_reverse_statevector(psi_pkg)
        samples = load_samples()
        dim = 2**self.n_qubits
        counts_le = np.bincount(samples, minlength=dim).tolist()
        # Samples are little-endian ints; after bit reverse they match |psi_pkg|²
        samples_rev = [reverse_bit_order(s, self.n_qubits) for s in samples]
        counts_rev = np.bincount(samples_rev, minlength=dim).tolist()
        probs_pkg = (np.abs(psi_pkg) ** 2).real
        probs_pkg = probs_pkg / probs_pkg.sum()
        tvd_raw = self.tvd(counts_le, probs_pkg.tolist())
        tvd_bitrev = self.tvd(counts_rev, probs_pkg.tolist())
        energy = float(np.real(np.vdot(psi, self.H @ psi)))
        entropy = float(-np.sum(probs_pkg * np.log2(probs_pkg + 1e-18)))
        z_exp = []
        for q in range(self.n_qubits):
            Zq = _pauli_string(self.n_qubits, {q: PAULI_Z})
            z_exp.append(float(np.real(np.vdot(psi, Zq @ psi))))
        spec = self.spectrum()
        summary = load_package_summary()
        analysis = load_analysis_summary()
        expected_energy = (
            analysis.get("spectrum_analysis", {}).get("state_energy_expectation")
        )
        expected_tvd = (
            analysis.get("sampling_consistency_after_bit_reversal", {}).get(
                "total_variation_distance"
            )
        )
        return {
            "model": "Amyloid beta-42",
            "mode": "package_artifacts",
            "n_qubits": self.n_qubits,
            "trotter_steps": summary.get("trotter_steps", self.trotter_steps),
            "dt": summary.get("dt", self.dt),
            "mu": self.mu,
            "spectrum": spec,
            "package_spectrum": summary.get("spectrum"),
            "state_energy": energy,
            "expected_state_energy": expected_energy,
            "energy_match": (
                abs(energy - float(expected_energy)) < 1e-6
                if expected_energy is not None
                else None
            ),
            "ground_gap_from_state": energy - spec["ground"],
            "entropy_bits": entropy,
            "norm": float(np.linalg.norm(psi)),
            "z_expectations": z_exp,
            "endian_note": (
                "Energy/Z use bit-reversed statevector so labels match "
                "Amyloid_beta-42_sim_expectations.csv and analysis_summary.json. "
                "TVD compares samples after bit-order reversal to raw npy probabilities."
            ),
            "shots": len(samples),
            "tvd_samples_vs_statevector_raw": tvd_raw,
            "tvd_samples_vs_statevector_bit_reversed": tvd_bitrev,
            "expected_tvd_bit_reversed": expected_tvd,
            "tvd_match": (
                abs(tvd_bitrev - float(expected_tvd)) < 1e-9
                if expected_tvd is not None
                else None
            ),
            "top_states_package_samples_le": self._top_states(counts_le, 8),
            "top_states_bit_reversed": self._top_states(counts_rev, 8),
            "integrity": integrity,
            "hamiltonian_terms": parse_qubit_hamiltonian_file(),
            "claim_boundary": (
                "4-site truncated Aβ42-labeled prototype from peer-review package. "
                "Not a full biological/clinical model. Not ground-state solver. "
                "Document endian/qubit-label convention before interpretation."
            ),
            "package_dir": str(PACKAGE_DIR),
            "circuit": self.circuit_meta,
            "full_circuit": self.full_circuit,
            "circuit_sha256": self.circuit_sha256,
            "circuit_moments": self.circuit_moments,
            "circuit_embedded_in_model": True,
            "artifacts": {
                "statevector": str(PACKAGE_DIR / "Amyloid_beta-42_statevector.npy"),
                "samples": str(PACKAGE_DIR / "Amyloid_beta-42_samples.csv"),
                "circuit": str(PACKAGE_DIR / "Amyloid_beta-42_circuit.txt"),
                "circuit_json": str(PACKAGE_DIR / "Amyloid_beta-42_circuit.json"),
                "circuit_embedded_module": "symbolic_recursion.models.amyloid_beta_circuit_data",
                "portfolio": str(PACKAGE_DIR / "SCHOLARSHIP_PORTFOLIO.md"),
                "dashboard": str(PACKAGE_DIR / "Amyloid_beta42_full_spectrum_dashboard.html"),
                "pdf": str(PACKAGE_DIR / "Amyloid_beta42_full_spectrum_evidence_analysis.pdf"),
            },
            "status": (
                "OK"
                if integrity.get("all_core_match")
                and (expected_energy is None or abs(energy - float(expected_energy)) < 1e-5)
                and tvd_bitrev < 0.05
                else "CHECK"
            ),
        }

    def run(self, *, seed: int = 42, use_package: bool = True) -> Dict[str, Any]:
        """Default: package mode when artifacts present; else synthetic evolve."""
        sv = PACKAGE_DIR / "Amyloid_beta-42_statevector.npy"
        samples = PACKAGE_DIR / "Amyloid_beta-42_samples.csv"
        if use_package and sv.exists() and samples.exists():
            return self.run_from_package()

        psi = self.evolve_state()
        meas = self.measure(psi, seed=seed)
        spec = self.spectrum()
        tvd = self.tvd(meas["counts"], meas["probs"])
        return {
            "model": "Amyloid beta-42",
            "mode": "synthetic_evolve",
            "n_qubits": self.n_qubits,
            "trotter_steps": self.trotter_steps,
            "dt": self.dt,
            "mu": self.mu,
            "spectrum": spec,
            "state_energy": meas["energy"],
            "ground_gap_from_state": meas["energy"] - spec["ground"],
            "entropy_bits": meas["entropy_bits"],
            "norm": meas["norm"],
            "z_expectations": meas["z_expectations"],
            "tvd_samples_vs_statevector": tvd,
            "shots": meas["shots"],
            "top_states": self._top_states(meas["counts"], 8),
            "claim_boundary": (
                "4-site truncated Aβ42-labeled prototype. "
                "Not a full biological/clinical model. Not ground-state solver."
            ),
            "package_dir": str(PACKAGE_DIR),
            "hamiltonian_terms": [{"term": t, "c": c} for t, c in HAMILTONIAN_TERMS],
            "circuit": self.circuit_meta,
            "full_circuit": self.full_circuit,
            "circuit_sha256": self.circuit_sha256,
            "circuit_moments": self.circuit_moments,
            "circuit_embedded_in_model": True,
            "status": "OK" if meas["norm"] > 0.99 and tvd < 0.15 else "CHECK",
        }
