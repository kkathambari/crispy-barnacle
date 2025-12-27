# run_real_hardware.py
"""
Real Quantum Hardware Validation Experiment
--------------------------------------------

Purpose:
- Execute a minimal quantum circuit on real IBM Quantum hardware
- Verify genuine qubit superposition and measurement randomness
- Provide experimental validation supporting simulation assumptions

IMPORTANT:
- This is NOT a full BB84 or QKD implementation
- No Alice/Bob separation, no classical channel, no key generation
- Used only as experimental evidence of real quantum behavior
"""

import os
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler
from qiskit import QuantumCircuit, transpile
import matplotlib.pyplot as plt

# -------------------------------------------------
# 1. AUTHENTICATION (SAFE METHOD)
# -------------------------------------------------
# Set your IBM Quantum token as an environment variable:
#   export IBM_QUANTUM_TOKEN="your_token_here"
# or on Windows (PowerShell):
#   setx IBM_QUANTUM_TOKEN "your_token_here"

IBM_TOKEN = os.getenv("IBM_QUANTUM_TOKEN")

if IBM_TOKEN is None:
    raise RuntimeError(
        "IBM_QUANTUM_TOKEN not found in environment variables."
    )

print("🔌 Connecting to IBM Quantum Cloud...")

QiskitRuntimeService.save_account(
    channel="ibm_quantum_platform",
    token=IBM_TOKEN,
    overwrite=True
)

service = QiskitRuntimeService(channel="ibm_quantum_platform")

# -------------------------------------------------
# 2. SELECT REAL QUANTUM BACKEND
# -------------------------------------------------
print("🔍 Searching for least busy real quantum backend...")
backend = service.least_busy(operational=True, simulator=False)
print(f"🎉 Selected backend: {backend.name}")

# -------------------------------------------------
# 3. MINIMAL QUANTUM VALIDATION CIRCUIT
# -------------------------------------------------
# Single qubit placed in superposition and measured
qc = QuantumCircuit(1, 1)
qc.h(0)
qc.measure(0, 0)

print(f"🛠️ Transpiling circuit for {backend.name}...")
qc_transpiled = transpile(qc, backend)

# -------------------------------------------------
# 4. EXECUTE ON REAL HARDWARE
# -------------------------------------------------
print(f"🚀 Submitting job to {backend.name} (queue dependent)...")
sampler = Sampler(mode=backend)

job = sampler.run([qc_transpiled])
print(f"Job ID: {job.job_id()}")

print("⏳ Waiting for execution result...")
result = job.result()
counts = result[0].data.c.get_counts()

print(f"✅ REAL HARDWARE MEASUREMENT COUNTS: {counts}")

# -------------------------------------------------
# 5. PLOT RESULTS (FOR PAPER / THESIS)
# -------------------------------------------------
plt.figure(figsize=(8, 6))
plt.bar(counts.keys(), counts.values(), color=["#6100FF", "#00B8D9"])
plt.title(
    f"Quantum Superposition Measurement on {backend.name}\n"
    "Experimental Hardware Validation",
    fontsize=13
)
plt.xlabel("Measured State")
plt.ylabel("Counts")
plt.tight_layout()
plt.savefig("real_hardware_result.png", dpi=300)

print("📊 Plot saved as: real_hardware_result.png")
