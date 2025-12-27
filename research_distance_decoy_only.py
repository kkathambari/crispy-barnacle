"""
research_distance_decoy_only.py
================================

Distance sweep for baseline BB84 with:
- Decoy-state security (Lo–Ma–Chen)
- Finite-key statistical effects

NO repeaters included.

Purpose:
- Show PRACTICAL usable key bits vs distance
- Highlight reduction due to decoy + finite-key constraints
- Acts as protocol-level control experiment

Output:
- research_graph_distance_decoy.png
"""

import numpy as np
import matplotlib.pyplot as plt
from modules.quantum_key import generate_bb84_key

# -------------------------
# Simulation configuration
# -------------------------

ATTENUATION_DB_PER_KM = 0.2
DISTANCES_KM = np.linspace(0, 120, 25)

N_PULSES = 20000          # pulses per run
SIMULATION_RUNS = 6      # averaging runs

# Channel / detector parameters
P_DEPOL = 0.005
DETECTOR_EFF = 0.6
P_DARK = 1e-6

# -------------------------
# Distance sweep
# -------------------------

usable_bits = []

print("Running distance sweep (decoy-state BB84 + finite-key, no repeaters)...")

for d in DISTANCES_KM:
    bits_at_distance = []

    for _ in range(SIMULATION_RUNS):
        key, qber, info = generate_bb84_key(
            n_bits=N_PULSES,
            attack_prob=0.0,
            distance_km=d,
            attenuation_db_per_km=ATTENUATION_DB_PER_KM,
            p_depol=P_DEPOL,
            detector_efficiency=DETECTOR_EFF,
            p_dark=P_DARK,
            min_key_bytes=32   # AES-256 target
        )

        if key is not None:
            bits_at_distance.append(len(key) * 8)
        else:
            bits_at_distance.append(0)

    avg_bits = np.mean(bits_at_distance)
    usable_bits.append(avg_bits)

    print(f"Distance {d:5.1f} km → Avg usable bits: {avg_bits:7.1f}")

# -------------------------
# Plot
# -------------------------

plt.figure(figsize=(11, 7))
plt.plot(
    DISTANCES_KM,
    usable_bits,
    marker='o',
    linewidth=2,
    label="Decoy-state BB84 (finite-key)"
)

# AES thresholds
plt.axhline(128, color='red', linestyle='--', label="AES-128 (128 bits)")
plt.axhline(256, color='orange', linestyle='--', label="AES-256 (256 bits)")

plt.xlabel("Fiber Distance (km)")
plt.ylabel(f"Usable Secure Key Bits (per {N_PULSES} pulses)")
plt.title(
    "Usable Key Bits vs Distance\n"
    "Decoy-state BB84 with Finite-Key Effects (No Repeaters)"
)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend()
plt.tight_layout()

output_file = "research_graph_distance_decoy.png"
plt.savefig(output_file, dpi=300)
plt.show()

print(f"\nSaved plot: {output_file}")
