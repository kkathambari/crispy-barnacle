"""
Real Hardware Validation Across Multiple IBM Quantum Backends
-------------------------------------------------------------

Purpose:
- Run the same minimal superposition circuit on multiple real devices
- Demonstrate consistency of quantum behavior across hardware
- Compare measurement distributions

This is NOT QKD. It is physical validation only.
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

service = QiskitRuntimeService(
    channel="ibm_quantum_platform",
    instance="open-instance"
)


# -------------------------------------------------
# SELECT REAL BACKENDS (up to 3)
# -------------------------------------------------

candidate_names = [
    "ibm_fez",
    "ibm_marrakesh",
    "ibm_torino"
]



backends = []
for name in candidate_names:
    try:
        b = service.backend(name)
        if b.status().operational:
            backends.append(b)
    except Exception:
        pass

MAX_BACKENDS = 3
backends = backends[:MAX_BACKENDS]

if not backends:
    raise RuntimeError("No operational real backends found.")
# -------------------------------------------------
# CIRCUIT: |0> -> H -> Measure
# -------------------------------------------------
qc = QuantumCircuit(1, 1)
qc.h(0)
qc.measure(0, 0)

results = {}

# -------------------------------------------------
# RUN ON EACH BACKEND
# -------------------------------------------------
for backend in backends:
    print(f"\n🚀 Running on {backend.name}...")

    qc_t = transpile(qc, backend)
    sampler = Sampler(mode=backend)

    job = sampler.run([qc_t])
    print(f"Job ID ({backend.name}): {job.job_id()}")

    result = job.result()
    counts = result[0].data.c.get_counts()
    results[backend.name] = counts

    print(f"Counts ({backend.name}): {counts}")

# -------------------------------------------------
# PLOT COMPARISON
# -------------------------------------------------
plt.figure(figsize=(10, 6))

for name, counts in results.items():
    total = sum(counts.values())
    p0 = counts.get("0", 0) / total
    p1 = counts.get("1", 0) / total
    plt.bar(
        [f"{name}-0", f"{name}-1"],
        [p0, p1],
        label=name
    )

plt.ylabel("Probability")
plt.title("Quantum Superposition Across Multiple IBM Quantum Backends")
plt.xticks(rotation=30)
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.savefig("real_hardware_multi_backend.png", dpi=300)
plt.show()

print("\nSaved plot: real_hardware_multi_backend.png")
