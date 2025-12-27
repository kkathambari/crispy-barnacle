"""
Protocol-level comparison of BB84, B92, and E91 under identical assumptions.

Produces:
- protocol_comparison_keyrate.png

IMPORTANT:
- Simulation-based comparison
- E91 modeled abstractly (entanglement correlations)
- Results are relative, not absolute security claims
"""

import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# Simulation parameters
# -----------------------------
DISTANCES_KM = np.array([5, 10, 25, 50, 75])
N_BITS = 20000

ATTENUATION_DB_PER_KM = 0.2
BASE_DEPOL = 0.01

# -----------------------------
# Helper functions
# -----------------------------
def fiber_survival(distance_km):
    """Fiber transmission probability."""
    return 10 ** (-(ATTENUATION_DB_PER_KM * distance_km) / 10)

# -----------------------------
# Protocol models (abstract)
# -----------------------------
def simulate_bb84(distance):
    survival = fiber_survival(distance)
    key_bits = N_BITS * survival * 0.5        # basis sifting
    qber = BASE_DEPOL + (1 - survival) * 0.10
    return key_bits, qber

def simulate_b92(distance):
    survival = fiber_survival(distance)
    key_bits = N_BITS * survival * 0.25       # fewer distinguishable states
    qber = BASE_DEPOL + (1 - survival) * 0.15
    return key_bits, qber

def simulate_e91(distance):
    survival = fiber_survival(distance)
    key_bits = N_BITS * survival * 0.40       # no basis sifting, but entanglement loss
    qber = BASE_DEPOL + (1 - survival) * 0.12
    return key_bits, qber

# -----------------------------
# Run comparison
# -----------------------------
bb84_rates = []
b92_rates = []
e91_rates = []

print("\nProtocol Comparison (Simulation)\n")

for d in DISTANCES_KM:
    bb84_k, bb84_q = simulate_bb84(d)
    b92_k, b92_q = simulate_b92(d)
    e91_k, e91_q = simulate_e91(d)

    bb84_rates.append(bb84_k)
    b92_rates.append(b92_k)
    e91_rates.append(e91_k)

    print(f"Distance = {d:>3} km")
    print(f"  BB84 → Key bits: {bb84_k:8.0f}, QBER: {bb84_q*100:5.2f}%")
    print(f"  B92  → Key bits: {b92_k:8.0f}, QBER: {b92_q*100:5.2f}%")
    print(f"  E91  → Key bits: {e91_k:8.0f}, QBER: {e91_q*100:5.2f}%")
    print("-" * 45)

# -----------------------------
# Plot results
# -----------------------------
plt.figure(figsize=(10, 6))

plt.plot(DISTANCES_KM, bb84_rates, marker='o', linewidth=2, label="BB84")
plt.plot(DISTANCES_KM, b92_rates, marker='s', linewidth=2, label="B92")
plt.plot(DISTANCES_KM, e91_rates, marker='^', linewidth=2, label="E91")

plt.xlabel("Distance (km)")
plt.ylabel(f"Usable Key Bits (per {N_BITS} pulses)")
plt.title("Comparison of QKD Protocols under Identical Noise Assumptions")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()

plt.savefig("protocol_comparison_keyrate.png", dpi=300)
plt.show()

print("\nSaved plot: protocol_comparison_keyrate.png")
