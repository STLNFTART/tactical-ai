"""
Protein Cymatics Quantum Circuit - IBM Qiskit
Generated from cymatics proof
Sequence: ACDEFGHIKLMNPQRSTVWY
Layers: 2500
Lightfoot Constant (λ): 0.16905

Parameters:
  Charge Weight: 1
  Hydrophobicity Weight: 1.2
  Size Weight: 1.4
  Flexibility Coupling: 1
  Base Coupling: 0.1
  Domain Size: 11
  Stability Percentile: 50
"""

from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit import Aer, execute
from qiskit.visualization import plot_histogram
import numpy as np

# Constants from cymatics proof
LIGHTFOOT_CONSTANT = 0.16905
N_QUBITS = 20
N_LAYERS = 2500
ALPHA = 0.5

# Amino acid mappings from proof
AMINO_ACID_MAPPINGS = [
    {"position": 0, "amino_acid": "A", "charge": 0.0000, "hydro": 2.1600, "size": 1.2404, "flex": 0.7000},
    {"position": 1, "amino_acid": "C", "charge": 0.0000, "hydro": 3.0000, "size": 1.5190, "flex": 0.6000},
    {"position": 2, "amino_acid": "D", "charge": -1.0000, "hydro": -4.2000, "size": 1.5554, "flex": 0.8000},
    {"position": 3, "amino_acid": "E", "charge": -1.0000, "hydro": -4.2000, "size": 1.9376, "flex": 0.9000},
    {"position": 4, "amino_acid": "F", "charge": 0.0000, "hydro": 3.3600, "size": 2.6586, "flex": 0.5000},
    {"position": 5, "amino_acid": "G", "charge": 0.0000, "hydro": -0.4800, "size": 0.8414, "flex": 1.0000},
    {"position": 6, "amino_acid": "H", "charge": 0.5000, "hydro": -3.8400, "size": 2.1448, "flex": 0.7000},
    {"position": 7, "amino_acid": "I", "charge": 0.0000, "hydro": 5.4000, "size": 2.3338, "flex": 0.4000},
    {"position": 8, "amino_acid": "K", "charge": 1.0000, "hydro": -4.6800, "size": 2.3604, "flex": 0.9000},
    {"position": 9, "amino_acid": "L", "charge": 0.0000, "hydro": 4.5600, "size": 2.3338, "flex": 0.5000},
    {"position": 10, "amino_acid": "M", "charge": 0.0000, "hydro": 2.2800, "size": 2.2806, "flex": 0.6000},
    {"position": 11, "amino_acid": "N", "charge": 0.0000, "hydro": -4.2000, "size": 1.5974, "flex": 0.8000},
    {"position": 12, "amino_acid": "P", "charge": 0.0000, "hydro": -1.9200, "size": 1.5778, "flex": 0.3000},
    {"position": 13, "amino_acid": "Q", "charge": 0.0000, "hydro": -4.2000, "size": 2.0132, "flex": 0.9000},
    {"position": 14, "amino_acid": "R", "charge": 1.0000, "hydro": -5.4000, "size": 2.4276, "flex": 0.9000},
    {"position": 15, "amino_acid": "S", "charge": 0.0000, "hydro": -0.9600, "size": 1.2460, "flex": 0.8000},
    {"position": 16, "amino_acid": "T", "charge": 0.0000, "hydro": -0.8400, "size": 1.6254, "flex": 0.7000},
    {"position": 17, "amino_acid": "V", "charge": 0.0000, "hydro": 5.0400, "size": 1.9600, "flex": 0.4000},
    {"position": 18, "amino_acid": "W", "charge": 0.0000, "hydro": -1.0800, "size": 3.1892, "flex": 0.4000},
    {"position": 19, "amino_acid": "Y", "charge": 0.0000, "hydro": -1.5600, "size": 2.7104, "flex": 0.5000},
]

# Resonance frequencies from cymatics calculation
RESONANCE_FREQUENCIES = [
    {"m": 0, "n": 0, "p": 1, "frequency": 0.991973, "amplitude": 0.500000},
    {"m": 0, "n": 1, "p": 0, "frequency": 0.991973, "amplitude": 0.500000},
    {"m": 1, "n": 0, "p": 0, "frequency": 0.991973, "amplitude": 0.500000},
    {"m": 0, "n": 0, "p": 2, "frequency": 1.983946, "amplitude": 0.333333},
    {"m": 0, "n": 1, "p": 1, "frequency": 1.402861, "amplitude": 0.333333},
    {"m": 0, "n": 2, "p": 0, "frequency": 1.983946, "amplitude": 0.333333},
    {"m": 1, "n": 0, "p": 1, "frequency": 1.402861, "amplitude": 0.333333},
    {"m": 1, "n": 1, "p": 0, "frequency": 1.402861, "amplitude": 0.333333},
    {"m": 2, "n": 0, "p": 0, "frequency": 1.983946, "amplitude": 0.333333},
    {"m": 0, "n": 1, "p": 2, "frequency": 2.218119, "amplitude": 0.250000},
    {"m": 0, "n": 2, "p": 1, "frequency": 2.218119, "amplitude": 0.250000},
    {"m": 0, "n": 3, "p": 0, "frequency": 2.975918, "amplitude": 0.250000},
    {"m": 1, "n": 0, "p": 2, "frequency": 2.218119, "amplitude": 0.250000},
    {"m": 1, "n": 1, "p": 1, "frequency": 1.718147, "amplitude": 0.250000},
    {"m": 1, "n": 2, "p": 0, "frequency": 2.218119, "amplitude": 0.250000},
    {"m": 2, "n": 0, "p": 1, "frequency": 2.218119, "amplitude": 0.250000},
    {"m": 2, "n": 1, "p": 0, "frequency": 2.218119, "amplitude": 0.250000},
    {"m": 3, "n": 0, "p": 0, "frequency": 2.975918, "amplitude": 0.250000},
    {"m": 0, "n": 2, "p": 2, "frequency": 2.805723, "amplitude": 0.200000},
    {"m": 0, "n": 3, "p": 1, "frequency": 3.136893, "amplitude": 0.200000},
]


class ProteinCymaticsCircuit:
    def __init__(self):
        self.qr = QuantumRegister(N_QUBITS, 'q')
        self.cr = ClassicalRegister(N_QUBITS, 'c')
        self.circuit = QuantumCircuit(self.qr, self.cr)
        
    def initialize_qubits(self):
        """Initialize qubits based on amino acid properties"""
        for i, aa in enumerate(AMINO_ACID_MAPPINGS):
            # Initial rotation from charge
            theta = aa["charge"] * np.pi / 4
            # Initial phase from hydrophobicity
            phi = aa["hydro"] * np.pi / 8
            
            if abs(theta) > 1e-6:
                self.circuit.ry(theta, self.qr[i])
            if abs(phi) > 1e-6:
                self.circuit.rz(phi, self.qr[i])
    
    def eigenfrequency_gates(self, t: float):
        """Apply EIGENFREQUENCY gates based on resonance modes"""
        for freq in RESONANCE_FREQUENCIES:
            angle = 2 * np.pi * freq["frequency"] * t * freq["amplitude"]
            # Apply to qubits based on mode pattern
            for i in range(N_QUBITS):
                mode_factor = np.sin(freq["m"] * np.pi * i / N_QUBITS)
                if abs(mode_factor * angle) > 1e-6:
                    self.circuit.rz(mode_factor * angle, self.qr[i])
    
    def wave_evolution_gates(self, t: float):
        """Apply wave evolution: dx/dt = α·θ - λ·x"""
        for i, aa in enumerate(AMINO_ACID_MAPPINGS):
            # Forcing function θ
            theta = aa["charge"] + aa["hydro"] / 5.0 + aa["size"] * 0.1
            # Evolution angle
            evolution_angle = (ALPHA * theta - LIGHTFOOT_CONSTANT * 0.5) * t
            if abs(evolution_angle) > 1e-6:
                self.circuit.rx(evolution_angle, self.qr[i])
    
    def coupling_gates(self, t: float):
        """Apply coupling between adjacent amino acids"""
        for i in range(N_QUBITS - 1):
            aa1 = AMINO_ACID_MAPPINGS[i]
            aa2 = AMINO_ACID_MAPPINGS[i + 1]
            
            # Calculate interaction strength
            interaction = aa1["charge"] * aa2["charge"] + aa1["hydro"] * aa2["hydro"] / 10.0
            coupling = aa1["flex"] * aa2["flex"] * 0.1
            
            # Apply CZ gate if interaction is significant
            if abs(interaction) > 0.1:
                self.circuit.cz(self.qr[i], self.qr[i + 1])
            
            # Apply phase coupling
            coupling_angle = coupling * interaction * t * 0.1
            if abs(coupling_angle) > 1e-6:
                self.circuit.rx(coupling_angle, self.qr[i])
                self.circuit.rx(coupling_angle, self.qr[i + 1])
    
    def build_circuit(self, layer_step: int = 10):
        """Build the full 2500-layer quantum circuit"""
        self.initialize_qubits()
        
        for layer in range(0, N_LAYERS, layer_step):
            t = layer / N_LAYERS
            
            # Add barrier for layer separation
            self.circuit.barrier()
            
            # EIGENFREQUENCY gates
            self.eigenfrequency_gates(t)
            
            # WAVE EVOLUTION gates
            self.wave_evolution_gates(t)
            
            # COUPLING gates
            self.coupling_gates(t)
        
        # Final measurement
        self.circuit.measure(self.qr, self.cr)
        
        return self.circuit
    
    def execute(self, repetitions: int = 1000):
        """Execute circuit and extract pattern"""
        backend = Aer.get_backend('qasm_simulator')
        job = execute(self.circuit, backend, shots=repetitions)
        result = job.result()
        counts = result.get_counts()
        
        # Convert counts to measurement array
        measurements = []
        for bitstring, count in counts.items():
            arr = [int(b) for b in bitstring[::-1]]
            measurements.extend([arr] * count)
        measurements = np.array(measurements)
        
        # Calculate correlations (cymatics pattern)
        correlations = np.corrcoef(measurements.T)
        
        return {
            'counts': counts,
            'measurements': measurements,
            'correlations': correlations,
            'pattern': correlations  # Correlation matrix IS the Chladni pattern
        }


def main():
    """Main execution"""
    print("Building Protein Cymatics Quantum Circuit...")
    print(f"Sequence: ACDEFGHIKLMNPQRSTVWY")
    print(f"Qubits: {N_QUBITS}")
    print(f"Layers: {N_LAYERS}")
    
    qc = ProteinCymaticsCircuit()
    qc.build_circuit()
    
    print(f"\nCircuit depth: {qc.circuit.depth()}")
    print(f"Total gates: {qc.circuit.count_ops()}")
    
    # Execute and get pattern
    result = qc.execute(repetitions=1000)
    
    print("\nPattern extracted from quantum measurements.")
    print(f"Correlation matrix shape: {result['correlations'].shape}")
    
    # Optional: visualize
    # plot_histogram(result['counts'])
    
    return result


if __name__ == "__main__":
    main()
