# ⚛️ Quantum-Resilient Secure File Transfer (Crispy Barnacle)

Welcome to **Crispy Barnacle**, a simulation framework and demonstration application for Quantum Key Distribution (QKD) and post-quantum secure file transfer. 

This repository explores the protocol-level implementation of the **Decoy-State BB84** protocol, handling finite-key effects, estimating Quantum Bit Error Rate (QBER), and deriving AES-256 keys to facilitate secure classical data transmission. It also includes comprehensive research scripts comparing various QKD protocols and analyzing their performance metrics over distance and on real quantum hardware.

## 🌟 Features

- **Interactive Streamlit Dashboard (`app.py`)**: 
  - Simulates an end-to-end communication channel between Alice (Sender) and Bob (Receiver).
  - Demonstrates **Decoy-State BB84** key generation with simulated eavesdropper interference.
  - Utilizes the established quantum key for **AES-256-CBC Encryption** of files (text, images, PDFs, etc.).
- **Protocol Comparisons**: 
  - `protocol_comparison.py` compares key rates across BB84, B92, and E91 protocols under varying noise and fiber attenuation conditions.
- **Deep Research Simulations**:
  - Distance scaling analyses (`research_distance_plot.py`, `research_distance_decoy_only.py`).
  - QBER analyses (`research_QBER_plot.py`).
- **Real Hardware Extensibility**: 
  - Scripts configured for evaluation on real quantum backends (`run_real_hardware.py`, `real_hardware_multi_backend.py`, `real_hardware_shot_scaling.py`).

---

## 🚀 Getting Started

### Prerequisites

Ensure you have Python 3.8+ installed on your system.

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/kkathambari/crispy-barnacle.git
   cd crispy-barnacle
   ```

2. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *Note: Dependencies include Streamlit for the UI, Qiskit for quantum circuit simulation, and PyCryptodome for classical AES encryption.*

### Running the Application

To launch the interactive Quantum-Resilient File Transfer demo:

```bash
streamlit run app.py
```

This will start a local web server (usually at `http://localhost:8501`), where you can:
1. Generate a quantum key using BB84, adjusting pulse counts and Eve interception probabilities.
2. Encrypt and send a file from Alice's side.
3. Automatically intercept and decrypt the file on Bob's side using the shared quantum key.

---

## 🔬 Research & Simulation Scripts

This repository contains several standalone scripts meant for generating research plots and analyzing QKD dynamics. You can run them directly from the command line:

- **Protocol Comparison**
  ```bash
  python protocol_comparison.py
  ```
  *Generates `protocol_comparison_keyrate.png` showing the drop-off in usable key bits as distance increases for BB84, B92, and E91.*

- **Distance & Decoy State Analysis**
  ```bash
  python research_distance_plot.py
  python research_distance_decoy_only.py
  ```
  *Visualizes the effect of fiber survival probabilities on the final secure key length.*

- **Hardware Execution**
  ```bash
  python run_real_hardware.py
  ```
  *Framework for communicating with IBM Quantum services or noisy simulators.*

---

## ⚠️ Important Disclaimers

- **Simulation Only:** This project aims to demonstrate the *protocol flow* and mathematical considerations (like decoy-state bounds) of QKD. It does not replace or replicate a physical layer optical QKD deployment.
- **Security Scope:** While classical AES-256-CBC and HMAC authentication are implemented correctly via PyCryptodome, this repository should be used for educational and research purposes, not for securing highly classified production data out-of-the-box.

---

## 📜 License & Acknowledgments

Built for exploring the intersection of quantum information theory, cryptography, and modern robust software engineering. 
