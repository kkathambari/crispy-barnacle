# research_distance_plot.py
"""
Distance sweep with and without simple repeater model.

Produces:
 - research_graph_distance_repeaters.png

Assumptions & Model:
 - Baseline: standard fiber attenuation + depolarizing noise + detector effects.
 - Repeaters: distance split into segments (repeaters+1). Each repeater:
     * has success probability `rep_success` (entanglement swapping / link heralding)
     * introduces additional depolarizing noise `rep_depol`
 - We conservatively multiply usable bits by rep_success**repeaters (probability all repeaters succeed).
 - This is an approximated repeater model suitable for comparative plots and discussion.
 - For detailed repeater modelling (heralding, memory decoherence, multiplexing), expand the model.
 
Requires: modules/quantum_key.generate_bb84_key and fiber_survival_prob
(ensure your modules/quantum_key.py has the realistic noise model). :contentReference[oaicite:2]{index=2}
"""

import numpy as np
import matplotlib.pyplot as plt
from modules.quantum_key import generate_bb84_key

# -------------------------
# Simulation configuration
# -------------------------
ATTENUATION_DB_PER_KM = 0.2
DISTANCES_KM = np.linspace(0, 120, 25)   # 0 to 120 km
N_PULSES = 20000                         # number of pulses / run (per trial)
SIMULATION_RUNS = 6                      # average runs per distance (adjust for smoother curves)

# Baseline noise parameters
BASE_P_DEPOL = 0.005         # depolarizing probability per qubit
DETECTOR_EFF = 0.6          # detection efficiency
P_DARK = 1e-6               # dark count prob per pulse

# Repeater model parameters (tune in paper/discussion)
REPEATER_COUNTS = [0, 1, 2, 4]   # 0 => baseline (no repeaters); others are repeater count
REP_SUCCESS = 0.9                # success probability per repeater (entanglement swapping / link heralding)
REP_DEPOL = 0.003                # additional depolarizing per repeater (local noise)

# For plotting labels / colors
COLORS = {0: "#2E86AB", 1: "#F6C85F", 2: "#F26419", 4: "#8E44AD"}

# -------------------------
# Helper: run one configuration
# -------------------------
def simulate_for_distance(distance_km, repeaters, n_pulses=N_PULSES, runs=SIMULATION_RUNS):
    """
    Simulate the average usable key bits (per n_pulses) for the given distance and repeater count.
    Returns average usable bits (float).
    """
    segments = repeaters + 1
    segment_length = distance_km / segments

    # Effective depolarizing includes repeater-induced noise
    p_depol_total = BASE_P_DEPOL + REP_DEPOL * repeaters

    usable_bits_runs = []
    for _ in range(runs):
        # Use the per-segment distance for the physical link between repeaters
        # We assume each segment's loss/noise is independent and entanglement swapping is attempted.
        key_bytes, qber, info = generate_bb84_key(
            n_bits=n_pulses,
            attack_prob=0.0,  # attacker not injected here (we're comparing repeater effect)
            distance_km=segment_length,
            attenuation_db_per_km=ATTENUATION_DB_PER_KM,
            p_depol=p_depol_total,
            detector_efficiency=DETECTOR_EFF,
            p_dark=P_DARK,
            perform_reconciliation=True,
            block_size_recon=32,
            min_key_bytes=32,
            verbosity=False
        )

        # If simulation yielded a key, count its bits (len(key_bytes)*8). Else zero.
        if key_bytes is not None:
            bits_from_run = len(key_bytes) * 8
        else:
            bits_from_run = 0

        # Multiply by the probability that all repeaters succeed (conservative)
        total_rep_success_prob = (REP_SUCCESS ** repeaters) if repeaters > 0 else 1.0
        effective_bits = bits_from_run * total_rep_success_prob

        usable_bits_runs.append(effective_bits)

    return float(np.mean(usable_bits_runs))

# -------------------------
# Sweep distances & collect data
# -------------------------
results = {r: [] for r in REPEATER_COUNTS}
print("Starting distance + repeater simulations...")
for d in DISTANCES_KM:
    print(f"\nDistance: {d:.1f} km")
    for r in REPEATER_COUNTS:
        avg_bits = simulate_for_distance(d, r, n_pulses=N_PULSES, runs=SIMULATION_RUNS)
        results[r].append(avg_bits)
        print(f"  Repeaters={r:1d} -> Avg usable bits per {N_PULSES} pulses: {avg_bits:.1f}")

# -------------------------
# Plot results
# -------------------------
plt.figure(figsize=(11, 7))
for r in REPEATER_COUNTS:
    label = "No repeaters" if r == 0 else f"{r} repeater{'s' if r>1 else ''}"
    color = COLORS.get(r, None)
    plt.plot(DISTANCES_KM, results[r], marker='o', linewidth=2, label=label, color=color)

# Add reference lines
plt.axhline(y=128, color='red', linestyle='--', label="AES-128 (128 bits)")
plt.axhline(y=256, color='orange', linestyle='--', label="AES-256 (256 bits)")

plt.title("Usable Key Bits vs Fiber Distance: Baseline vs Repeater-Assisted (conservative model)")
plt.xlabel("Distance (km)")
plt.ylabel(f"Usable Key Bits (per {N_PULSES} pulses)")
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend()
plt.tight_layout()

output_file = "research_graph_distance_repeaters.png"
plt.savefig(output_file, dpi=300)
print(f"\nSaved repeater comparison plot: {output_file}")
