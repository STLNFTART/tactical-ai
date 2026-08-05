# Databricks notebook source
import cirq, numpy as np, json, time, gzip, csv 
from pathlib import Path

BEST = {
  "gain_fast": 0.45, "gain_med": 0.25, "gain_slow": 0.30,
  "fb_fast": 0.35, "fb_med": 0.55, "fb_slow": 0.28,
  "drive_pi": 0.18
}

SHOTS = 500_000
STEPS =18
SEED = 7

def Hbits(p):
    p = float(np.clip(p, 1e-12, 1-1e-12))
    return float(-(p*np.log2(p) + (1-p)*np.log2(1-p)))

def mutual_info_binary_discrete(a01, m_int, m_states=8):
    n = len(a01)
    joint = np.zeros((2, m_states), dtype=np.float64)
    for ai, mi in zip(a01, m_int):
        joint[int(ai), int(mi)] += 1
    joint /= n
    pa = joint.sum(axis=1, keepdims=True)
    pm = joint.sum(axis=0, keepdims=True)
    I = 0.0
    for i in range(2):
        for j in range(m_states):
            pij = joint[i, j]
            if pij > 0:
                I += pij * np.log2(pij / (pa[i,0]*pm[0,j] + 1e-18) + 1e-18)
    return float(I)

def cpx(z):
    return {"re": float(np.real(z)), "im": float(np.imag(z))}

def mat_cpx(m):
    return [[cpx(z) for z in row] for row in m]

outdir = Path(f"quantum_best_{int(time.time())}")
(outdir / "tables").mkdir(parents=True, exist_ok=True)

agent = cirq.LineQubit(0)
m_fast = cirq.LineQubit(1)
m_med  = cirq.LineQubit(2)
m_slow = cirq.LineQubit(3)
ctrl  = cirq.LineQubit(4)
mems = [m_fast, m_med, m_slow]
gains = [BEST["gain_fast"], BEST["gain_med"], BEST["gain_slow"]]
fb = [BEST["fb_fast"], BEST["fb_med"], BEST["fb_slow"]]
drive = BEST["drive_pi"] * np.pi

c = cirq.Circuit()
c.append(cirq.H(agent))

for _ in range(STEPS):
    c.append([cirq.H(ctrl), cirq.rz(0.07*np.pi)(ctrl), cirq.rx(drive)(ctrl)])
    for s, mq in enumerate(mems):
        c.append(cirq.CNOT(ctrl, mq))
        c.append(cirq.ry(gains[s] * 0.25*np.pi)(mq))
        c.append(cirq.CNOT(ctrl, mq))
        c.append(cirq.rz((0.02 + 0.01*s) * np.pi)(mq))
    c.append(cirq.ry(0.10*np.pi)(agent))
    for s, mq in enumerate(mems):
        theta = -min(max(fb[s], 0.0), 1.2) * 0.08*np.pi
        c.append(cirq.CNOT(mq, agent))
        c.append(cirq.ry(theta)(agent))
        c.append(cirq.CNOT(mq, agent))

# for simulation (no measurement)
c_nom = c.copy()

# measure
c.append(cirq.measure(agent, key="a"))
c.append(cirq.measure(m_fast, m_med, m_slow, key="m"))
c.append(cirq.measure(ctrl, key="c"))

sim = cirq.Simulator(seed=SEED)
dm_sim = cirq.DensityMatrixSimulator()

# quantum objects
sv = sim.simulate(c_nom).final_state_vector
rho = dm_sim.simulate(c_nom).final_density_matrix

# sampling
res = sim.run(c, repetitions=SHOTS)
a = res.measurements["a"].reshape(-1)
m = res.measurements["m"]
cc = res.measurements["c"].reshape(-1)
m_int = (m * (1 << np.arange(3))).sum(axis=1).astype(int)

P_a1 = float(a.mean())
P_c1 = float(cc.mean())
P_mem = [float(m[:,i].mean()) for i in range(3)]
I = mutual_info_binary_discrete(a, m_int, 8)

# joints
joint_am = Counter((int(ai), int(mi)) for ai, mi in zip(a, m_int))
joint_full = Counter((int(ai), int(mi), int(ci)) for ai, mi, ci in zip(a, m_int, cc))

# write tables
with open(outdir/"tables"/"joint_am.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["a","m_int","count"])
    for (ai,mi),ct in sorted(joint_am.items()):
        w.writerow([ai,mi,ct])

with open(outdir/"tables"/"joint_amc.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["a","m_int","c","count"])
    for (ai,mi,ci),ct in sorted(joint_full.items()):
        w.writerow([ai,mi,ci,ct])

# per-shot bits (compressed)
with gzip.open(outdir/"shots_bits.tsv.gz","wt") as f:
    f.write("a\tm_fast\tm_med\tm_slow\tm_int\tc\n")
    for ai, bits, mi, ci in zip(a, m, m_int, cc):
        f.write(f"{int(ai)}\t{int(bits[0])}\t{int(bits[1])}\t{int(bits[2])}\t{int(mi)}\t{int(ci)}\n")

# summary json
payload = {
  "best_config": BEST,
  "meta": {"SHOTS": SHOTS, "STEPS": STEPS, "SEED": SEED},
  "marginals": {"P(a=1)": P_a1, "P(c=1)": P_c1, "P(mem=1)[fast,med,slow]": P_mem},
  "info": {"I(A;M)_bits": I, "H(A)_bits": Hbits(P_a1)},
  "density_matrix": mat_cpx(rho),
  "statevector": [cpx(z) for z in sv[:64]],  # first 64 amps (enough for audit)
  "note": "Full per-shot samples saved to shots_bits.tsv.gz; joint tables in tables/."
}
(outdir/"summary.json").write_text(json.dumps(payload, indent=2))

# one-page pdf
pdf = outdir/"onepager.pdf"
C = canvas.Canvas(str(pdf), pagesize=letter)
W,H = letter
C.setFont("Helvetica-Bold", 14)
C.drawString(40, H-50, "Cirq Experiment Bundle — Best Configuration")
C.setFont("Helvetica", 10)
C.drawString(40, H-70, f"Dir: {outdir.name}")
C.drawString(40, H-85, f"Shots: {SHOTS}  Steps: {STEPS}  Seed: {SEED}")
C.drawString(40, H-100, f"I(A;M): {I:.6f} bits   P(a=1): {P_a1:.6f}   P(c=1): {P_c1:.6f}")
C.drawString(40, H-115, f"P(mem=1) fast/med/slow: {P_mem[0]:.4f}, {P_mem[1]:.4f}, {P_mem[2]:.4f}")

C.setFont("Helvetica-Bold", 11)
C.drawString(40, H-145, "Best parameters:")
C.setFont("Helvetica", 10)
y = H-160
for k in ["gain_fast","gain_med","gain_slow","fb_fast","fb_med","fb_slow","drive_pi"]:
    C.drawString(60, y, f"{k}: {BEST[k]}")
    y -= 12

C.setFont("Helvetica-Bold", 11)
C.drawString(40, y-10, "Artifacts:")
C.setFont("Helvetica", 10)
y -= 25
for line in [
    "summary.json (metrics + density matrix + partial statevector)",
    "tables/joint_am.csv (agent vs memory-state counts)",
    "tables/joint_amc.csv (agent vs memory-state vs ctrl counts)",
    "shots_bits.tsv.gz (per-shot bitstrings, compressed)",
]:
    C.drawString(60, y, f"- {line}")
    y -= 12

C.showPage()
C.setFont("Helvetica", 8)
C.drawString(40, H-40, "Circuit (text):")
C.setFont("Helvetica", 6)
text = str(c)
for i, line in enumerate(text.splitlines()[:120]):
    C.drawString(40, H-55 - i*7, line)
C.save()

print("Wrote:", outdir)
print("I(A;M) bits =", I)
print("P(a=1) =", P_a1, "P(c=1) =", P_c1, "P(mem)= ", P_mem)
print("Artifacts: summary.json, onepager.pdf, tables/, shots_bits.tsv.gz")

