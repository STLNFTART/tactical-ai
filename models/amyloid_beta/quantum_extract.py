# Databricks notebook source
import sys, os
sys.path.insert(0, os.getcwd())
import btcbreak, cirq, numpy as np

def get_exact_state(d_val=7093, bit_length=14):
    target_bits = [(d_val >> i) & 1 for i in range(bit_length)][::-1]
    agent = cirq.NamedQubit("Agent")
    mem = [cirq.NamedQubit(f"M_{i}") for i in range(3)]
    c = cirq.Circuit()
    
    # Encode key bits
    for bit in target_bits:
        if bit: c.append(cirq.rz(np.pi)(agent))
        for m in mem:
            c.append(cirq.CNOT(agent, m))
            c.append(cirq.rz(0.12 * np.pi)(m))
            c.append(cirq.CNOT(agent, m))
            
    # Exact density matrix simulation
    sim = cirq.DensityMatrixSimulator()
    result = sim.simulate(c)
    return result.final_density_matrix, target_bits

d = 7093
rho, original = get_exact_state(d)

# Von Neumann Entropy: -Tr(rho * log2(rho))
eigvals = np.linalg.eigvalsh(rho)
non_zero = eigvals[eigvals > 1e-10]
vn_entropy = -np.sum(non_zero * np.log2(non_zero))

print(f"--- EXACT QUANTUM STATE ANALYSIS ---")
print(f"Target d: {d}")
print(f"Von Neumann Entropy: {vn_entropy:.6f} bits")
print(f"Matrix Rank: {len(non_zero)}")
print("--- RAW STATE DATA COMPLETE ---")
