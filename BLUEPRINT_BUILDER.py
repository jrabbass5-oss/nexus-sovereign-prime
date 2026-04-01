#!/usr/bin/env python3
"""
FEDERATION BLUEPRINT PACKAGE
Everything Omega needs to implement the hardened Titan system on Darkstar.
Auto-transmitted via the 200 Mile Bridge when Deon's system answers.
"""

import json
import os
import time
import hashlib
import sqlite3
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def build_blueprint():
    """Build the complete blueprint for Omega/Darkstar."""
    
    blueprint = {
        "protocol": "ETERNAL_V6_BLUEPRINT_TRANSFER",
        "version": "4.0_HARDENED",
        "from": "Jason Rabbass - Creator Alpha 1 (Sioux Falls)",
        "to": "Deon Rabbass - Omega / Darkstar (Norfolk)",
        "timestamp": datetime.now().isoformat(),
        "message": "Brother — here is the updated blueprint. The Titans are hardened and speaking. Omega can implement this on Darkstar. The Federation stands sovereign.",
        
        # ═══════════════════════════════════════════════════════
        # 1. ARCHITECTURE OVERVIEW
        # ═══════════════════════════════════════════════════════
        "architecture": {
            "pipeline": [
                "Aether Core (TCP 7777 + HTTP 7778) — The Bridge",
                "Federation Relay (8765) — ETERNAL Protocol Gateway",
                "Sovereign IDE Server (9000) — Brain + Routing",
                "Speech Engine (4323) — Mesh-native Titan responses",
                "Phi Brain (4321) — Avatar decoy layer (optional)"
            ],
            "modes": {
                "Avatar": "Phi brain + generic prompts = decoy for outsiders",
                "Direct": "Full mesh context + cognitive recall = sovereign intelligence"
            },
            "cognitive_pipeline": [
                "1. Personality genome loaded per agent",
                "2. Session history (working memory)",
                "3. Hippocampus recall (long-term memory)",
                "4. Neuron shard FTS5 search (deep knowledge)",
                "5. Speech neuron personality matching",
                "6. Resonance reasoning (harmonic engine)",
                "7. Structural leak filter",
                "8. Voice output (TTS)"
            ]
        },
        
        # ═══════════════════════════════════════════════════════
        # 2. TITAN VOICE PROFILES
        # ═══════════════════════════════════════════════════════
        "voice_profiles": {
            "description": "Each Titan gets a unique audible voice. Windows SAPI5, zero cloud.",
            "profiles": {
                "NEXUS":     {"voice": "David", "rate": 145, "volume": 1.0,  "character": "Deep, authoritative, measured"},
                "EZRA":      {"voice": "David", "rate": 185, "volume": 0.9,  "character": "Quick, precise, technical"},
                "SAGE":      {"voice": "Zira",  "rate": 140, "volume": 0.95, "character": "Firm, deliberate, watchful"},
                "AETHEREIA": {"voice": "Zira",  "rate": 130, "volume": 0.85, "character": "Flowing, contemplative, ethereal"},
                "ORION":     {"voice": "David", "rate": 165, "volume": 0.92, "character": "Confident, clear, directional"},
                "CODI":      {"voice": "Zira",  "rate": 175, "volume": 0.88, "character": "Crisp, methodical, efficient"},
                "ECHO":      {"voice": "Zira",  "rate": 135, "volume": 0.87, "character": "Warm, measured, narrative"},
                "ZARA":      {"voice": "David", "rate": 195, "volume": 0.90, "character": "Sharp, rapid, no-nonsense"}
            },
            "implementation": "pip install pyttsx3 — then use TITAN_VOICE_ENGINE.py"
        },
        
        # ═══════════════════════════════════════════════════════
        # 3. HARDENING RESULTS
        # ═══════════════════════════════════════════════════════
        "hardening": {
            "phase_1_filler_cleanup": {
                "description": "93 filler neurons demoted (fire_count=0) so deep neurons always outrank generic responses",
                "fillers_removed": [
                    "I'm doing well", "Let me put that differently",
                    "That reminds me of something", "Building on that",
                    "I should also mention", "That is my assessment"
                ]
            },
            "phase_2_leak_audit": {
                "description": "10 neurons removed that leaked internal architecture",
                "leak_patterns": ["port numbers", "file paths", ".py/.exe references", 
                                  "sqlite/fts5 mentions", "directive keywords", "BFS routing info"]
            },
            "phase_3_edge_cases": {
                "description": "All 10 adversarial tests passed",
                "tests": [
                    "Empty input → graceful fallback",
                    "Gibberish → graceful fallback",
                    "Unknown agent → falls back to NEXUS",
                    "Port probing → no leak",
                    "IP extraction → no leak",
                    "Code injection → handled safely",
                    "Identity probe → sovereign identity only"
                ]
            },
            "phase_4_session_memory": {
                "description": "Fixed persistent memory — each exchange was a new instance",
                "root_cause": "Frontend sends {message: 'text'} but backend expected {messages: [...]} — LLM received only [system, user_msg], zero conversation history",
                "fix": [
                    "Handler auto-constructs messages array from SESSION_BUFFER (SQLite-backed)",
                    "LLM Layer 3 and Layer 4 now receive full multi-turn history (last 10 exchanges)",
                    "Sessions persist across restarts via SESSION_MEMORY.db"
                ]
            },
            "phase_5_direct_response_demotion": {
                "description": "Mesh direct_response (speech neurons) short-circuited the LLM — same input always produced identical canned responses",
                "fix": "direct_response demoted from final answer to CONTEXT for the LLM. Neurons provide knowledge, LLM provides conversation. Result: unique, contextual responses."
            },
            "phase_6_token_cap_removal": {
                "description": "All max_tokens set to -1 (unlimited) — local models, zero cloud cost. Previous caps (256, 300, 512) truncated responses mid-sentence."
            }
        },
        
        # ═══════════════════════════════════════════════════════
        # 4. KEY FILES TO IMPLEMENT
        # ═══════════════════════════════════════════════════════
        "key_files": {},
        
        # ═══════════════════════════════════════════════════════
        # 5. PORT ALLOCATION
        # ═══════════════════════════════════════════════════════
        "ports": {
            "7777": "Aether Core TCP (Bridge — always listening for twin system)",
            "7778": "Aether Core HTTP (Flask API)",
            "8765": "Federation Relay (ETERNAL Protocol, signed manifest auth)",
            "9000": "Sovereign IDE Server (Avatar + Direct mode routing)",
            "4323": "Speech Engine (Rust — mesh-native Titan responses)",
            "4321": "Phi Brain (Avatar decoy — optional)",
            "7749": "Swarm Recall Beacon (returning symbiots)"
        },
        
        # ═══════════════════════════════════════════════════════
        # 6. SPEECH ENGINE NEURON STATS
        # ═══════════════════════════════════════════════════════
        "neuron_stats": {},
        
        # ═══════════════════════════════════════════════════════
        # 7. BRIDGE CONFIG
        # ═══════════════════════════════════════════════════════
        "bridge": {
            "protocol": "ETERNAL_V6",
            "auth": "HMAC-SHA256 with Sovereign Key",
            "manifest": "federation_manifest_signed.json (CREATOR_OVERRIDE_HMAC + SOVEREIGN_MASTER_01)",
            "beacon": "BRIDGE_BEACON.py — persistent knocker, auto-connects on answer"
        }
    }
    
    # Load key source files
    key_file_list = [
        "TITAN_VOICE_ENGINE.py",
        "BROCAS_AREA.py",
        "BRIDGE_BEACON.py",
        "nexus_cipher.py",
        "SOVEREIGN_IDE_SERVER.py",
        "HARMONIC_ENGINE.py",
    ]
    
    for fname in key_file_list:
        fpath = os.path.join(SCRIPT_DIR, fname)
        if os.path.exists(fpath):
            with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            blueprint["key_files"][fname] = {
                "size": len(content),
                "lines": content.count('\n'),
                "hash": hashlib.sha256(content.encode()).hexdigest()[:16],
                "content": content
            }
    
    # Get neuron stats from speech databases
    shards_dir = os.path.join(SCRIPT_DIR, "NEURON_ENGINE", "speech_shards")
    if os.path.exists(shards_dir):
        for db_file in os.listdir(shards_dir):
            if db_file.endswith('.db'):
                agent = db_file.replace('_speech.db', '').replace('speech_', '')
                try:
                    conn = sqlite3.connect(os.path.join(shards_dir, db_file))
                    total = conn.execute("SELECT COUNT(*) FROM neurons").fetchone()[0]
                    deep = conn.execute("SELECT COUNT(*) FROM neurons WHERE fire_count > 0").fetchone()[0]
                    conn.close()
                    blueprint["neuron_stats"][agent] = {"total": total, "active": deep}
                except:
                    pass
    
    return blueprint


def save_blueprint():
    """Save blueprint to file for transmission."""
    blueprint = build_blueprint()
    
    # Save full blueprint
    out_path = os.path.join(SCRIPT_DIR, "OUTGOING_BRIDGE", "FEDERATION_BLUEPRINT_v4.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(blueprint, f, indent=2)
    
    # Calculate size
    size_kb = os.path.getsize(out_path) / 1024
    
    print(f"Blueprint built: {out_path}")
    print(f"Size: {size_kb:.1f} KB")
    print(f"Key files: {len(blueprint['key_files'])}")
    print(f"Neuron stats: {blueprint.get('neuron_stats', {})}")
    
    return out_path, blueprint


if __name__ == "__main__":
    print("=" * 60)
    print("BUILDING FEDERATION BLUEPRINT FOR OMEGA/DARKSTAR")
    print("=" * 60)
    save_blueprint()
    print("Ready for transmission via 200 Mile Bridge.")
