# Databricks notebook source
#!/usr/bin/env python3
import cirq
import numpy as np

class RPOGate(cirq.Gate):
    """
    Recursive Planck Operator (demo gate):
    parameterized by memory_depth_factor in [0,1].

    This is a single-qubit unitary that:
      - applies a depth-scaled phase rotation (Planck-ish "action" kick)
      - plus a small depth-scaled mixing rotation (so it’s not just a global phase)
    """
    def __init__(self, memory_depth_factor: float):
        self.d = float(memory_depth_factor)

    def _num_qubits_(self) -> int:
        return 1

    def _unitary_(self) -> np.ndarray:
        # Depth-scaled angles (pick stable, nontrivial values)
        d = self.d
        a = np.pi * (0.60 * d)     # phase kick
        b = np.pi * (0.25 * d)     # mixing kick

        # U = Rz(a) Rx(b) Rz(a/3)
        Rz1 = np.array([[np.exp(-1j*a/2), 0],
                        [0, np.exp(1j*a/2)]], dtype=complex)
        Rx  = np.array([[np.cos(b/2), -1j*np.sin(b/2)],
                        [-1j*np.sin(b/2), np.cos(b/2)]], dtype=complex)
        Rz2 = np.array([[np.exp(-1j*(a/3)/2), 0],
                        [0, np.exp(1j*(a/3)/2)]], dtype=complex)
        return Rz1 @ Rx @ Rz2

    def _circuit_diagram_info_(self, args):
        return f"RPO(d={self.d:.2f})"

def build_rpo_demo(T=6, strong=0.90, weak=0.20, seed=7):
    q0 = cirq.LineQubit(0)  # agent
    q1 = cirq.LineQubit(1)  # memory

    rng = np.random.default_rng(seed)
    circuit = cirq.Circuit()

    # Put agent into superposition
    circuit.append(cirq.H(q0))

    # Optionally “stimulate” agent each step so branches differ across time
    for t in range(T):
        # Small random wobble on agent to create varied control history (still unitary)
        circuit.append(cirq.ry(0.20 * float(rng.normal())).on(q0))

        # If q0==1 -> apply strong RPO on memory
        circuit.append(RPOGate(strong).on(q1).controlled_by(q0))

        # If q0==0 -> apply weak RPO on memory
        circuit.append(cirq.X(q0))
        circuit.append(RPOGate(weak).on(q1).controlled_by(q0))
        circuit.append(cirq.X(q0))

    circuit.append(cirq.measure(q0, key="agent"))
    circuit.append(cirq.measure(q1, key="mem"))
    return circuit

def main():
    circuit = build_rpo_demo(T=8, strong=0.90, weak=0.20, seed=7)
    print("=== CIRCUIT (truncated) ===")
    print(circuit[:40])
    print("\nTotal moments:", len(circuit))

    sim = cirq.Simulator()
    result = sim.run(circuit, repetitions=5000)

    agent = result.measurements["agent"].astype(np.uint8).reshape(-1)
    mem   = result.measurements["mem"].astype(np.uint8).reshape(-1)

    print("\n=== RESULTS ===")
    print("P(agent=1):", round(agent.mean(), 4))
    print("P(mem=1):  ", round(mem.mean(), 4))

    # Conditional readout (shows state-dependent memory action)
    if agent.sum() > 0:
        print("P(mem=1 | agent=1):", round(mem[agent==1].mean(), 4))
    if (agent==0).sum() > 0:
        print("P(mem=1 | agent=0):", round(mem[agent==0].mean(), 4))

if __name__ == "__main__":
    main()
