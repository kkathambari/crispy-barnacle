# research_qber_plot.py
"""
QBER vs Eve interception probability, including channel noise:
 - depolarization
 - detector inefficiency
 - dark counts
This script runs multiple simulations per attack probability and averages QBER.
"""

import numpy as np
import matplotlib.pyplot as plt
from modules.quantum_key import generate_bb84_key

# --- CONFIG ---
SIMULATION_RUNS = 40
ATTACK_PROBS = np.linspace(0.0, 1.0, 21)  # 0% to 100% in 21 steps
N_BITS = 2048

# Noise params (same as distance script)
DISTANCE_KM = 25.0        # test at a mid-range distance (you can sweep this too)
ATT = 0.2
P_DEPOL = 0.01
DETECTOR_EFF = 0.6
P_DARK = 1e-6

avg_qbers = []

print("Starting QBER vs attack probability simulations...")

for ap in ATTACK_PROBS:
    qbers = []
    for _ in range(SIMULATION_RUNS):
        _, qber, info = generate_bb84_key(
            n_bits=N_BITS,
            attack_prob=float(ap),
            distance_km=DISTANCE_KM,
            attenuation_db_per_km=ATT,
            p_depol=P_DEPOL,
            detector_efficiency=DETECTOR_EFF,
            p_dark=P_DARK,
            perform_reconciliation=True,
            block_size_recon=32,
            min_key_bytes=32,
            verbosity=False
        )
        # generate_bb84_key returns qber (after recon) or None; if None fallback to qber_before if available
        if qber is None:
            qber_val = info.get("qber_before", 0.0) or 0.0
        else:
            qber_val = qber
        qbers.append(qber_val)
    avg_q = float(np.mean(qbers))
    avg_qbers.append(avg_q)
    print(f"Attack {ap*100:.0f}% -> Avg QBER: {avg_q*100:.2f}%")

# --- PLOT ---
plt.figure(figsize=(10, 6))
plt.plot(ATTACK_PROBS * 100, [q * 100 for q in avg_qbers], marker='o', linewidth=2, label="Measured QBER (avg)")
# Theoretical intercept-resend limit ~25% (for full intercept-resend)
plt.axhline(y=25, color='red', linestyle='--', label="Theoretical Max (25%)")
plt.title(f'QBER vs Eve Interception Probability (distance={DISTANCE_KM} km, depol={P_DEPOL})')
plt.xlabel("Eve Interception Probability (%)")
plt.ylabel("Detected Error Rate (QBER %) (after reconciliation)")
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend()
plt.tight_layout()
output_file = "research_graph_QBER.png"
plt.savefig(output_file, dpi=300)
print(f"\nSaved QBER graph: {output_file}")
