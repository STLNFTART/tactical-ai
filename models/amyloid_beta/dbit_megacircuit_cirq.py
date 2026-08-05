#!/usr/bin/env python3
"""
dbit_megacircuit_cirq.py

A Cirq (Google) implementation of the "dbit network" circuit layout described in:
Dynamic Quantum Bits (dbits) Volume II, Section 4.1.1 Circuit Design:
- 4 computational qubits (Q0..Q3)
- 4 memory qubits (M0..M3)
- 512 logical steps
- Write every 4 steps
- Feedback every 2 steps
- Forget every step
- Cross-coupling every 8 steps
- Fixed entangling rotations + CNOT ladder

NOTE (important): Do NOT name this file "cirq.py" or you will shadow the cirq package.
"""

from __future__ import annotations

import math
import os
from collections import Counter
from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
import cirq


@dataclass(frozen=True)
class DbitParams:
    n_steps: int = 512

    # Paper parameters (Section 4.1.1)
    lam: float = 0.16905      # "forget rate" parameter in the paper narrative
    kappa: float = 1.5        # feedback strength
    gamma: float = 0.008      # explicit damping (forget gate)
    g: float = 0.2            # cross-coupling
    theta_base: float = 3.7699  # entangler angle (rad)

    # Practical scaling knobs (to keep the circuit "coherent" under noise simulation)
    # These do NOT claim to be physically identical to the paper's hybrid expectation-value loop.
    write_scale: float = 0.35
    feedback_scale: float = 0.30
    entangler_scale: float = 0.20
    mem_entangle_scale: float = 0.12
    cross_scale: float = 0.25

    # Noise model strength for "forget": amplitude damping probability per step
    # (gamma in the paper is a decay coefficient; here we map it to a per-step channel parameter)
    amp_damp_p: float = 0.008

    # Sampling
    shots: int = 100_000

    # Reproducibility
    seed: int = 1234


def _rx(theta: float) -> cirq.Gate:
    # cirq.XPowGate exponent t implements exp(-i * pi*t/2 * X) = Rx(pi*t)
    return cirq.XPowGate(exponent=theta / math.pi)


def _ry(theta: float) -> cirq.Gate:
    return cirq.YPowGate(exponent=theta / math.pi)


def _rz(theta: float) -> cirq.Gate:
    return cirq.ZPowGate(exponent=theta / math.pi)


def _crx(control: cirq.Qid, target: cirq.Qid, theta: float) -> cirq.Operation:
    return _rx(theta).on(target).controlled_by(control)


def _cry(control: cirq.Qid, target: cirq.Qid, theta: float) -> cirq.Operation:
    return _ry(theta).on(target).controlled_by(control)


def _crz(control: cirq.Qid, target: cirq.Qid, theta: float) -> cirq.Operation:
    return _rz(theta).on(target).controlled_by(control)


def build_dbit_megacircuit(p: DbitParams) -> Tuple[cirq.Circuit, Tuple[cirq.Qid, ...], Tuple[cirq.Qid, ...]]:
    q = tuple(cirq.LineQubit.range(0, 4))   # Q0..Q3
    m = tuple(cirq.LineQubit.range(4, 8))   # M0..M3

    c = cirq.Circuit()

    def append_new(op_or_ops):
        c.append(op_or_ops, strategy=cirq.InsertStrategy.NEW)

    # --- Init: put compute qubits into a "rich" starting superposition; bias memory slightly.
    for i in range(4):
        append_new(cirq.H(q[i]))
        append_new(_rz((i + 1) * 0.11).on(q[i]))
        append_new(_ry(((-1) ** i) * 0.07).on(m[i]))  # small bias in memory

    # --- Main 512-step evolution loop
    # We implement the gate schedule literally (every step/2/4/8) but use a coherent proxy:
    # - "Write" encodes computational state into memory via controlled rotations (Q -> M)
    # - "Feedback" applies memory-controlled rotations back onto compute (M -> Q)
    # - "Forget" is modeled as amplitude damping on memory qubits each step
    # - "Entangling" uses fixed rotations + CNOT ladder, plus light memory entanglement
    #
    # This yields a deep, structured circuit consistent with the paper's described schedule,
    # while staying executable in Cirq as a single circuit.
    rng = np.random.default_rng(p.seed)

    for t in range(1, p.n_steps + 1):
        # (A) Forget gates every step: Mi <- (1-gamma) Mi
        # Map to amplitude damping channel on memory qubits.
        damp = cirq.amplitude_damp(p.amp_damp_p)
        for i in range(4):
            append_new(damp.on(m[i]))

        # (B) Fixed entangling gates every step: "Fixed theta rotations + CNOT ladder"
        # Compute-layer rotations
        theta_e = p.theta_base * p.entangler_scale
        for i in range(4):
            # Alternate signs to avoid trivial global drift
            sgn = -1.0 if (i % 2) else 1.0
            append_new(_ry(sgn * theta_e).on(q[i]))
            append_new(_rz((i + 1) * 0.03).on(q[i]))

        # CNOT ladder on compute: Q0->Q1->Q2->Q3 then reverse to increase depth
        append_new(cirq.CNOT(q[0], q[1]))
        append_new(cirq.CNOT(q[1], q[2]))
        append_new(cirq.CNOT(q[2], q[3]))
        append_new(cirq.CNOT(q[3], q[2]))
        append_new(cirq.CNOT(q[2], q[1]))
        append_new(cirq.CNOT(q[1], q[0]))

        # Light memory entanglement ladder to keep M-register nontrivial
        theta_m = p.theta_base * p.mem_entangle_scale
        for i in range(4):
            append_new(_ry(((-1) ** (i + 1)) * theta_m).on(m[i]))
        append_new(cirq.CNOT(m[0], m[1]))
        append_new(cirq.CNOT(m[1], m[2]))
        append_new(cirq.CNOT(m[2], m[3]))

        # (C) Feedback every 2 steps: Rotation(Qi, theta = kappa * Mi)
        # Proxy: controlled Rx on Qi, controlled by Mi, with scaled angle.
        if (t % 2) == 0:
            theta_fb = p.kappa * p.feedback_scale
            for i in range(4):
                # add slight per-qubit detuning to prevent symmetry lock
                detune = (i - 1.5) * 0.02
                append_new(_crx(m[i], q[i], theta_fb + detune))
                append_new(_crz(m[i], q[i], 0.5 * (theta_fb + detune)))

        # (D) Write every 4 steps: Mi <- <Z>Qi
        # Proxy: controlled rotations from Qi into Mi (Q -> M).
        if (t % 2) == 0:
            # Use lambda as a write-weight (kernel strength), scaled.
            theta_w = p.lam * 2.0 * math.pi * p.write_scale
            for i in range(4):
                # Encode "Z information" by using CRY + CRZ into memory:
                append_new(_cry(q[i], m[i], theta_w))
                append_new(_crz(q[i], m[i], 0.5 * theta_w))

        # (E) Cross-coupling every 8 steps: CNOT(Q0,Q2), CNOT(Q1,Q3)
        if (t % 8) == 0:
            append_new(cirq.CNOT(q[0], q[2]))
            append_new(cirq.CNOT(q[1], q[3]))

            # Optional coherent "g" cross-coupling between memory and compute to emulate nonlocal history effects
            theta_g = p.g * math.pi * p.cross_scale
            append_new(_crx(q[0], m[2], theta_g))
            append_new(_crx(q[1], m[3], theta_g))
            append_new(_crx(m[2], q[0], theta_g))
            append_new(_crx(m[3], q[1], theta_g))

        # (F) Small randomized single-qubit phase kicks (deterministic via seed) to prevent pathological periodicity
        # Keep them tiny so coherence isn't obliterated.
        for i in range(4):
            phi = (rng.random() - 0.5) * 0.01
            append_new(_rz(phi).on(q[i]))

    # Final measurement in computational basis (paper measures the 4 compute bits at the end)
    append_new(cirq.measure(*q, key="Q"))
    append_new(cirq.measure(*m, key="M"))

    return c, q, m


def shannon_entropy_from_counts(counts: Dict[int, int], n_bits: int) -> float:
    total = sum(counts.values())
    if total == 0:
        return 0.0
    h = 0.0
    for _, c in counts.items():
        p = c / total
        h -= p * math.log(p, 2)
    # n_bits included for reference; not used in formula directly
    return h


def format_bitstring(x: int, n_bits: int) -> str:
    return format(x, f"0{n_bits}b")


def main() -> None:
    if os.path.basename(__file__) == "cirq.py":
        raise SystemExit("Rename this file (it is shadowing the cirq package). Use e.g. dbit_megacircuit_cirq.py")

    p = DbitParams()

    circuit, q, m = build_dbit_megacircuit(p)

    # Depth / size summary
    n_moments = len(circuit)
    # "operations()" returns an iterator across all ops (including channels)
    n_ops = sum(1 for _ in circuit.all_operations())
    print(f"[INFO] Cirq version: {cirq.__version__}")
    print(f"[INFO] Steps: {p.n_steps}  Qubits: {len(q)+len(m)} (Q=4, M=4)")
    print(f"[INFO] Circuit moments: {n_moments}")
    print(f"[INFO] Total operations (incl. channels): {n_ops}")

    # Use DensityMatrixSimulator to support noise channels (amplitude damping)
    sim = cirq.DensityMatrixSimulator(seed=p.seed)

    # Sampling
    print(f"[INFO] Sampling {p.shots} shots...")
    result = sim.run(circuit, repetitions=p.shots)

    # Extract Q measurements. Cirq packs measured bits into columns; easiest is to read the 2D array.
    q_bits = result.measurements["Q"]  # shape: (shots, 4) for Q0..Q3 in the order given
    m_bits = result.measurements["M"]

    # Convert Q bit rows -> integer (Q0 is first column; define bit order Q3Q2Q1Q0 for printing)
    q_counts = Counter()
    for row in q_bits:
        # row is [Q0,Q1,Q2,Q3] booleans/ints
        # Build integer in order Q3Q2Q1Q0 (as in the paper's reporting style)
        b0, b1, b2, b3 = map(int, row)
        x = (b3 << 3) | (b2 << 2) | (b1 << 1) | b0
        q_counts[x] += 1

    # Top outcomes
    top = q_counts.most_common(10)
    print("\n[RESULT] Top Q states (Q3Q2Q1Q0):")
    for x, c in top:
        print(f"  |{format_bitstring(x, 4)}>:  {c:7d}  ({c/p.shots*100:6.2f}%)")

    # Entropy
    hq = shannon_entropy_from_counts(dict(q_counts), n_bits=4)
    print(f"\n[RESULT] Shannon entropy H(Q) = {hq:.6f} bits (max=4.000000 bits)")

    # Optional: simple pairwise correlations on Q bits
    q_arr = q_bits.astype(np.int8)  # shape (shots, 4), values 0/1
    # Map bits to Z eigenvalues (+1 for 0, -1 for 1)
    z = 1 - 2 * q_arr
    # Compute <Zi> and <ZiZj>
    zi = z.mean(axis=0)
    print("\n[RESULT] <Zi> for Q0..Q3 (Z=+1 for |0>, -1 for |1>):")
    for i in range(4):
        print(f"  <Z{i}> = {zi[i]: .6f}")

    print("\n[RESULT] <ZiZj> correlation matrix (Q0..Q3):")
    corr = (z[:, :, None] * z[:, None, :]).mean(axis=0)
    for i in range(4):
        row = " ".join(f"{corr[i,j]: .6f}" for j in range(4))
        print(f"  {row}")


if __name__ == "__main__":
    main()
