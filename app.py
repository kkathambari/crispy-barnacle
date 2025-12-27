# app.py
import streamlit as st
import os
import time
import shutil
import hashlib

# Import upgraded modules
from modules.quantum_key import generate_bb84_key
from modules.classical_crypto import encrypt_file, decrypt_file, gen_auth_key

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="Quantum-Resilient Secure File Transfer",
    page_icon="⚛️",
    layout="wide"
)

# -------------------------------------------------
# LOCAL STORAGE
# -------------------------------------------------
os.makedirs("data/alice_storage", exist_ok=True)
os.makedirs("data/bob_received", exist_ok=True)

# -------------------------------------------------
# SESSION STATE
# -------------------------------------------------
if "quantum_key" not in st.session_state:
    st.session_state.quantum_key = None
if "last_sent_file" not in st.session_state:
    st.session_state.last_sent_file = None
if "auth_key" not in st.session_state:
    st.session_state.auth_key = None

# -------------------------------------------------
# HEADER
# -------------------------------------------------
st.title("⚛️ Quantum-Resilient Secure File Transfer")
st.markdown(
    """
This demo simulates **Decoy-State BB84 with finite-key effects** to derive an **AES-256 key**,
followed by classical encryption (AES-256-CBC).

**Important notes:**
- This is a *protocol-level simulation*, not a physical QKD deployment.
- Key rejection may occur due to **decoy-state bounds** or **finite-key statistics**, even if QBER is low.
- Hardware QKD and authenticated classical channels are **not implemented** here.
"""
)
st.divider()

# -------------------------------------------------
# SIDEBAR CONTROLS
# -------------------------------------------------
with st.sidebar:
    st.header("Quantum Simulation Settings")

    n_qubits = st.slider(
        "Number of Quantum Pulses",
        min_value=512,
        max_value=8192,
        value=2048,
        step=512
    )

    attack_prob = st.slider(
        "Eve Interception Probability (%)",
        0,
        100,
        0,
        5
    ) / 100.0

    st.caption(
        "Key rejection depends on QBER, decoy-state bounds, and finite-key statistics."
    )

    st.divider()

    if st.button("Reset System"):
        st.session_state.quantum_key = None
        st.session_state.last_sent_file = None
        st.session_state.auth_key = None
        st.rerun()

# -------------------------------------------------
# MAIN LAYOUT
# -------------------------------------------------
col1, col2 = st.columns(2)

# =================================================
# ALICE (SENDER)
# =================================================
with col1:
    st.subheader("👤 Alice (Sender)")

    st.markdown("### Step 1: Quantum Key Establishment (Simulation)")

    auth_checkbox = st.checkbox(
        "Simulate authenticated classical channel (HMAC)",
        value=True
    )

    if auth_checkbox and st.session_state.auth_key is None:
        st.session_state.auth_key = gen_auth_key(32)

    if st.button("Generate Quantum Key"):
        with st.spinner(f"Running decoy-state BB84 with {n_qubits} pulses..."):
            key, qber, info = generate_bb84_key(
                n_bits=n_qubits,
                attack_prob=attack_prob,
                min_key_bytes=32
            )
            time.sleep(0.4)

        if qber is None:
            st.error("QBER could not be estimated (insufficient sifted detections).")
            st.session_state.quantum_key = None

        else:
            st.write(
                f"**Observed QBER:** `{qber * 100:.2f}%`"
            )

            if key is None:
                st.error(
                    "🚨 Key rejected due to decoy-state or finite-key security constraints."
                )
                st.json(info)
                st.session_state.quantum_key = None

            else:
                st.success(
                    "✅ Secure key established (Decoy-State BB84, Finite-Key Secure)"
                )
                st.session_state.quantum_key = key
                st.code(
                    f"Key SHA-256 (preview): {hashlib.sha256(key).hexdigest()[:16]}..."
                )

    st.markdown("### Step 2: Encrypt & Send File")

    uploaded_file = st.file_uploader(
        "Choose a file to encrypt and send",
        type=["txt", "png", "jpg", "jpeg", "pdf"]
    )

    if uploaded_file is not None:
        if st.session_state.quantum_key is None:
            st.warning(
                "Generate a secure quantum-derived key before sending data."
            )
        else:
            if st.button("Encrypt & Send"):
                alice_path = os.path.join(
                    "data", "alice_storage", uploaded_file.name
                )
                with open(alice_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                with st.spinner("Encrypting and transmitting..."):
                    enc_path = encrypt_file(
                        alice_path, st.session_state.quantum_key
                    )
                    time.sleep(0.3)

                    # Simulated network transfer
                    file_name = os.path.basename(enc_path)
                    bob_path = os.path.join("data", "bob_received", file_name)
                    shutil.copy(enc_path, bob_path)
                    st.session_state.last_sent_file = bob_path
                    time.sleep(0.3)

                st.success(
                    f"Encrypted packet delivered to Bob: `{file_name}`"
                )

# =================================================
# BOB (RECEIVER)
# =================================================
with col2:
    st.subheader("👤 Bob (Receiver)")

    if st.session_state.last_sent_file:
        st.markdown("### Step 3: Receive & Decrypt")

        file_name = os.path.basename(st.session_state.last_sent_file)
        st.info(f"📩 Encrypted message received: `{file_name}`")

        if st.button("Decrypt File"):
            if st.session_state.quantum_key is None:
                st.error("Shared key unavailable. Decryption aborted.")
            else:
                try:
                    with st.spinner("Decrypting..."):
                        dec_path = decrypt_file(
                            st.session_state.last_sent_file,
                            st.session_state.quantum_key
                        )
                        time.sleep(0.5)

                    st.success("Decryption successful.")

                    if dec_path.endswith((".png", ".jpg", ".jpeg")):
                        st.image(
                            dec_path,
                            caption="Decrypted Image",
                            use_container_width=True
                        )
                    elif dec_path.endswith(".txt"):
                        with open(
                            dec_path,
                            "r",
                            encoding="utf-8",
                            errors="ignore"
                        ) as f:
                            st.text_area(
                                "Decrypted Text",
                                f.read(),
                                height=300
                            )

                    with open(dec_path, "rb") as file:
                        st.download_button(
                            "Download Decrypted File",
                            data=file,
                            file_name=os.path.basename(dec_path)
                        )

                except Exception as e:
                    st.error(f"Decryption failed: {e}")
                    st.error(
                        "Possible causes: key mismatch, corrupted packet, or incorrect session."
                    )

# -------------------------------------------------
# FOOTER
# -------------------------------------------------
st.divider()
st.caption(
    "Decoy-State BB84 with Finite-Key Effects • AES-256 Encryption • Simulation-Only Demonstration"
)
