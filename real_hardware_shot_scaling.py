"""
Shot Scaling Experiment on Real IBM Quantum Hardware
---------------------------------------------------

Purpose:
- Observe convergence of measurement statistics with increasing shots
- Support finite-key and statistical fluctuation arguments
"""

import os
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler
from qiskit import QuantumCircuit, transpile
import matplotlib.pyplot as plt

# -------------------------------------------------
# AUTHENTICATION
# -------------------------------------------------
IBM_TOKEN = os.getenv("IBM_QUANTUM_TOKEN")
if IBM_TOKEN is None:
    raise RuntimeError("IBM_QUANTUM_TOKEN not set.")

QiskitRuntimeService.save_account(
    channel="ibm_quantum_platform",
    token=IBM_TOKEN,
    overwrite=True
)

service = QiskitRuntimeService(channel="ibm_quantum_platform")

# -------------------------------------------------
# SELECT ONE REAL BACKEND
# -------------------------------------------------
backend = service.least_busy(operational=True, simulator=False)
print(f"Using backend: {backend.name}")

# -------------------------------------------------
# CIRCUIT
# -------------------------------------------------
qc = QuantumCircuit(1, 1)
qc.h(0)
qc.measure(0, 0)

qc_t = transpile(qc, backend)

# -------------------------------------------------
# SHOT COUNTS TO TEST
# -------------------------------------------------
SHOT_LIST = [512, 1024, 2048, 4096, 8192]

p0_vals = []
p1_vals = []

# -------------------------------------------------
# RUN EXPERIMENT
# -------------------------------------------------
sampler = Sampler(mode=backend)

for shots in SHOT_LIST:
    print(f"\nRunning with {shots} shots...")
    job = sampler.run([qc_t], shots=shots)
    print("Job ID:", job.job_id())

    result = job.result()
    counts = result[0].data.c.get_counts()

    total = sum(counts.values())
    p0 = counts.get("0", 0) / total
    p1 = counts.get("1", 0) / total

    p0_vals.append(p0)
    p1_vals.append(p1)

    print(f"Counts: {counts}")

# -------------------------------------------------
# PLOT
# -------------------------------------------------
plt.figure(figsize=(9, 6))
plt.plot(SHOT_LIST, p0_vals, marker='o', label="P(0)")
plt.plot(SHOT_LIST, p1_vals, marker='s', label="P(1)")

plt.axhline(0.5, linestyle='--', color='gray', label="Ideal 0.5")
plt.xlabel("Number of Shots")
plt.ylabel("Measured Probability")
plt.title(
    f"Shot Scaling on Real Hardware ({backend.name})\n"
    "Convergence of Quantum Measurement Statistics"
)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend()
plt.tight_layout()
plt.savefig("real_hardware_shot_scaling.png", dpi=300)
plt.show()

print("\nSaved plot: real_hardware_shot_scaling.png")
