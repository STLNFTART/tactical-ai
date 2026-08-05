# Databricks notebook source
#!/usr/bin/env python3
import cirq
import numpy as np

# MS-RIEF constants (paper)
LAMBDAS = [0.900, 0.450, 0.100]
WEIGHTS = [0.2, 0.6, 0.2]

# Demo tunables (readable + stable)
K = 0.80
alpha = 0.62
sigma = 0.12

def scale_to_angle(x: float) -> float:
    # Proxy for Θ = θ * [1 + α tanh(σ θ)]
    return K * x * (1.0 + alpha * np.tanh(sigma * x))

def build_demo_circuit(num_agents=4, steps=10, seed=7):
    rng = np.random.default_rng(seed)

    agents = cirq.LineQubit.range(num_agents)
    mem = [[cirq.NamedQubit(f"m_{i}_{s}") for s in range(3)] for i in range(num_agents)]
    flat_mem = [mem[i][s] for i in range(num_agents) for s in range(3)]

    c = cirq.Circuit()
    c.append(cirq.H.on_each(*agents))
    c.append(cirq.H.on_each(*flat_mem))

    for _t in range(steps):
        e_t = rng.normal(loc=0.0, scale=1.0, size=num_agents)

        for i in range(num_agents):
            c.append(cirq.ry(0.25 * e_t[i]).on(agents[i]))

            for s in range(3):
                lam = LAMBDAS[s]
                w = WEIGHTS[s]

                decay_angle = (1.0 - lam) * 0.40
                c.append(cirq.rz(decay_angle).on(mem[i][s]))

                inj = scale_to_angle(e_t[i]) * w * (1.0 - lam)
                c.append(cirq.CZ(agents[i], mem[i][s]))
                c.append(cirq.rz(inj).on(mem[i][s]))
                c.append(cirq.CZ(agents[i], mem[i][s]))

        c.append(cirq.rx(0.10).on_each(*agents))

    # Convert phase kicks into Z-population differences for readable output
    c.append(cirq.H.on_each(*flat_mem))

    c.append(cirq.measure(*agents, key="agents"))
    c.append(cirq.measure(*flat_mem, key="mem"))
    return c

def main():
    circuit = build_demo_circuit(num_agents=4, steps=10, seed=7)

    print("=== CIRCUIT (truncated) ===")
    print(circuit[:30])
    print("\nTotal moments:", len(circuit))

    sim = cirq.Simulator()
    result = sim.run(circuit, repetitions=500)

    agents = result.measurements["agents"]
    mem = result.measurements["mem"]

    agent_means = agents.mean(axis=0)
    mem_means = mem.mean(axis=0).reshape(4, 3)

    print("\n=== RESULTS ===")
    print("Agent qubit P(1) means:", np.round(agent_means, 3))
    print("\nMemory qubit P(1) means by agent and scale [fast, med, slow]:")
    for i in range(4):
        print(f"  agent {i}: {np.round(mem_means[i], 3)}")

if __name__ == "__main__":
    main()

