import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# System Parameters
freq = 1120.8
qubits = 5

# Initialize Circuit
qc = QuantumCircuit(qubits)

# Apply Hadamard Gates (Superposition)
for i in range(qubits):
    qc.h(i)

# Apply Phase Rotations based on Cymatic Frequency
theta = 2 * np.pi * freq / 100.0
for i in range(qubits):
    qc.rz(theta, i)

# Entanglement Layer (Cymatic Coupling)
for i in range(qubits - 1):
    qc.cx(i, i+1)
qc.cx(qubits-1, 0)  # Periodic boundary

# Measurement
qc.measure_all()

# PRINT ENTIRE CIRCUIT DIAGRAM (UNTRUNCATED)
print("
--- FULL UNTRUNCATED CIRCUIT DIAGRAM ---")
print(qc.draw(output='text', idle_wires=True, fold=-1))
print("----------------------------------------
")

# Simulation
simulator = AerSimulator()
compiled_circuit = transpile(qc, simulator)
job = simulator.run(compiled_circuit, shots=1024)
result = job.result()
counts = result.get_counts()

print(f"Frequency {freq}Hz Simulation Complete")
print(counts)
