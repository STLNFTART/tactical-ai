# Symbolic Recursive Engine — LinkedIn Release Notes

**Author:** Donte Lightfoot  
**Stack:** Dynamic Quantum Bits (DBITS) + Lightfoot-Lambda Protocol + Primal Verification + SRC  

## What shipped

### 1. DBITS — Dynamic Quantum Bits (paper engine)
Paper: *Dynamic Quantum Bits (dbits): A Framework for Stateful Quantum Information Processing*

| Certificate | Equations | Status |
|-------------|-----------|--------|
| Jacobian ρ(J) / stability box | Eq.101–107 | PASS |
| Lyapunov V contraction | Eq.34, 41–42, 48 | PASS |
| Gate families 1–10 | §6.5 | PASS |
| Continuous PL Lyapunov | Eq.134–143 | PASS |
| Primal-Heisenberg C_PL | Eq.150–161, Thm 9.3 | PASS |
| Multi-dbit scale N agents | Eq.65, Thm 6.7 | PASS |

**Constants:** μ = 0.16905 · D₀ = 149.9992314  

**API / tools:** `dbits_proofs` · `dbits_simulate` · `dbits_gate` · `dbits_spine` · `dbits_offset`

### 2. Lightfoot-Lambda Protocol
Master: **L = Φ(S, C, M, H, Θ)** — signal, command sovereignty (SHA-512 + human), mesh, harmonic, environment.

### 3. Primal Verification Agent
Claim split · confidence · Kalman x_k · VERIFIED / SUSPECT / HALLUCINATION · semantic fatigue / SREC.

### 4. SRC kernel
Dx(t), O(f)(t), Q(t)=DT+DP+DEM+DW, live public sensors, PrimalLang bridge.

## Claim boundary (from paper)
We validate **engineered non-Markovian memory + Lyapunov control**.  
**Not** claiming new fundamental physics or QM law violations.

## Run locally
```bash
cd C:\Users\stlta\symbolic-recursion-coherence
python -m pytest tests/test_dbits.py -q
python -c "from symbolic_recursion.dbits import run_all_proofs; print(run_all_proofs()['overall'])"
uvicorn symbolic_recursion.server:app --port 8080
# Chat: http://localhost:8080/chat
```

## Reproduce standalone DBITS figures
```bash
cd C:\Users\stlta\dbits-validation
python run_dbits_validation.py
# open site\index.html
```

## LinkedIn one-liner
> Shipping the Symbolic Recursive Engine with a fully executable **DBITS** certificate suite (6/6 PASS): discrete PL kernels, stability box Eq.107, 10 Lyapunov gate families, continuous PL, C_PL, and multi-dbit scale — plus Lightfoot-Lambda sovereignty protocol and verification agent. μ=0.16905 · D₀≈149.999.
