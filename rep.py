import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass
from math import log2, exp

# ============================================================
# Physics Parameters
# ============================================================

@dataclass
class PhysicsParams:
    attenuation_db_km: float = 0.2
    detector_efficiency: float = 0.5
    dark_count_rate: float = 1e-6
    visibility: float = 0.99
    depolarizing_noise: float = 0.01
    error_correction_efficiency: float = 1.16
    bsm_efficiency: float = 0.5
    memory_coherence_time: float = 0.1      # seconds
    clock_rate: float = 1e6                 # Hz
    multiplexing_modes: int = 100            # repeater only


# ============================================================
# Math helpers
# ============================================================

def binary_entropy(p):
    if p <= 0 or p >= 1:
        return 0.0
    return -p * np.log2(p) - (1 - p) * np.log2(1 - p)

def secret_key_fraction(qber, f_ec):
    if qber >= 0.11:
        return 0.0
    h = binary_entropy(qber)
    return max(0.0, 1 - h - f_ec * h)

def werner_swap(F1, F2):
    return F1 * F2 + (1 - F1) * (1 - F2) / 3

def decohere(F, t, tau):
    return 0.25 + (F - 0.25) * exp(-t / tau)

def transmissivity(att_db_km, d_km):
    return 10 ** (-att_db_km * d_km / 10)


# ============================================================
# BB84 — 1 second timeline
# ============================================================

class BB84Simulator:
    def __init__(self, params: PhysicsParams):
        self.p = params

    def run(self, distance_km, sim_time_sec=1.0):
        pulses = int(self.p.clock_rate * sim_time_sec)

        T = transmissivity(self.p.attenuation_db_km, distance_km)
        p_signal = self.p.detector_efficiency * T
        p_dark = 2 * self.p.dark_count_rate

        sift_prob = 0.5 * (p_signal + p_dark)
        sifted_bits = pulses * sift_prob

        if sifted_bits < 1:
            return 0.0

        err_signal = p_signal * (1 - self.p.visibility) / 2
        err_dark = p_dark * 0.5
        qber = (err_signal + err_dark) / (p_signal + p_dark)

        r_sec = secret_key_fraction(qber, self.p.error_correction_efficiency)
        return sifted_bits * r_sec


# ============================================================
# STRICT HIERARCHICAL REPEATER (2^n segments only)
# ============================================================

class HierarchicalRepeater:
    def __init__(self, params: PhysicsParams, total_distance_km, num_segments):
        assert (num_segments & (num_segments - 1)) == 0, \
            "Segments must be power of 2"

        self.p = params
        self.L = total_distance_km
        self.N = num_segments
        self.seg_len = self.L / self.N
        self.levels = int(log2(self.N))

        self.memories = [
            {i: [] for i in range(self.N // (2 ** lvl))}
            for lvl in range(self.levels + 1)
        ]

    def generate_links(self):
        half = self.seg_len / 2
        T = transmissivity(self.p.attenuation_db_km, half)
        p_link = (T ** 2) * (self.p.detector_efficiency ** 2)

        p_total = 1 - (1 - p_link) ** self.p.multiplexing_modes
        F0 = self.p.visibility

        for i in self.memories[0]:
            if not self.memories[0][i]:
                if np.random.rand() < p_total:
                    self.memories[0][i].append((F0, 0.0))

    def swap_level(self, lvl):
        for i in range(len(self.memories[lvl]) // 2):
            left = self.memories[lvl][2 * i]
            right = self.memories[lvl][2 * i + 1]

            if left and right:
                if np.random.rand() < self.p.bsm_efficiency:
                    F1, a1 = left.pop(0)
                    F2, a2 = right.pop(0)
                    F1 = decohere(F1, a1, self.p.memory_coherence_time)
                    F2 = decohere(F2, a2, self.p.memory_coherence_time)
                    self.memories[lvl + 1][i].append((werner_swap(F1, F2), 0.0))

    def age(self, dt):
        for lvl in self.memories:
            for k in lvl:
                lvl[k] = [(F, a + dt) for (F, a) in lvl[k]]

    def step(self, dt):
        self.generate_links()
        for lvl in range(self.levels):
            self.swap_level(lvl)
        self.age(dt)

    def extract(self):
        if self.memories[self.levels][0]:
            F, _ = self.memories[self.levels][0].pop(0)
            return F
        return None


# ============================================================
# MAIN EXPERIMENT
# ============================================================

def run_simulation():
    params = PhysicsParams()
    distances = np.linspace(10, 200, 10)
    sim_time = 1.0
    dt = 1 / params.clock_rate
    max_steps = int(sim_time / dt)

    bb84_rates = []
    rep2_rates = []   # 2 segments = 1 repeater
    rep4_rates = []   # 4 segments = 3 repeaters
    rep8_rates = []   # 8 segments = 7 repeaters

    for d in distances:
        print(f"\nDistance = {d:.1f} km")

        bb84 = BB84Simulator(params)
        bb_rate = bb84.run(d, sim_time)
        bb84_rates.append(bb_rate)
        print(f"BB84: {bb_rate:.2e} bits/s")

        for segs, store in [(2, rep2_rates), (4, rep4_rates), (8, rep8_rates)]:
            rep = HierarchicalRepeater(params, d, segs)
            raw = 0
            Fsum = 0

            for _ in range(max_steps):
                rep.step(dt)
                F = rep.extract()
                if F is not None:
                    raw += 1
                    Fsum += F

            if raw == 0:
                store.append(0)
                print(f"{segs}-segments: 0")
                continue

            Favg = Fsum / raw
            qber = 1 - Favg
            r_sec = secret_key_fraction(qber, params.error_correction_efficiency)
            store.append((raw * r_sec) / sim_time)

            print(f"{segs}-segments: {(raw * r_sec):.2e} bits/s")

    # Plot
    plt.figure(figsize=(10, 6))
    plt.semilogy(distances, bb84_rates, 'o-', label="BB84")
    plt.semilogy(distances, rep2_rates, 's-', label="1 Repeater (2 segments)")
    plt.semilogy(distances, rep4_rates, '^-', label="3 Repeaters (4 segments)")
    plt.semilogy(distances, rep8_rates, 'd-', label="7 Repeaters (8 segments)")
    plt.xlabel("Distance (km)")
    plt.ylabel("Secret Key Rate (bits/s)")
    plt.title("BB84 vs Hierarchical Quantum Repeaters (Fair Comparison)")
    plt.grid(True, which="both")
    plt.legend()
    plt.tight_layout()
    plt.savefig("final_qkd_comparison.png")
    plt.show()

if __name__ == "__main__":
    run_simulation()
