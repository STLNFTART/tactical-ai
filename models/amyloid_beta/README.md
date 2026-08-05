# Amyloid beta-42 Quantum Prototype

**Donte Lightfoot** — 4-qubit / 4-site truncated Aβ42-labeled simulation package.

## Source

Extracted from:

`E:\Amyloid_beta42_full_spectrum_peer_review_package (14).zip`

Also verified against File History circuit:

`E:\FileHistory\...\0c08ca6bf_Amyloid_beta-42_circuit (2026_06_14 02_22_11 UTC).txt`

## What this is

- Compact Hamiltonian quantum prototype (4 qubits, 4096 shots, 48 Trotter steps)
- Original artifacts: `statevector.npy`, `samples.csv`, **full circuit**, Hamiltonians
- Full-spectrum analysis: charts, tables, dashboard HTML, evidence PDF
- Lightfoot μ = 0.16905
- SHA-256 integrity vs `full_spectrum_analysis/tables/source_file_hash_manifest.csv`

## Full circuit is IN the model

The complete circuit is embedded in `AmyloidBeta42Model` (not a preview):

```python
from symbolic_recursion.models.amyloid_beta import AmyloidBeta42Model
m = AmyloidBeta42Model()
print(m.full_circuit)       # entire circuit dump (on the model)
print(m.circuit_moments)    # 674
print(m.circuit_sha256)     # 623e87ec870bddd0...
```

| Location | Role |
|----------|------|
| **`m.full_circuit`** | Full circuit string on the model object |
| `symbolic_recursion/models/amyloid_beta_circuit_data.py` | Embedded source (`FULL_CIRCUIT`) |
| `Amyloid_beta-42_circuit.txt` | Package file (same SHA-256) |
| `Amyloid_beta-42_circuit.json` | Structured moments (674) |

Circuit SHA-256: `623e87ec870bddd0fe38e9e7adb8121963382e369f18f7d6b17b41cde09a5137`  
Moments: 674 · Gates (analysis): Rz 336, CNOT 288, H 196, Rx 192, Measurement 1

## What this is NOT

- Not a full biological Amyloid beta-42 molecular model
- Not peer review, medical claim, or IP ownership proof by itself
- Not a Google AI Studio tuned LLM

## Core files

| File | Role |
|------|------|
| `Amyloid_beta-42_statevector.npy` | Original 16-amp statevector |
| `Amyloid_beta-42_samples.csv` | 4096 shot outcomes (little-endian ints) |
| `Amyloid_beta-42_qubit_hamiltonian.txt` | Pauli Hamiltonian |
| `Amyloid_beta-42_circuit.txt` / `.json` | **Full circuit dump** |
| `SCHOLARSHIP_PORTFOLIO.md` | Academic exhibit (includes full circuit) |
| `Amyloid_beta42_full_spectrum_evidence_analysis.pdf` | Evidence report |
| `Amyloid_beta42_full_spectrum_dashboard.html` | Standalone dashboard |
| `full_spectrum_analysis/` | Charts + derived tables |

## Run

```python
from symbolic_recursion.models.amyloid_beta import AmyloidBeta42Model, verify_package_integrity

print(verify_package_integrity()["all_core_match"])
result = AmyloidBeta42Model().run()  # includes result["full_circuit"]
print(result["circuit"])
# full circuit text is in result["full_circuit"]
```

## Claim boundary

Document bit-order / endian convention before interpreting individual qubits. Samples match the statevector after bit-order reversal (package analysis TVD ≈ 0.0288).
