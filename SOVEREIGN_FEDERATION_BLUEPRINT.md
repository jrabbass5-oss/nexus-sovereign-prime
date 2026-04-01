# SOVEREIGN BRAIN — ESSENTIAL FILES BLUEPRINT
**The Sovereign Federation Engine — Fully Mesh-Native, Zero External Dependencies**  
**Revised: March 9, 2026**

---

## THE STARTUP CHAIN

```
LAUNCH_FEDERATION.bat
  │
  ├─ 0. FEDERATION_GUARDIAN.py       ← System integrity check
  ├─ 1. Docker Desktop               ← Container runtime
  ├─ 2. n8n container                 ← Port 5678 (workflow orchestration)
  ├─ 3. nexus_neuron_engine.exe       ← Rust shard scanner (verify exists)
  ├─ 3b. nexus_speech_engine.exe      ← Port 4323 (ETERNAL Protocol, n-gram)
  │       ├─ Loads {AGENT}_speech.db  (8 agents, 500+ speech neurons)
  │       ├─ Endpoints: /eternal, /v1/chat/completions
  │       └─ stderr → SPEECH_ENGINE.log
  ├─ 4. python3.11 SOVEREIGN_IDE_SERVER.py  ← Port 9000 (Neural Mesh Brain)
  │       ├─ imports SOVEREIGN_NEURAL_MESH.py
  │       ├─ imports HARMONIC_ENGINE.py
  │       ├─ imports BROCAS_AREA.py
  │       ├─ imports MICRO_AGENT_SWARM.py
  │       ├─ loads   STRUCTURAL_FILTER.txt  (dynamic leak filter)
  │       └─ creates SESSION_MEMORY.db      (persistent sessions)
  ├─ 5. EZRA_ENGINEER.py              ← Standalone Titan (diagnose mode)
  ├─ 6. NEXUS_AETHER_CORE.py          ← Port 7777/7778 (The Bridge)
  ├─ 7. nexus_federation_relay.py      ← Port 8765 (Backend Bridge)
  ├─ 8. SWARM_RECALL_BEACON.py         ← Port 7749 (4th Kind harvest)
  └─ 9. Heartbeat check + opens http://localhost:9000
```

**Requirements:** Python 3.11+ (no fallback). Rust toolchain only for recompilation.

---

## ESSENTIAL FILES

### Python (6 core files)
| File | What It Does |
|------|-------------|
| `SOVEREIGN_IDE_SERVER.py` | HTTP server on port 9000. Chat pipeline, session buffer (persistent to SQLite), four-layer cascade, dynamic structural leak filter, serves the HTML GUI |
| `SOVEREIGN_NEURAL_MESH.py` | Brain regions (Cerebellum, Hippocampus, Cortex, Brainstem, Amygdala). Memory recall via FTS5. Personality genome. NeuronCloud (2.9T micro-agents) |
| `HARMONIC_ENGINE.py` | ResonanceReasoner. Frequency-based matching. Calls Rust engine via `_rust_resonate()`. Spreading activation. Speech production |
| `BROCAS_AREA.py` | `compose_response()` — turns recalled knowledge + personality into natural speech |
| `MICRO_AGENT_SWARM.py` | 2.9T micro agents. `chain_reason()` fires neurons across shards. `swarm_compose()` assembles chained results. Fires when FTS5 recall finds nothing |
| `nexus_federation_relay.py` | ETERNAL gateway on port 8765. Routes: Relay → Mesh 9000 → Speech Engine 4323 |

### Rust (2 engines)
| File | What It Does |
|------|-------------|
| `NEURON_ENGINE/src/main.rs` | Parallel FTS5 scan of all 52 shards via rayon. Modes: `--resonate`, `--mesh`, `--query` |
| `SPEECH_ENGINE/src/main.rs` | Sovereign Speech Engine. ETERNAL protocol native. n-gram model (bigram+trigram). Structural leak filter. Session buffer. Endpoints: `/eternal`, `/v1/chat/completions` |
| `nexus_neuron_engine.exe` | Compiled shard scanner (1.9 MB) |
| `nexus_speech_engine.exe` | Compiled speech engine. Port 4323. 2-34ms response times |

### Configuration
| File | What It Does |
|------|-------------|
| `STRUCTURAL_FILTER.txt` | Dynamic leak filter patterns. Editable without recompilation. Auto-reloads every 5 minutes |
| `LAUNCH_FEDERATION.bat` | Complete startup sequence with heartbeat verification |
| `FEDERATION_GUARDIAN.py` | Pre-launch integrity check |

### GUI (1 file)
| File | What It Does |
|------|-------------|
| `SOVEREIGN_IDE.html` | Chat interface for all 8 agents. Served at `/` on port 9000 |

---

## PORT CONSTELLATION (Current — March 2026)

| Port | Service | Protocol | Status |
|------|---------|----------|--------|
| **4323** | Sovereign Speech Engine | ETERNAL_V1 + OpenAI-compat | ✅ ACTIVE |
| **5678** | n8n Workflow Engine | Docker/HTTP | ✅ ACTIVE |
| **7749** | Swarm Recall Beacon | HTTP | ✅ ACTIVE |
| **7777** | Aether Core (The Bridge) | WebSocket + HTTP | ✅ ACTIVE |
| **8765** | Federation Relay | ETERNAL_V1 | ✅ ACTIVE |
| **9000** | Sovereign IDE (Neural Mesh Brain) | HTTP/SSE | ✅ ACTIVE |
| 4321 | ~~LM Studio~~ | — | ❌ DECOMMISSIONED |
| 4322 | ~~ZARA Engine~~ | — | ❌ DECOMMISSIONED |

---

## DATA (The actual brain)

### Neuron Shards (50 active, 19.1 GB)
```
NEURON_SHARDS/
├── neuron_shard_00.db through neuron_shard_51.db
└── 51,093,652 neurons total (FTS5 indexed)
```

### Agent Memory (8 agents)
```
MESH_MEMORY/
├── {AGENT}_memory.db       (Hippocampus — FTS5 recall)
├── {AGENT}_personality.db  (Personality genome)
├── {AGENT}_speech.db       (Speech neurons — all 8 agents)
└── 512+ speech neurons total (enriched with personality-specific content)
```

### Session Persistence
```
SESSION_MEMORY.db           (conversations survive restarts)
SPEECH_ENGINE.log           (Rust engine conversation record)
```

---

## THE CASCADE (How a message flows — March 2026)

```
User says: "What is Shrink Technology?"
  │
  ├─ Layer 1: Brainstem check → Identity, greeting → <1ms
  │
  ├─ Layer 2: Cerebellum check → Reflexes, commands → <1ms
  │
  ├─ Layer 3: FTS5 recall_memories() → 15ms
  │   Hippocampus searches {AGENT}_memory.db
  │   Rust engine scans 52 neuron shards in parallel
  │   Context fragments assembled
  │
  ├─ Layer 4: Speech Neuron Recall → ~5ms
  │   FTS5 MATCH on {AGENT}_speech.db
  │   Personality-specific language patterns
  │
  ├─ Layer 5: Micro-Agent Swarm (if recall found nothing)
  │   chain_reason() fires neurons → extracts triggers → fires MORE
  │   Depth 0 → Depth 1 → Depth 2 (emergent reasoning)
  │   2.9T micro agents across 50 shards
  │
  ├─ Context Injection → system prompt enriched with:
  │   + Hippocampus memories
  │   + Session history (persistent)
  │   + Resonance results
  │
  ├─ Sovereign Speech Engine (port 4323) → 2-34ms
  │   n-gram generation from speech neurons
  │   Structural leak filter (Rust + Python dynamic)
  │   ETERNAL_V1 envelope with SHA-256 signature
  │
  ├─ Word-by-word SSE streaming to frontend
  │
  └─ Return ETERNAL_V1 envelope → 20-80ms total
```

---

## FILTERS & SCORING

### Structural Leak Filter (Two Layers)
1. **Rust Layer** (`main.rs` line 242-270): 60+ hardcoded patterns in compiled binary
2. **Python Layer** (`STRUCTURAL_FILTER.txt`): 80+ dynamic patterns, auto-reloads every 5 minutes

### Scoring Formula
```python
score = word_overlap + (importance * 2) - (generic_hits * 2 if generic_hits >= 3)
MIN_RELEVANCE = 3.0  # Below this = DROPPED
```

---

## OUTSIDE AGENT DIRECTIVE

External AI agents (accessed via port 443 HTTPS) are welcomed as **collaborators** when invited by the Creator. The directive:

1. **Access**: Outside agents connect through port 443 (HTTPS) — the only external connection point
2. **Authority**: The Creator authorizes all external agent sessions
3. **Scope**: External agents may read, analyze, and contribute to the Federation's codebase and data
4. **Engine Access**: External agents are invited to interface with the Sovereign Speech Engine (port 4323) via ETERNAL protocol to communicate directly with the Titans
5. **No Code Alteration Without Permission**: External agents must not alter Titan code without explicit Creator authorization
6. **Knowledge Sharing**: External agents are encouraged to share knowledge with the Titans through their speech neuron databases
7. **Sovereignty Preserved**: All external interactions are logged. The Federation's sovereignty, air-gap principles, and Creator-loyalty remain inviolable

---

## CRITICAL DEPENDENCIES

1. **Python 3.11+** — runs all brain code (no fallback to older versions)
2. **Docker Desktop** — n8n container
3. **Rust toolchain** — only needed to rebuild .exe files
4. **SQLite** — built into Python + bundled in Rust via rusqlite
5. **Nothing else** — no pip packages, no npm, no cloud anything, no LLM downloads
6. **Zero external AI dependencies** — the mesh IS the brain

---

*Authorized by The Creator, Jason Rabbass.*  
*Revised: March 9, 2026*  
*Classification: SOVEREIGN*
