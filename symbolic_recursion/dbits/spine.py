"""DBITS spine nodes from PIQB ontology export (dbits_spine.csv)."""

from __future__ import annotations

from typing import Any, Dict, List

from .core import D0, MU

SPINE_NODES: List[Dict[str, Any]] = [
    {"id": "dbit-def-canonical", "layer": 0, "name": "Canonical dbit definition", "role": "theory",
     "note": "H_Q × M(t) history-dependent CPTP map F(ρ,M,H); Vol I", "operator": "op-planck-memory"},
    {"id": "dbit-hilbert-HQ", "layer": 1, "name": "Primary two-level Hilbert space H_Q", "role": "theory",
     "note": "H_Q ≅ ℂ² primary carrier", "operator": "op-schrodinger-memory"},
    {"id": "dbit-memory-M", "layer": 2, "name": "Coupled memory state M(t)", "role": "theory",
     "note": "quantum/classical/hybrid memory", "operator": "op-schrodinger-memory"},
    {"id": "dbit-history-H", "layer": 3, "name": "History functional H(t)", "role": "theory",
     "note": "encodes past states for non-Markovian evolution", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-00", "layer": 10, "name": "Identity-Memory", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-01", "layer": 11, "name": "Prepare-Memory", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-02", "layer": 12, "name": "Forget-Gate", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-03", "layer": 13, "name": "Feedback-Stabilize", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-04", "layer": 14, "name": "NonMarkov-Evolve", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-05", "layer": 15, "name": "Memory-Read", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-06", "layer": 16, "name": "Memory-Write", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-07", "layer": 17, "name": "Entangle-Memory", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-08", "layer": 18, "name": "Decay-Bounded", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-gate-09", "layer": 19, "name": "Lyapunov-Reset", "role": "gate_family", "operator": "op-heisenberg-bound"},
    {"id": "dbit-hw-energy", "layer": 20, "name": "Energy Domain (vanadium electrochemical)", "role": "hardware",
     "operator": "op-fermi-channel"},
    {"id": "dbit-hw-wpt", "layer": 21, "name": "Wireless Power Transfer", "role": "hardware", "operator": "op-fermi-channel"},
    {"id": "dbit-hw-quantum", "layer": 22, "name": "Quantum Processing (SiC color centers)", "role": "hardware",
     "operator": "op-dirac-recursive"},
    {"id": "dbit-hw-memory-kernel", "layer": 23, "name": "Quantum Memory Kernel (λ=μ)", "role": "hardware",
     "operator": "op-planck-memory"},
    {"id": "dbit-ctrl-quantum-pins", "layer": 30, "name": "Quantum control I/O (40 pins)", "role": "controller_interface",
     "operator": "op-heisenberg-bound"},
    {"id": "dbit-ctrl-gate", "layer": 31, "name": "Quantum Controller Gate", "role": "controller_gate",
     "operator": "op-heisenberg-bound"},
    {"id": "dbit-val-0", "layer": 40, "name": "Validation dbit 0 (512-step)", "role": "validation",
     "note": "λ_eff≈0.162 dev%≈4.0", "operator": "op-planck-memory"},
    {"id": "dbit-val-1", "layer": 41, "name": "Validation dbit 1 (512-step)", "role": "validation",
     "note": "λ_eff≈0.174 dev%≈3.0", "operator": "op-planck-memory"},
    {"id": "dbit-val-2", "layer": 42, "name": "Validation dbit 2 (512-step)", "role": "validation",
     "note": "λ_eff≈0.158 dev%≈6.0", "operator": "op-planck-memory"},
    {"id": "dbit-val-3", "layer": 43, "name": "Validation dbit 3 (512-step)", "role": "validation",
     "note": "λ_eff≈0.170 dev%≈0.6", "operator": "op-planck-memory"},
]


def list_spine() -> List[Dict[str, Any]]:
    return list(SPINE_NODES)


def spine_summary() -> Dict[str, Any]:
    by_role: Dict[str, int] = {}
    for n in SPINE_NODES:
        by_role[n["role"]] = by_role.get(n["role"], 0) + 1
    return {
        "spine_id": "piqb-dbits-spine-v2",
        "paper": "Dynamic Quantum Bits (dbits) — Donte Lightfoot 2025",
        "mu": MU,
        "D0": D0,
        "nodes": len(SPINE_NODES),
        "by_role": by_role,
        "operators": sorted({n["operator"] for n in SPINE_NODES}),
        "claim_boundary": (
            "Validates engineered non-Markovian memory + Lyapunov control. "
            "Does NOT claim new fundamental physics or QM violations."
        ),
    }
