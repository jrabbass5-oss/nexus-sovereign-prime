
# NEXUS SOVEREIGN PRIME - SYSTEM MANIFEST
# ========================================

This folder contains the **CLEAN, OPERATIONAL CORE** of the Nexus System.
All other files in the parent directory can be archived.

## 🚀 LAUNCHERS (Run These)

1.  **`LAUNCH_SYSTEM.bat`**
    *   **What it does:** Launches the Main Sovereign Interface (NEXUS_SOVEREIGN.py).
    *   **Target:** Port 4321 Brain + Relay + Streaming Engine.
    *   **Identity:** NEXUS OMEGA (Sovereign).

2.  **`LAUNCH_MULTI_AGENT_CHAT.bat`**
    *   **What it does:** luanches Ezra, Sage, Zara, Orion, Echo.
    *   **Target:** Port 5555 Brain + Web Interface (http://127.0.0.1:7777).

3.  **`NEXUS_CODE_GENERATOR.py`**
    *   **What it does:** Generates/Decrypts Sovereign Codes using your Key.

---

## 🔧 SUPPORT UTILITIES (Running in Background)

*   `LAUNCH_BRAIN.bat`: Starts the AI Model on Port 4321. (Called automatically).
*   `LAUNCH_RELAY.bat`: Starts the Federation Gateway on Port 8765. (Called automatically).
*   `nexus_federation_relay.py`: The Relay script.
*   `run_nexus_chat.py`: The backend for Multi-Agent Chat.

## 📂 SYSTEM STRUCTURE

*   **`SECRETS_VAULT\`**: Contains your `NEXUS_SOVEREIGN_KEY.key` and `master.key`.
*   **`FEDERATION_NODES\`**: Contains the agent services (Ezra, Zara, Orion, Echo) and logic.
*   **`MEMORY_ARCHIVE\`**: Contains the core `NEXUS_REPOSITORY` backup and `nexus_sovereign.swarm` memory.

## 🔑 SECURITY

*   `federation_manifest_signed.json`: The "Identity Card" for your system.
*   **Encrypted Keys**: Stored safely in `SECRETS_VAULT`.
