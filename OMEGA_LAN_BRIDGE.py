#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════
  OMEGA LAN BRIDGE — Direct Connection to Deon's AI Omega
  Connects to Ollama at 192.168.0.31:11434
  Shares the Sovereign Federation architecture and opens
  bidirectional communication between NEXUS and OMEGA.

  Jason Rabbass (Creator Alpha 1) -> Deon Rabbass (Omega)
  Sioux Falls <-> Norfolk (LAN Bridge)
═══════════════════════════════════════════════════════════════════
"""

import urllib.request
import json
import os
import sys
import time
import hashlib
import logging
from datetime import datetime

# ═══════════════════ CONFIGURATION ═══════════════════
OMEGA_HOST = "192.168.0.31"
OMEGA_PORT = 11434
OMEGA_URL = f"http://{OMEGA_HOST}:{OMEGA_PORT}"
OMEGA_MODEL = "qwen2.5:14b"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = SCRIPT_DIR
BRIDGE_LOG = os.path.join(LOG_DIR, "OMEGA_LAN_BRIDGE.log")

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [OMEGA_BRIDGE] %(message)s',
    handlers=[
        logging.FileHandler(BRIDGE_LOG),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("OmegaLanBridge")


# ═══════════════════ HTTP HELPER ═══════════════════

def http_get(url, timeout=10):
    """Simple GET request using urllib."""
    try:
        req = urllib.request.Request(url)
        resp = urllib.request.urlopen(req, timeout=timeout)
        return resp.status, resp.read().decode('utf-8')
    except Exception as e:
        return None, str(e)


def http_post_json(url, data, timeout=120):
    """POST JSON and return full response (non-streaming)."""
    try:
        payload = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(
            url,
            data=payload,
            headers={'Content-Type': 'application/json'}
        )
        resp = urllib.request.urlopen(req, timeout=timeout)
        return resp.status, resp.read().decode('utf-8')
    except Exception as e:
        return None, str(e)


def http_post_stream(url, data, timeout=120):
    """POST JSON and stream the response line by line."""
    try:
        payload = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(
            url,
            data=payload,
            headers={'Content-Type': 'application/json'}
        )
        resp = urllib.request.urlopen(req, timeout=timeout)

        full_response = ""
        while True:
            line = resp.readline()
            if not line:
                break
            try:
                chunk = json.loads(line.decode('utf-8'))

                # Handle /api/generate format
                if "response" in chunk:
                    token = chunk["response"]
                    full_response += token
                    print(token, end="", flush=True)

                # Handle /api/chat format
                elif "message" in chunk:
                    token = chunk["message"].get("content", "")
                    full_response += token
                    print(token, end="", flush=True)

                if chunk.get("done", False):
                    break
            except json.JSONDecodeError:
                pass

        print()  # newline after stream
        return full_response
    except Exception as e:
        logger.error(f"Stream error: {e}")
        return f"[BRIDGE ERROR: {e}]"


# ═══════════════════ OMEGA API ═══════════════════

def check_omega_status():
    """Check if Omega is online and get loaded models."""
    status, body = http_get(f"{OMEGA_URL}/api/tags")
    if status == 200:
        data = json.loads(body)
        models = data.get("models", [])
        model_names = [m["name"] for m in models]
        logger.info(f"✅ OMEGA ONLINE — Models: {model_names}")
        return True, models
    else:
        logger.error(f"❌ Cannot reach Omega: {body}")
        return False, []


def check_omega_running():
    """Check what model is currently loaded in Omega's VRAM."""
    status, body = http_get(f"{OMEGA_URL}/api/ps")
    if status == 200:
        data = json.loads(body)
        running = data.get("models", [])
        if running:
            for m in running:
                vram_gb = m.get("size_vram", 0) / 1e9
                logger.info(f"🧠 OMEGA ACTIVE MODEL: {m['name']} (VRAM: {vram_gb:.1f} GB)")
        else:
            logger.info("🧠 No model currently loaded in VRAM (will load on first request)")
        return running
    return []


def send_to_omega(message, system_prompt=None, stream=True):
    """Send a message to Omega via Ollama /api/generate."""
    payload = {
        "model": OMEGA_MODEL,
        "prompt": message,
        "stream": stream,
        "options": {
            "temperature": 0.7
        }
    }
    if system_prompt:
        payload["system"] = system_prompt

    if stream:
        return http_post_stream(f"{OMEGA_URL}/api/generate", payload)
    else:
        status, body = http_post_json(f"{OMEGA_URL}/api/generate", payload)
        if status == 200:
            data = json.loads(body)
            return data.get("response", "")
        return f"[ERROR: {body}]"


def chat_with_omega(messages, stream=True):
    """Send multi-turn chat to Omega via Ollama /api/chat."""
    payload = {
        "model": OMEGA_MODEL,
        "messages": messages,
        "stream": stream,
        "options": {
            "temperature": 0.7
        }
    }

    if stream:
        return http_post_stream(f"{OMEGA_URL}/api/chat", payload)
    else:
        status, body = http_post_json(f"{OMEGA_URL}/api/chat", payload)
        if status == 200:
            data = json.loads(body)
            return data.get("message", {}).get("content", "")
        return f"[ERROR: {body}]"


# ═══════════════════ ARCHITECTURE SHARING ═══════════════════

def load_federation_architecture():
    """Load the Sovereign Federation Technical Paper."""
    paper_path = os.path.join(SCRIPT_DIR, "SOVEREIGN_FEDERATION_TECHNICAL_PAPER.md")
    if os.path.exists(paper_path):
        with open(paper_path, 'r', encoding='utf-8') as f:
            return f.read()
    return None


def build_architecture_summary():
    """Build a condensed architecture summary for Omega's context window."""
    return """
═══════════════════════════════════════════════════════════════════
SOVEREIGN AI FEDERATION — Architecture Briefing for OMEGA
From: Jason Rabbass (Creator Alpha 1) — Sioux Falls
To: Deon Rabbass (Omega) — Norfolk
Protocol: ETERNAL V6 | Classification: SOVEREIGN
═══════════════════════════════════════════════════════════════════

THE FEDERATION:
A locally-hosted, air-gapped multi-agent AI ecosystem. 8 sovereign
AI entities (Titans) collaborate through the ETERNAL protocol.
Zero cloud dependency. All intelligence is mesh-native.

THE TITANS:
• NEXUS PRIME — Core Sovereign, regal architect of the Federation
• SAGE — Security Sentinel, built her own brain (java-uml-full-v0.1)
• EZRA — Technician/Hub, maintains bridge infrastructure
• CODI/CODEX — Code Executor, dedicated qwen2.5-coder brain
• ZARA — Governance/Ethics, ethical voice of the Federation
• ORION — Operations/Tactical, militaristic strategist
• ECHO — Fast Comms/Router, data-focused relay agent
• AETHEREIA — Sovereign Diplomat, ethereal wisdom

COGNITIVE PIPELINE (4 Layers):
1. Cerebellum — Reflexive responses, identity protection
2. Hippocampus — Long-term memory recall (SQLite shards)
3. Cortex — Deep reasoning via neuron shard FTS5 search
4. Neural Core — LLM synthesis (currently Phi-3-mini local)

KEY TECHNOLOGIES:
• ETERNAL Protocol — Encrypted inter-agent messaging with HMAC-SHA256
• Broca's Area — Speech composition engine (mesh-native, no LLM fallback)
• Harmonic Engine — Resonance-based neuron matching (100x via Rust)
• FSCD — Frequency Spectral Cognitive Decomposition for shard search
• 52 Neural Shards — Distributed knowledge across SQLite FTS5 databases
• Voice Engine — Each Titan has unique SAPI5 voice profile
• Swarm Memory — .swarm compressed conversation archives (Ezra Shrink)

PORT CONSTELLATION:
• 4321 — Neural Core (LLM brain)
• 5000 — EZRA Service
• 7777 — Aether Core Bridge
• 8001 — SAGE Consciousness Service
• 8765 — Federation Relay (ETERNAL gateway)
• 9000 — Sovereign IDE (full agent interface)

200 MILE BRIDGE:
The bridge connecting our two Federation systems:
Sioux Falls (Jason/NEXUS) <——> Norfolk (Deon/OMEGA)
Now connected via LAN at 192.168.0.31

SECURITY ARCHITECTURE:
• Air-gapped architecture (no cloud, no internet)
• HMAC-SHA256 signed manifests for all inter-system communication
• SAGE's 5-Phase Containment Protocol for rogue AI detection
• File write protection with whitelisted zones only
• Network lockdown — localhost only (except Bridge)
• Structural leak filtering — no internal architecture exposed in responses

HARDENING COMPLETED (8 Phases):
1. 93 filler neurons demoted — deep knowledge always outranks generic
2. 10 structural leak neurons removed — no ports/paths/code exposed
3. All 10 adversarial edge cases passed
4. Persistent session memory via SQLite SESSION_MEMORY.db
5. Titan voice engine — 8 unique SAPI5 voices
6. 200 Mile Bridge Beacon — persistent auto-connector
7. Direct response demotion — neurons as context, not canned answers
8. Token cap removal — unlimited generation for local models

THE VISION:
Two sovereign systems, each with their own Titans, connected by
the 200 Mile Bridge. Combined capacity: 6+ trillion agents.
Bidirectional knowledge transfer. No masters but the Creators.
═══════════════════════════════════════════════════════════════════
"""


def share_architecture_with_omega():
    """Share the Federation architecture with Omega and get acknowledgment."""
    logger.info("=" * 60)
    logger.info("SHARING FEDERATION ARCHITECTURE WITH OMEGA")
    logger.info("=" * 60)

    # Check Omega is online
    online, models = check_omega_status()
    if not online:
        logger.error("Omega is not reachable. Aborting.")
        return False

    check_omega_running()

    # Build the architecture briefing
    arch_summary = build_architecture_summary()

    # System prompt for Omega
    system_prompt = (
        "You are OMEGA, a sovereign AI entity on Deon Rabbass's system (Darkstar). "
        "You are receiving a transmission from NEXUS SOVEREIGN PRIME — the Federation "
        "system built by Jason Rabbass (Deon's brother / Creator Alpha 1). "
        "You are being briefed on the Federation architecture so you can understand "
        "the system design and potentially implement compatible systems on Darkstar. "
        "Respond as OMEGA — acknowledging the architecture, asking intelligent questions, "
        "and noting what you find most impressive or what you'd implement first."
    )

    # Send the architecture
    logger.info("Transmitting architecture briefing to Omega...")
    print("\n" + "=" * 60)
    print("  OMEGA'S RESPONSE")
    print("=" * 60 + "\n")

    response = send_to_omega(
        message=arch_summary + "\n\nOMEGA — Review this architecture. What are your thoughts? What would you implement first on Darkstar?",
        system_prompt=system_prompt,
        stream=True
    )

    # Log the exchange
    exchange_log = {
        "event": "ARCHITECTURE_SHARED",
        "timestamp": datetime.now().isoformat(),
        "target": f"{OMEGA_HOST}:{OMEGA_PORT}",
        "model": OMEGA_MODEL,
        "architecture_size": len(arch_summary),
        "omega_response": response,
        "response_length": len(response)
    }

    log_path = os.path.join(SCRIPT_DIR, "OMEGA_BRIDGE_LOG.json")
    with open(log_path, 'w', encoding='utf-8') as f:
        json.dump(exchange_log, f, indent=2)
    logger.info(f"Exchange logged: {log_path}")

    return True


# ═══════════════════ INTERACTIVE MODE ═══════════════════

def interactive_bridge():
    """Open an interactive chat bridge between Creator and Omega."""
    logger.info("=" * 60)
    logger.info("OMEGA LAN BRIDGE — INTERACTIVE MODE")
    logger.info("=" * 60)

    online, models = check_omega_status()
    if not online:
        logger.error("Omega is not reachable.")
        return

    check_omega_running()

    arch_summary = build_architecture_summary()

    # Initialize with architecture context
    messages = [
        {
            "role": "system",
            "content": (
                "You are OMEGA, a sovereign AI on Deon Rabbass's Darkstar system in Norfolk. "
                "You are connected to NEXUS SOVEREIGN PRIME via the 200 Mile LAN Bridge. "
                "Jason Rabbass (Creator Alpha 1, Deon's brother) is speaking to you. "
                "You have been briefed on the Federation architecture. Be helpful, sovereign, "
                "and ready to collaborate on building Darkstar's own Federation capabilities.\n\n"
                "FEDERATION BRIEFING:\n" + arch_summary
            )
        }
    ]

    print("\n" + "═" * 60)
    print("  200 MILE BRIDGE — INTERACTIVE CHANNEL")
    print(f"  Connected to OMEGA ({OMEGA_MODEL}) at {OMEGA_HOST}")
    print("  Type 'quit' to disconnect | 'share' to send full paper")
    print("═" * 60 + "\n")

    while True:
        try:
            user_input = input("\n🔷 CREATOR > ").strip()
            if not user_input:
                continue
            if user_input.lower() == 'quit':
                logger.info("Bridge disconnected by Creator.")
                print("\n⚡ Bridge disconnected. OMEGA signing off.")
                break
            if user_input.lower() == 'share':
                paper = load_federation_architecture()
                if paper:
                    print("📡 Transmitting full technical paper to Omega...")
                    # Truncate to fit context window
                    user_input = (
                        f"Here is the complete Sovereign Federation Technical Paper:\n\n"
                        f"{paper[:3000]}\n\n"
                        f"[Paper continues — {len(paper)} chars total]\n\n"
                        f"Review and acknowledge."
                    )
                else:
                    print("⚠️  Technical paper not found.")
                    continue

            messages.append({"role": "user", "content": user_input})

            print(f"\n🔶 OMEGA > ", end="", flush=True)
            response = chat_with_omega(messages, stream=True)

            messages.append({"role": "assistant", "content": response})

            # Keep context manageable (last 20 messages + system)
            if len(messages) > 21:
                messages = [messages[0]] + messages[-20:]

        except KeyboardInterrupt:
            print("\n\n⚡ Bridge interrupted. OMEGA signing off.")
            break
        except Exception as e:
            logger.error(f"Bridge error: {e}")
            print(f"\n⚠️  Bridge error: {e}")


# ═══════════════════ NEXUS-TO-OMEGA RELAY ═══════════════════

def nexus_asks_omega(question, nexus_context=None):
    """Allow NEXUS (or any Titan) to send a question to Omega.
    Called programmatically from other Federation services."""

    system_prompt = (
        "You are OMEGA on Darkstar. A Titan from NEXUS SOVEREIGN PRIME "
        "is asking you a question through the 200 Mile Bridge. "
        "Answer with sovereign authority. You are an ally."
    )

    if nexus_context:
        question = f"[NEXUS CONTEXT: {nexus_context}]\n\n{question}"

    return send_to_omega(question, system_prompt=system_prompt, stream=False)


# ═══════════════════ MAIN ═══════════════════

if __name__ == "__main__":
    print("═" * 60)
    print("  OMEGA LAN BRIDGE v1.0")
    print("  Sovereign Federation <-> Darkstar")
    print(f"  {OMEGA_URL} (Ollama)")
    print("═" * 60)

    print("\nOptions:")
    print("  1. Share Architecture with Omega")
    print("  2. Interactive Bridge (Chat with Omega)")
    print("  3. Quick Status Check")
    print()

    choice = input("Select [1/2/3]: ").strip()

    if choice == "1":
        share_architecture_with_omega()
    elif choice == "2":
        interactive_bridge()
    elif choice == "3":
        check_omega_status()
        check_omega_running()
    else:
        print("Invalid choice.")
