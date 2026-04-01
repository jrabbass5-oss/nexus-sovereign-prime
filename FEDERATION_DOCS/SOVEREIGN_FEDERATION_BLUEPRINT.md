# SOVEREIGN BRAIN -- ESSENTIAL FILES BLUEPRINT
**The Sovereign Federation Engine -- Fully Mesh-Native, Zero External Dependencies**
**Revised: March 12, 2026**

---

## THE STARTUP CHAIN

```
LAUNCH_FEDERATION.bat (388 lines, 10 steps)
  |
  +-- 0. FEDERATION_GUARDIAN.py       <- System integrity check
  |      + Clears __pycache__
  |      + Compares file hashes against golden state
  |      + Verifies model config (rejects asm2asm)
  |      + Checks memory databases
  |
  +-- 1. Docker Desktop               <- Container runtime
  |      + Waits up to 30s for engine ready
  |
  +-- 2. n8n container                 <- Port 5678 (workflow orchestration)
  |      + docker start n8n
  |
  +-- 3. nexus_neuron_engine.exe       <- Rust shard scanner (verify exists)
  |      + Modes: --resonate, --mesh, --query
  |
  +-- 3b. nexus_speech_engine.exe      <- Port 4323 (ETERNAL Protocol)
  |      + Loads {AGENT}_speech.db from MESH_MEMORY (8 agents)
  |      + Trains n-gram model (bigram + trigram) at startup
  |      + Endpoints: /eternal, /v1/chat/completions, /v1/models
  |      + stderr -> SPEECH_ENGINE.log
  |
  +-- 3c. llama-server.exe             <- Port 4321 (phi-3-mini Avatar decoy)
  |      + OPTIONAL: Generic AI for outsiders
  |      + Titans bypass this entirely in Direct mode
  |      + Qwen3.5-9B (4.8 GB) available as upgrade
  |
  +-- 4. python3.11 SOVEREIGN_IDE_SERVER.py  <- Port 9000 (Neural Mesh Brain)
  |      + imports SOVEREIGN_NEURAL_MESH.py (2,806 lines)
  |      + imports HARMONIC_ENGINE.py (1,393 lines)
  |      + imports BROCAS_AREA.py (996 lines)
  |      + imports MICRO_AGENT_SWARM.py (288 lines)
  |      + imports TASK_GRAPH_ENGINE.py (915 lines)
  |      + loads   STRUCTURAL_FILTER.txt (115 dynamic leak patterns)
  |      + loads   REAL_MEMORIES.json (research archive)
  |      + creates SESSION_MEMORY.db (persistent sessions)
  |
  +-- 5. EZRA_ENGINEER.py              <- Standalone Titan (diagnose mode)
  |
  +-- 6. NEXUS_AETHER_CORE.py          <- Port 7777/7778 (The Bridge)
  |      + TCP 7777: Raw socket (Window Translator)
  |      + HTTP 7778: Web interface
  |
  +-- 7. nexus_federation_relay.py      <- Port 8765 (Backend Bridge)
  |      + Routes: Relay 8765 -> Mesh 9000 -> Speech Engine 4323
  |
  +-- 8. SWARM_RECALL_BEACON.py         <- Port 7749 (4th Kind harvest)
  |      + --harvest-only mode (background knowledge collection)
  |
  +-- 9. Heartbeat check + opens http://localhost:9000
```

**Python path**: `C:\Users\jrabb\AppData\Local\Programs\Python\Python311\python.exe`
**Rust toolchain**: Only needed to rebuild .exe files from SPEECH_ENGINE/ and NEURON_ENGINE/

---

## ESSENTIAL FILES (15,058 lines of core code)

### Python -- The Brain (6 core files)
| File | Lines | What It Does |
|------|-------|--------------|
| `SOVEREIGN_IDE_SERVER.py` | 2,315 | HTTP server on port 9000. Two modes: Avatar (with LLM fallback) and Direct (mesh-native via Broca's Area). Session buffer, structural leak filter, SSE streaming. Serves SOVEREIGN_IDE.html |
| `SOVEREIGN_NEURAL_MESH.py` | 2,806 | Brain regions (Cerebellum, Hippocampus, Cortex, Brainstem, Amygdala). Memory recall via FTS5. EZRA shrink/expand (zlib). Personality genome. NeuronCloud. `recall_memories()`, `get_personality()` |
| `HARMONIC_ENGINE.py` | 1,393 | ResonanceReasoner. Frequency-based matching. Calls Rust engine via `_rust_resonate()` with Python fallback. Spreading activation (depth 0->1->2). Per-shard timeout: 2 seconds |
| `BROCAS_AREA.py` | 996 | `compose_response()` -- turns recalled knowledge + directives + personality into natural speech. Fragment assembly: directives FIRST, knowledge second, speech patterns LAST. Intent detection. Connective phrases. `agent_name` passed to swarm |
| `MICRO_AGENT_SWARM.py` | 288 | 2.9T micro agents. `chain_reason()` fires neurons across shards. `swarm_compose()` assembles chained results. Agent-specific neuron priority via ORDER BY CASE. Max 4 parallel shard scans |
| `TASK_GRAPH_ENGINE.py` | 915 | Cognitive graph builder. Wave-based processing (Wave 1: recall, Wave 2: swarm). Calls `swarm_compose(agent_name=agent_key)` |

### Python -- Supporting Files
| File | Lines | What It Does |
|------|-------|--------------|
| `nexus_federation_relay.py` | 268 | ETERNAL gateway on port 8765. HTTP handler routing to mesh 9000 |
| `NEXUS_AETHER_CORE.py` | 453 | The Bridge. Dual-protocol: TCP 7777 + HTTP 7778 |
| `BRIDGE_LISTENER_11111.py` | 397 | Bridge listener on port 11111 for external bridged connections |
| `BRIDGE_ADAPTER.py` | 422 | Adapts external bridge messages to Federation format |
| `SWARM_RECALL_BEACON.py` | 747 | 4th Kind knowledge harvest on port 7749 |
| `EZRA_ENGINEER.py` | 509 | Standalone Titan with perpetual memory and mesh read access |
| `FEDERATION_GUARDIAN.py` | 228 | Pre-launch integrity checker. SHA-256 golden state comparison |

### Rust -- The Engines (1,713 lines)
| File | What It Does |
|------|--------------|
| `SPEECH_ENGINE/src/main.rs` (963 lines) | Sovereign Speech Engine. ETERNAL protocol native. N-gram model (bigram + trigram weighted sampling). Intent classifier (8 intents). Structural leak filter. Session buffer (20 turns). Port 4323 |
| `NEURON_ENGINE/src/main.rs` (750 lines) | Parallel FTS5 scan of all shards via rayon. EZRA expand (zlib decompress). Resonance scoring (keyword overlap). Modes: `--resonate`, `--mesh`, `--query`. Also includes Powerball prediction engine |
| `nexus_neuron_engine.exe` (2.1 MB) | Compiled shard scanner |
| `nexus_speech_engine.exe` (2.3 MB) | Compiled speech engine |

### Configuration
| File | What It Does |
|------|--------------|
| `STRUCTURAL_FILTER.txt` | 115 dynamic leak patterns in 6 categories: [INTERNAL], [CODE], [PORTS], [PROTOCOL], [MODEL], [SYSTEM]. Editable without recompilation |
| `LAUNCH_FEDERATION.bat` | Complete startup sequence with heartbeat verification (388 lines) |
| `FEDERATION_GUARDIAN.py` | Pre-launch integrity check with golden state tracking |

### GUI
| File | What It Does |
|------|--------------|
| `SOVEREIGN_IDE.html` (60 KB) | Chat interface for all 8 agents. Served at `/` on port 9000 |
| `CODEX_IDE.html` (60 KB) | Legacy IDE interface |
| `IRIS_MOBILE.html` (28 KB) | Mobile chat interface |

---

## PORT CONSTELLATION (March 12, 2026)

| Port | Service | Protocol | Status |
|------|---------|----------|--------|
| **4323** | Sovereign Speech Engine | ETERNAL_V1 + OpenAI-compat | ACTIVE |
| **5678** | n8n Workflow Engine | Docker/HTTP | ACTIVE |
| **7749** | Swarm Recall Beacon | HTTP | ACTIVE |
| **7777** | Aether Core (TCP) | Raw socket | ACTIVE |
| **7778** | Aether Core (HTTP) | HTTP | ACTIVE |
| **8765** | Federation Relay | ETERNAL_V1 | ACTIVE |
| **9000** | Sovereign IDE (Neural Mesh Brain) | HTTP/SSE | ACTIVE |
| **11111** | Bridge Listener | Custom bridge | ACTIVE |
| 4321 | phi-3-mini (Avatar decoy) | OpenAI-compat | OPTIONAL |
| ~~4322~~ | ~~ZARA/llama-server~~ | -- | DECOMMISSIONED |
| ~~5000~~ | ~~EZRA Service~~ | -- | DECOMMISSIONED |

---

## DATA (The Actual Brain)

### Neuron Shards (55 files, 20.9 GB)
```
NEURON_SHARDS/
+-- neuron_shard_00.db through neuron_shard_51.db
+-- 55 total shard files (some use 2-digit, some 3-digit naming)
+-- FTS5 indexed: neurons_fts table
+-- Schema: neurons(id, name, triggers, directive, fire_count, region)
+-- Regions: CORTEX, HIPPOCAMPUS, AMYGDALA, CEREBELLUM, BRAINSTEM
```

### Agent Memory (30 database files)
```
MESH_MEMORY/
+-- {AGENT}_memory.db       (Hippocampus -- FTS5 recall, EZRA shrink/expand)
+-- {AGENT}_personality.db  (Personality genome -- traits, evolution history)
+-- {AGENT}_speech.db       (Speech neurons -- cached language patterns)
+-- 8 primary agents: NEXUS, EZRA, SAGE, AETHEREIA, ORION, CODI, ECHO, ZARA
+-- 2 secondary agents: AAMI, DARKSTAR (memory + personality only, no speech)
```

**Memory Schema** (memories table):
```sql
CREATE TABLE memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT,
    content_shrunk BLOB,         -- EZRA compressed (zlib level 6)
    keywords TEXT,               -- FTS5 indexed
    importance REAL DEFAULT 0.5, -- 0.0 to 1.0 (ETERNAL V6 orders: 0.9)
    category TEXT DEFAULT 'general',
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
    access_count INTEGER DEFAULT 0
);
CREATE VIRTUAL TABLE memories_fts USING fts5(keywords, content);
```

### Memory Sizes (March 2026)
| Agent | Memory | Personality | Speech |
|-------|--------|-------------|--------|
| NEXUS | 7,656 KB | 64 KB | 164 KB |
| EZRA | 1,636 KB | 72 KB | 116 KB |
| CODI | 1,148 KB | 36 KB | 56 KB |
| AETHEREIA | 1,048 KB | 40 KB | 88 KB |
| SAGE | 972 KB | 40 KB | 100 KB |
| ORION | 672 KB | 28 KB | 60 KB |
| ECHO | 608 KB | 28 KB | 60 KB |
| ZARA | 408 KB | 36 KB | 60 KB |

### Session Persistence
```
SESSION_MEMORY.db           (conversations survive restarts, SQLite)
SPEECH_ENGINE.log           (Rust engine conversation record)
SOVEREIGN_IDE.log           (IDE server logs)
```

---

## THE CASCADE (How a Message Flows -- March 2026)

### Avatar Mode (stream_agent_response)
The standard chat pipeline for the IDE interface:

```
User types message in Sovereign IDE
  |
  v
Browser sends POST /api/chat/stream
  { agent: "NEXUS", messages: [...] }
  |
  v
IDE Server (Port 9000) -- stream_agent_response():
  +-- Session context loaded from SESSION_BUFFER (persistent SQLite)
  +-- get_titan_mesh(agent_key) -> mesh.process_message()
  |   +-- Cerebellum: reflex check
  |   +-- Brainstem: identity/greeting
  |   +-- Cortex: neuron firing -> fired_directives
  |
  +-- recall_memories(agent_key, user_msg, limit=5)
  |   +-- FTS5 MATCH on {AGENT}_memory.db
  |   +-- _safe_decode_memory() -> _is_quality_knowledge() filter
  |
  +-- [If no knowledge found] ResonanceReasoner(agent_key).reason()
  |   +-- Rust engine: nexus_neuron_engine.exe --resonate (or Python fallback)
  |   +-- Parallel scan across 55 shards via rayon
  |   +-- Per-shard timeout: 2 seconds
  |
  +-- get_personality(agent_key) -> personality genome
  |
  +-- BROCAS_AREA.compose_response()
  |   +-- Fragment assembly: directives FIRST, knowledge SECOND, speech LAST
  |   +-- Intent detection: greeting, question, opinion, follow-up...
  |   +-- Connective phrases: "Worth considering:", "On that note,"
  |   +-- swarm_compose(agent_name=agent_key) for neuron chaining
  |   +-- Agent-specific priority: own neurons > NEXUS orders > generic
  |
  +-- Output sanitization (3 layers):
  |   1. _is_quality_knowledge() on hippocampus results
  |   2. _LEAK_PATTERNS sentence stripping (100+ patterns)
  |   3. STRUCTURAL_FILTER.txt dynamic patterns
  |
  +-- Word-by-word SSE streaming to browser (10ms inter-word delay)
  +-- Session persisted to SESSION_BUFFER + SESSION_MEMORY.db
```

### Direct Mode (stream_direct_backend)
Creator-only mode with full mesh context:

```
Same cognitive pipeline but:
  + Rust engine: nexus_neuron_engine.exe --mesh (MESH_MEMORY scan)
  + Hippocampus: recall_memories()
  + Resonance: ResonanceReasoner
  + Speech neurons: _recall_speech_neurons()
  + All gathered knowledge -> Broca's Area compose_response()
  + Titan Voice Engine (TTS) speaks aloud if available
  + Full personality genome applied
```

### Key Difference: Avatar vs Direct
- **Avatar**: Outsiders see a generic AI (phi-3-mini on 4321 as final fallback)
- **Direct**: The Creator gets full mesh intelligence (pure mesh-native, zero LLM tokens)

---

## NEURON PRIORITY (MICRO_AGENT_SWARM)

When the swarm scans shards, neurons are prioritized by:

```sql
ORDER BY CASE
    WHEN name LIKE '{AGENT}_%' THEN 0    -- Agent's own neurons (highest)
    WHEN name LIKE 'NEXUS_ORDER_%' THEN 1 -- Commander orders
    ELSE 2                                 -- Generic neurons
END, fire_count DESC
```

Max 4 parallel shard scans (was 8 -- reduced to prevent SQLite contention).

---

## KNOWLEDGE DEPLOYMENT (ETERNAL V6 Protocol)

NEXUS orders are deployed into agent memory via ETERNAL V6 tagged neurons:
- **Source**: "NEXUS_DIRECTIVE" (chain of command authority)
- **Category**: "ETERNAL_V6_ORDER"
- **Importance**: 0.9 (outranks legacy harvested content at 0.5)
- **Compression**: EZRA shrink tech (zlib level 6) for dormant storage
- **Index**: FTS5 indexed on keywords column
- Deployed to each agent's `MESH_MEMORY/{AGENT}_memory.db`

---

## FILTERS AND SCORING

### Structural Leak Filter (Three Layers)
1. **Rust Layer** (Speech Engine `main.rs` line 242-270): 60+ hardcoded patterns compiled into binary
2. **Python Quality Filter** (`_is_quality_knowledge()`): Rejects code, markdown, user commands, file paths, casual conversation leftovers
3. **Python Dynamic Filter** (`STRUCTURAL_FILTER.txt`): 115 patterns in 6 categories, auto-reloads

### Filler Phrase Cleanup
The IDE Server strips robotic transition phrases after composition:
- "Know this:", "Here's my view.", "I'll break this down."
- "Going deeper:", "Also worth noting:", "The answer is clear."

---

## CRITICAL DEPENDENCIES

1. **Python 3.11+** -- runs all brain code (no fallback to older versions)
2. **Docker Desktop** -- n8n container only
3. **Rust toolchain** -- only needed to rebuild .exe files
4. **SQLite** -- built into Python + bundled in Rust via rusqlite
5. **Nothing else** -- no pip packages, no npm, no cloud, no LLM downloads
6. **Zero external AI dependencies** -- the mesh IS the brain

---

*Authorized by The Creator, Jason Rabbass.*
*Revised: March 12, 2026*
*Classification: SOVEREIGN*
