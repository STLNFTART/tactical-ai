import numpy as np
import os
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import Aer

# --- GOOGLE DRIVE PATH SETUP ---
# Ensure you have "Shared with Linux" for your Google Drive folder
DRIVE_BASE = "/mnt/chromeos/GoogleDrive/MyDrive"
SAVE_DIR = os.path.join(DRIVE_BASE, "qiskit_insulin_results")

if not os.path.exists(DRIVE_BASE):
    print("WARNING: Google Drive not detected at /mnt/chromeos/GoogleDrive. Saving to local home.")
    SAVE_DIR = os.path.expanduser("~/qiskit_insulin_results")

if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

# --- PHYSICAL CONSTANTS FROM PROOF ---
D_STIFFNESS = 52.37  # N·m
RHO = 2700           # kg/m³
THICKNESS = 0.002    # m
L = 0.3              # Plate dimension (m)
DRIVE_FREQ = 440.0   # Hz (A4)
DAMPING = 0.02       # ζ modal damping

# Plate Eigenfrequencies (m, n, frequency)
MODES = [
    (1, 1, 163.87), (1, 2, 309.54), (2, 1, 309.54), 
    (2, 2, 455.20), (1, 3, 528.04), (3, 1, 528.04)
]

def calculate_modal_amplitude(f_mn):
    """Governing Physics: η_mn(ω) ∝ 1 / sqrt((ω_mn² - ω²)² + (2ζω_mnω)²)"""
    omega = 2 * np.pi * DRIVE_FREQ
    omega_mn = 2 * np.pi * f_mn
    denom = np.sqrt((omega_mn**2 - omega**2)**2 + (2 * DAMPING * omega_mn * omega)**2)
    # Return normalized amplitude for quantum rotation
    return (1e6 / denom) 

# --- QUANTUM CIRCUIT CONSTRUCTION ---
def build_cymatic_circuit():
    num_qubits = len(MODES)
    qr = QuantumRegister(num_qubits, 'mode')
    cr = ClassicalRegister(num_qubits, 'meas')
    qc = QuantumCircuit(qr, cr)

    print(f"\n[PHYSICS] Encoding {num_qubits} vibrational modes into qubits...")
    
    for i, (m, n, f_mn) in enumerate(MODES):
        amp = calculate_modal_amplitude(f_mn)
        # Map physical amplitude to qubit rotation theta
        theta = 2 * np.arcsin(np.clip(amp, 0, 1))
        qc.ry(theta, qr[i])
        
    # Apply coupling based on bending stiffness D
    coupling_strength = (D_STIFFNESS / 1000) * np.pi
    for i in range(num_qubits - 1):
        qc.cp(coupling_strength, qr[i], qr[i+1])

    qc.measure(qr, cr)
    return qc

# --- CHLADNI PATTERN GENERATION ---
def generate_chladni(probabilities):
    res = 200
    x = np.linspace(-L/2, L/2, res)
    y = np.linspace(-L/2, L/2, res)
    X, Y = np.meshgrid(x, y)
    Z = np.zeros_like(X)

    for i, prob in enumerate(probabilities):
        m, n, _ = MODES[i]
        # Kirchhoff-Love mode shape for center-clamped plate
        shape = (np.cos(m * np.pi * X / L) * np.cos(n * np.pi * Y / L) - 
                 np.cos(n * np.pi * X / L) * np.cos(m * np.pi * Y / L))
        Z += prob * shape
    return X, Y, Z

def main():
    qc = build_cymatic_circuit()
    
    # 1. PRINT TO TERMINAL
    print("\n--- QUANTUM CIRCUIT DIAGRAM ---")
    print(qc.draw(output='text'))
    
    # 2. EXECUTE SIMULATION
    backend = Aer.get_backend('qasm_simulator')
    result = backend.run(qc, shots=2048).result()
    counts = result.get_counts()

    # 3. EXTRACT RESULTS
    modal_probs = []
    num_q = len(MODES)
    for i in range(num_q):
        p_1 = sum(count for bitstr, count in counts.items() if bitstr[::-1][i] == '1') / 2048
        modal_probs.append(p_1)

    # 4. VISUALIZE & SAVE
    X, Y, Z = generate_chladni(modal_probs)
    
    plt.figure(figsize=(8, 8))
    plt.contour(X*100, Y*100, Z, levels=[0], colors='black', linewidths=2)
    plt.title(f"Chladni Pattern (Kirchhoff-Love Model)\nDrive: {DRIVE_FREQ}Hz (A4)")
    plt.xlabel("cm")
    plt.ylabel("cm")
    
    plot_path = os.path.join(SAVE_DIR, "chladni_pattern.png")
    plt.savefig(plot_path)
    
    # Save Circuit Text
    with open(os.path.join(SAVE_DIR, "circuit_log.txt"), "w") as f:
        f.write(str(qc.draw(output='text')))

    print(f"\n[SUCCESS]")
    print(f"1. Circuit printed to terminal.")
    print(f"2. Plot saved to: {plot_path}")
    print(f"3. Circuit log saved to: {SAVE_DIR}/circuit_log.txt")

if __name__ == "__main__":
    main()
