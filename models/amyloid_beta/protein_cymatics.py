#!/usr/bin/env python3
"""
Protein Cymatics Quantum Circuit
Frameworks: Google Cirq & OpenFermion
Environment: Crostini (ChromeOS Linux)
"""

import sys
import subprocess
import os
import json
import numpy as np

# --- 1. DEPENDENCY CHECK & INSTALLATION ---
def install(package):
    print(f"Installing {package}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

try:
    import cirq
except ImportError:
    install("cirq")
    import cirq

try:
    import openfermion
except ImportError:
    install("openfermion")
    import openfermion

from openfermion import QubitOperator

# --- 2. CONFIGURATION & CONSTANTS ---
LIGHTFOOT_CONSTANT = 0.16905
N_QUBITS = 20
N_LAYERS = 2500
ALPHA = 0.5
LAYER_STEP = 10  # Step size to generate layers to keep circuit manageable

# Amino acid properties from proof
AMINO_ACID_MAPPINGS = [
  {"position": 0, "amino_acid": "A", "charge": 0.0000, "hydro": 1.8000, "size": 0.8860, "flex": 0.7000},
  {"position": 1, "amino_acid": "C", "charge": 0.0000, "hydro": 2.5000, "size": 1.0850, "flex": 0.6000},
  {"position": 2, "amino_acid": "D", "charge": -1.0000, "hydro": -3.5000, "size": 1.1110, "flex": 0.8000},
  {"position": 3, "amino_acid": "E", "charge": -1.0000, "hydro": -3.5000, "size": 1.3840, "flex": 0.9000},
  {"position": 4, "amino_acid": "F", "charge": 0.0000, "hydro": 2.8000, "size": 1.8990, "flex": 0.5000},
  {"position": 5, "amino_acid": "G", "charge": 0.0000, "hydro": -0.4000, "size": 0.6010, "flex": 1.0000},
  {"position": 6, "amino_acid": "H", "charge": 0.5000, "hydro": -3.2000, "size": 1.5320, "flex": 0.7000},
  {"position": 7, "amino_acid": "I", "charge": 0.0000, "hydro": 4.5000, "size": 1.6670, "flex": 0.4000},
  {"position": 8, "amino_acid": "K", "charge": 1.0000, "hydro": -3.9000, "size": 1.6860, "flex": 0.9000},
  {"position": 9, "amino_acid": "L", "charge": 0.0000, "hydro": 3.8000, "size": 1.6670, "flex": 0.5000},
  {"position": 10, "amino_acid": "M", "charge": 0.0000, "hydro": 1.9000, "size": 1.6290, "flex": 0.6000},
  {"position": 11, "amino_acid": "N", "charge": 0.0000, "hydro": -3.5000, "size": 1.1410, "flex": 0.8000},
  {"position": 12, "amino_acid": "P", "charge": 0.0000, "hydro": -1.6000, "size": 1.1270, "flex": 0.3000},
  {"position": 13, "amino_acid": "Q", "charge": 0.0000, "hydro": -3.5000, "size": 1.4380, "flex": 0.9000},
  {"position": 14, "amino_acid": "R", "charge": 1.0000, "hydro": -4.5000, "size": 1.7340, "flex": 0.9000},
  {"position": 15, "amino_acid": "S", "charge": 0.0000, "hydro": -0.8000, "size": 0.8900, "flex": 0.8000},
  {"position": 16, "amino_acid": "T", "charge": 0.0000, "hydro": -0.7000, "size": 1.1610, "flex": 0.7000},
  {"position": 17, "amino_acid": "V", "charge": 0.0000, "hydro": 4.2000, "size": 1.4000, "flex": 0.4000},
  {"position": 18, "amino_acid": "W", "charge": 0.0000, "hydro": -0.9000, "size": 2.2780, "flex": 0.4000},
  {"position": 19, "amino_acid": "Y", "charge": 0.0000, "hydro": -1.3000, "size": 1.9360, "flex": 0.5000},
]

RESONANCE_FREQUENCIES = [
  {"m": 0, "n": 0, "p": 1, "frequency": 1.002537, "amplitude": 0.500000},
  {"m": 0, "n": 1, "p": 0, "frequency": 1.002537, "amplitude": 0.500000},
  {"m": 1, "n": 0, "p": 0, "frequency": 1.002537, "amplitude": 0.500000},
  {"m": 0, "n": 0, "p": 2, "frequency": 2.005074, "amplitude": 0.333333},
  {"m": 0, "n": 1, "p": 1, "frequency": 1.417801, "amplitude": 0.333333},
  {"m": 0, "n": 2, "p": 0, "frequency": 2.005074, "amplitude": 0.333333},
  {"m": 1, "n": 0, "p": 1, "frequency": 1.417801, "amplitude": 0.333333},
  {"m": 1, "n": 1, "p": 0, "frequency": 1.417801, "amplitude": 0.333333},
  {"m": 2, "n": 0, "p": 0, "frequency": 2.005074, "amplitude": 0.333333},
  {"m": 0, "n": 1, "p": 2, "frequency": 2.241741, "amplitude": 0.250000},
  {"m": 0, "n": 2, "p": 1, "frequency": 2.241741, "amplitude": 0.250000},
  {"m": 0, "n": 3, "p": 0, "frequency": 3.007611, "amplitude": 0.250000},
  {"m": 1, "n": 0, "p": 2, "frequency": 2.241741, "amplitude": 0.250000},
  {"m": 1, "n": 1, "p": 1, "frequency": 1.736445, "amplitude": 0.250000},
  {"m": 1, "n": 2, "p": 0, "frequency": 2.241741, "amplitude": 0.250000},
  {"m": 2, "n": 0, "p": 1, "frequency": 2.241741, "amplitude": 0.250000},
  {"m": 2, "n": 1, "p": 0, "frequency": 2.241741, "amplitude": 0.250000},
  {"m": 3, "n": 0, "p": 0, "frequency": 3.007611, "amplitude": 0.250000},
  {"m": 0, "n": 2, "p": 2, "frequency": 2.835603, "amplitude": 0.200000},
  {"m": 0, "n": 3, "p": 1, "frequency": 3.170300, "amplitude": 0.200000},
]

# --- 3. QUANTUM CLASS ---

class ProteinCymatics:
    def __init__(self):
        self.qubits = [cirq.LineQubit(i) for i in range(N_QUBITS)]
        self.circuit = cirq.Circuit()
        self.hamiltonian = QubitOperator()

    def generate_openfermion_hamiltonian(self):
        """
        Uses OpenFermion to define the static energy landscape of the protein
        before the Cymatics wave evolution is applied.
        """
        print("Constructing OpenFermion Hamiltonian...")
        # 1. Self-Interaction terms (Diagonal/Z terms)
        for i, aa in enumerate(AMINO_ACID_MAPPINGS):
            field_strength = aa["hydro"] * 0.5 + aa["charge"] * 0.2
            # OpenFermion Syntax: "Z0" means Pauli Z on qubit 0
            self.hamiltonian += QubitOperator(f"Z{i}", field_strength)

        # 2. Neighbor Coupling terms (Interaction/ZZ terms)
        for i in range(N_QUBITS - 1):
            aa1 = AMINO_ACID_MAPPINGS[i]
            aa2 = AMINO_ACID_MAPPINGS[i+1]
            
            # Interaction energy calculation
            interaction = (aa1["charge"] * aa2["charge"]) + (aa1["hydro"] * aa2["hydro"] / 10.0)
            
            if abs(interaction) > 0.01:
                self.hamiltonian += QubitOperator(f"Z{i} Z{i+1}", interaction)

    def build_cirq_circuit(self):
        """Builds the Cirq circuit representing the dynamic wave evolution."""
        print("Building Cirq Circuit...")
        
        # Initialize
        for i, aa in enumerate(AMINO_ACID_MAPPINGS):
            theta = aa["charge"] * np.pi / 4
            phi = aa["hydro"] * np.pi / 8
            if abs(theta) > 1e-6: self.circuit.append(cirq.ry(theta)(self.qubits[i]))
            if abs(phi) > 1e-6: self.circuit.append(cirq.rz(phi)(self.qubits[i]))

        # Dynamic Evolution Layers
        for layer in range(0, N_LAYERS, LAYER_STEP):
            t = layer / N_LAYERS
            
            # A. Eigenfrequency Resonance (Global Modes)
            for freq in RESONANCE_FREQUENCIES:
                angle = 2 * np.pi * freq["frequency"] * t * freq["amplitude"]
                for i in range(N_QUBITS):
                    mode_factor = np.sin(freq["m"] * np.pi * i / N_QUBITS)
                    if abs(mode_factor * angle) > 1e-6:
                        self.circuit.append(cirq.rz(mode_factor * angle)(self.qubits[i]))
            
            # B. Wave Evolution (Forcing Function)
            for i, aa in enumerate(AMINO_ACID_MAPPINGS):
                theta_force = aa["charge"] + aa["hydro"] / 5.0 + aa["size"] * 0.1
                evolution_angle = (ALPHA * theta_force - LIGHTFOOT_CONSTANT * 0.5) * t
                if abs(evolution_angle) > 1e-6:
                    self.circuit.append(cirq.rx(evolution_angle)(self.qubits[i]))
            
            # C. Neighbor Coupling
            for i in range(N_QUBITS - 1):
                aa1 = AMINO_ACID_MAPPINGS[i]
                aa2 = AMINO_ACID_MAPPINGS[i + 1]
                interaction = aa1["charge"] * aa2["charge"] + aa1["hydro"] * aa2["hydro"] / 10.0
                coupling = aa1["flex"] * aa2["flex"]
                
                if abs(interaction) > 0.1:
                    self.circuit.append(cirq.CZ(self.qubits[i], self.qubits[i + 1]))
                
                coupling_angle = coupling * interaction * t * 0.1
                if abs(coupling_angle) > 1e-6:
                    self.circuit.append(cirq.rx(coupling_angle)(self.qubits[i]))
                    self.circuit.append(cirq.rx(coupling_angle)(self.qubits[i + 1]))

        # Measurement
        self.circuit.append(cirq.measure(*self.qubits, key='pattern'))

    def execute(self):
        print(f"Simulating {} layers (Sampled every {LAYER_STEP})...")
        simulator = cirq.Simulator()
        result = simulator.run(self.circuit, repetitions=1000)
        measurements = result.measurements['pattern']
        correlations = np.corrcoef(measurements.T)
        return measurements, correlations

# --- 4. MAIN EXECUTION & FILE HANDLING ---

def get_drive_path():
    """Finds the Google Drive path on Crostini."""
    # Standard path when 'Share with Linux' is active
    drive_path = "/mnt/chromeos/GoogleDrive/MyDrive"
    
    if os.path.isdir(drive_path):
        save_path = os.path.join(drive_path, "ProteinCymatics_Data")
        print(f"\n[INFO] Google Drive detected. Saving to: {save_path}")
    else:
        # Fallback to local home directory
        save_path = os.path.join(os.path.expanduser("~"), "ProteinCymatics_Data")
        print(f"\n[INFO] Google Drive not found. Saving locally to: {save_path}")
        print("Note: To save to Drive, right-click 'Google Drive' in Files app -> 'Share with Linux'.")
    
    if not os.path.exists(save_path):
        os.makedirs(save_path)
    return save_path

def main():
    print("Initializing Protein Cymatics Framework...")
    pc = ProteinCymatics()
    
    # 1. OpenFermion Phase
    pc.generate_openfermion_hamiltonian()
    
    # 2. Cirq Phase
    pc.build_cirq_circuit()
    
    # 3. Execution Phase
    measurements, correlations = pc.execute()
    
    # 4. Save Data
    save_dir = get_drive_path()
    
    # Save Hamiltonian (OpenFermion)
    with open(os.path.join(save_dir, "openfermion_hamiltonian.txt"), "w") as f:
        f.write(str(pc.hamiltonian))
        
    # Save Circuit Diagram (Cirq)
    circuit_str = str(pc.circuit)
    with open(os.path.join(save_dir, "cirq_circuit.txt"), "w") as f:
        f.write(circuit_str)
        
    # Save Numerical Results
    results = {
        "parameters": {
            "lightfoot_constant": LIGHTFOOT_CONSTANT,
            "layers": N_LAYERS
        },
        "correlations": correlations.tolist()
    }
    with open(os.path.join(save_dir, "simulation_results.json"), "w") as f:
        json.dump(results, f, indent=2)

    # 5. PRINT CIRCUIT TO TERMINAL
    print("\n" + "="*50)
    print("FULL CIRQ CIRCUIT DIAGRAM")
    print("="*50)
    print(circuit_str)
    print("="*50)
    
    print("\nProcess Complete.")
    print(f"OpenFermion Hamiltonian saved to: {os.path.join(save_dir, 'openfermion_hamiltonian.txt')}")
    print(f"Cirq Circuit saved to: {os.path.join(save_dir, 'cirq_circuit.txt')}")

if __name__ == "__main__":
    main()
