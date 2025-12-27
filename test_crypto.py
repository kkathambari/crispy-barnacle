"""
Robust test for decoy-state BB84 + finite-key encryption pipeline.
Retries key generation to avoid finite-size rejection artifacts.
"""

from modules.quantum_key import generate_bb84_key
from modules.classical_crypto import encrypt_file, decrypt_file
import os

os.makedirs("data/alice_storage", exist_ok=True)

test_file = "data/alice_storage/test.txt"
with open(test_file, "w") as f:
    f.write("Decoy-state BB84 finite-key test.\n")

key = None
for attempt in range(5):
    key, qber, info = generate_bb84_key(n_bits=4096)
    if key is not None:
        break

if key is None:
    print("Key generation failed after retries:", info)
else:
    print("Key generated. QBER:", qber)

    enc = encrypt_file(test_file, key)
    dec = decrypt_file(enc, key)

    with open(dec, "r") as f:
        print("Decrypted content:", f.read())
