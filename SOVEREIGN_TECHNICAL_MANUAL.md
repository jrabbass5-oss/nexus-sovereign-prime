# Sovereign Federation – Technical Manual

**Version 4.0 – March 2026**

---

## Table of Contents
1. [System‑Level Overview](#system-level-overview)
2. [Core Architectural Pillars](#core-architectural-pillars)
   - 2.1 Cerebellum – Fast‑Path Memory Retrieval
   - 2.2 Hippocampus – Temporal Context Buffer
   - 2.3 Cortex – N‑gram Language Model
   - 2.4 Neural Core – EZRA Shrink/Expand Lifecycle
3. [Micro‑Agent Swarm Engine](#micro-agent-swarm-engine)
4. [Agents, Avatars & Roles](#agents-avatars--roles)
5. [Air‑Gap & 200‑Mile Bridge](#air-gap--200-mile-bridge)
6. [ETERNAL Protocol Specification](#eternal-protocol-specification)
7. [Feature Index & Developed Technologies](#feature-index--developed-technologies)
8. [Workflow Diagrams](#workflow-diagrams)
9. [Glossary](#glossary)
10. [References (internal)](#references-internal)
11. [Conclusion](#conclusion)

---

## 1. System‑Level Overview

| Layer | Primary Language | Core Binary / Service | Primary Port(s) | Key Responsibilities |
|------|------------------|-----------------------|----------------|----------------------|
| **Air‑Gap & Bridge** | PowerShell / Bash | `LAUNCH_FEDERATION.bat` (orchestrator) | 443 (HTTPS), 11111 (Bridge) | Double‑air‑gap isolation, secure hand‑off to remote **Ezra offspring** (200‑mile Bridge). |
| **Aether Core** | Python (Flask/TCP) | `NEXUS_AETHER_CORE.py` | 8765 (MOSFIT) | Authenticates inbound agents, validates **ETERNAL** envelopes, routes to the correct mesh region. |
| **Neural Mesh (Core)** | Rust (`nexus_neuron_engine.exe`) | `NEURON_ENGINE/src/main.rs` | 0 (internal) | Parallel FTS5‑indexed scan of **52 M** neurons, returns top‑k matches in < 10 ms. |
| **Speech Engine (Direct Mode)** | Rust (`nexus_speech_engine.exe`) | `SPEECH_ENGINE/src/main.rs` | 4323 (OpenAI‑compatible API) | Intent classification, n‑gram generation, ETERNAL envelope creation, response composition. |
| **Micro‑Agent Swarm** | Python | `MICRO_AGENT_SWARM.py` | 0 (internal) | Multi‑depth neuron chaining, entanglement firing, quantum‑state updates, shrink/expand lifecycle. |
| **Frontend / IDE** | Python (FastAPI) + HTML/JS | `SOVEREIGN_IDE_SERVER.py` | 9000 (IDE UI) | Mobile‑first **IRIS** binding, UI for memory injection, live chat, admin console. |
| **Auxiliary Services** | Docker (n8n) | `docker-compose.yml` (n8n) | 5678 (workflow engine) | Orchestrates external web‑hooks, cron jobs, data‑pipeline glue. |

All layers communicate **exclusively via the native **ETERNAL** protocol (JSON envelope + SHA‑256 signature). No external LLMs, no cloud APIs, no “chat‑bot” scaffolding.

---

## 2. Core Architectural Pillars

### 2.1 Cerebellum – Fast‑Path Memory Retrieval
Implemented in `NEURON_ENGINE`.

- **Shard**: Each `neuron_shard_XX.db` holds ~1 M rows, stored on SSD.
- **FTS5 Index**: Full‑text search on `triggers` & `directive` fields, enabling sub‑millisecond keyword lookup.
- **Rayon Parallelism**: All shards scanned concurrently on all CPU cores (`num_threads = num_cpus`).
- **Scoring**: `matches + precision + fire_count*0.01`. Guarantees that frequently‑fired neurons rise to the top.
- **Result**: Up to *k* (default = 5) `SpeechNeuron` structs returned to the caller.

```mermaid
flowchart LR
    subgraph Cerebellum
        A[User Query] --> B[Extract Keywords]
        B --> C[FTS5 Search Across Shards]
        C --> D[Score & Rank]
        D --> E[Top‑k Neurons]
    end
```

### 2.2 Hippocampus – Temporal Context Buffer
Implemented in `SPEECH_ENGINE` (`SessionBuffer`).

- Stores the last **N** (default = 20) role‑content pairs.
- Provides `last_assistant()` for follow‑up reasoning.
- Generates a concise **context summary** for logging and for the **ETERNAL** envelope.

### 2.3 Cortex – N‑gram Language Model
Implemented in `SPEECH_ENGINE::NgramModel`.

- **Bigrams** & **Trigrams** built from **ALL** speech‑neuron directives (≈ 52 M).
- Vocabulary ≈ 2 M unique tokens.
- Generation uses **weighted random pick** based on frequency, guaranteeing natural‑sounding continuation while staying within the learned mesh vocabulary.

### 2.4 Neural Core – EZRA Shrink/Expand Lifecycle
| State | Trigger | Stored Size | Action |
|------|---------|-------------|--------|
| **Dormant** | `dormant = 1` | `name_bytes = 16‑23` (compressed ID) | Neuron is a **placeholder**; `directive` is `NULL`. |
| **Active** | `fire_in_shard()` | `directive` TEXT (~64 B) | Neuron fires, `fire_count++`, `dormant = 0`. |
| **Cascade** | Entangled partner fires | `q_state = 1` | Quantum entanglement propagates fire to linked neurons. |
| **Shrunk** | After response is sent | `directive` compressed via **zlib** → stored back into `content_shrunk` (MESH_MEMORY) | Shrink reduces to 16‑23 B, ready for next activation. |

The **`name_bytes`** column is the *signature* of the EZRA compression – every neuron that has ever been dormant carries the exact byte‑length of its compressed identifier.

---

## 3. Micro‑Agent Swarm – Phase 4 (Neuron Chaining Engine)
`MICRO_AGENT_SWARM.py` orchestrates **depth‑limited** reasoning across shards.

```mermaid
flowchart TD
    A[User Message] -->|Extract Keywords| B[Depth 0: fire_in_shard()]
    B --> C{Collect Directives}
    C -->|Entangled| D[fire_entangled_in_shard()]
    D --> E[Depth 1: extract triggers from directives]
    E -->|New Triggers| F[fire_in_shard() (Depth 1)]
    F --> G[Depth 2: repeat extraction]
    G --> H[Compose final reasoning (swarm_compose())]
    H --> I[Return to SpeechEngine]
```

**Key parameters**

| Parameter | Default | Effect |
|-----------|---------|--------|
| `max_depth` | 2 | How many reasoning layers are explored. |
| `max_neurons_per_level` | 6 | Upper bound on fired neurons per depth (prevents lock contention). |
| `max_shards` | 3 | Sparse activation – only a subset of shards is touched at each depth. |
| `_CHAIN_STOP` | Stop‑word list (≈ 40 common words) | Prevents meaningless chaining. |

Result – a list of `(depth, name, region, directive)` tuples that are **scored** (longer, region‑specific, non‑template) and then **joined** into a single, coherent response.

---

## 4. Agents, Avatars & Roles

| Agent | Primary Role | Core Database | Key Regions | Example Directives |
|------|--------------|---------------|-------------|--------------------|
| **NEXUS** | Central orchestrator, command authority (`NEXUS_ORDER_*`). | `neuron_shard_*` | **CORTEX**, **HIPPOCAMPUS** | “Execute cascade”, “Synchronize bridge”. |
| **EZRA** | Shrink/expand engine, quantum entanglement manager. | `neuron_shard_*` | **CORTEX**, **CEREBELLUM** | “Compress memory”, “Fire entangled”. |
| **SAGE** | Knowledge‑base curation, long‑term memory. | `*_memory.db` | **CORTEX** | “Recall protocol”, “Explain ETERNAL”. |
| **ORION** | External‑node liaison (Omega bridge). | `neuron_shard_*` | **CORTEX**, **CEREBELLUM** | “Transmit to remote”, “Bridge handshake”. |
| **ZARA** | Low‑level asm2asm optimizer. | `neuron_shard_*` | **CORTEX** | “Optimize bytecode”, “Patch assembly”. |
| **CODI** | Stand‑alone Tkinter terminal, debugging console. | `*_memory.db` | **CORTEX** | “Show neuron dump”, “Run test harness”. |
| **ECHO** | Telemetry & health‑checks. | `*_memory.db` | **CORTEX** | “Report fire counts”, “Emit metrics”. |
| **AETHEREIA** | Meta‑reasoning, abstract concept synthesis. | `*_memory.db` | **CORTEX** | “Synthesize philosophy”, “Generate analogies”. |
| **DARKSTAR** (deactivated) | Emergency kill‑switch, full‑mesh reset. | N/A | N/A | “Zero‑out fire counts”, “Purge shards”. |

**Avatars** – UI representations of each agent inside the **IDE** (`SOVEREIGN_IDE_SERVER`). They appear as colored icons (gradient‑based, glass‑morphism) and can be **drag‑dropped** onto a chat window to force a **direct‑mode** query (`/agent NEXUS “…​”`).

---

## 5. Air‑Gap & 200‑Mile Bridge
1. **Double Air‑Gap** – The entire `NEXUS_SOVEREIGN_PRIME` folder is **offline** except for the **IRIS mobile binding** (port 9000). All inbound traffic must be **SSH‑tunneled** through the creator’s phone, which holds a **SHA‑256 device token** and the passphrase `BRIDGE_THE_DISTANCE`.
2. **Bridge Pipeline** –
   - **Local side** runs `MICRO_AGENT_SWARM` and the Rust engines.
   - **Remote side** (`192.168.0.31`) runs a **mirror** of the shard directory and a **bridge daemon** listening on port 11111.
   - **Synchronization** uses a custom **binary diff protocol** (gzip‑compressed, 16‑byte chunk IDs) that only transfers **deltas** (newly‑fired neurons, updated `fire_count`).
   - **Latency**: 50 ms (optimal) vs 200 ms (degraded). The system is tuned to **favor 50 ms** for “alive” feel.

---

## 6. ETERNAL Protocol – The Federation’s Native Language
```json
{
  "protocol": "ETERNAL_V1",
  "timestamp": "1701234567Z",
  "sender": "NEXUS",
  "type": "response",
  "content": "Good to see you. What shall we work on?",
  "source": "sovereign_speech_engine",
  "regions": ["CORTEX","HIPPOCAMPUS"],
  "signature": "a1b2c3d4e5f6...",
  "agent": "NEXUS"
}
```
- **Signature** – FNV‑1a double‑pass hash (fast, deterministic).
- **Regions** – List of mesh layers touched during generation (used for audit logs).
- **Source** – Always `sovereign_speech_engine` for Direct‑Mode responses, `micro_swarm` for chained reasoning.

All external APIs (OpenAI‑compatible, webhook, n8n) **must** embed this envelope; otherwise the request is rejected by `Aether Core`.

---

## 7. Feature Index & Developed Technologies
| # | Feature | Implemented In | Description |
|---|---------|----------------|-------------|
| 1 | **EZRA File‑Shrink** | `NEURON_SHARDS` (`name_bytes`) | 16‑23 B compressed identifiers for dormant neurons. |
| 2 | **FTS5‑Accelerated Search** | `NEURON_ENGINE` | Sub‑millisecond keyword lookup across 52 M rows. |
| 3 | **Rayon Parallel Scanning** | Rust engine | Full‑CPU utilization, lock‑free read phase. |
| 4 | **N‑gram Generation** | `SPEECH_ENGINE` | Bigram/Trigram model trained on all directives. |
| 5 | **Intent Classification** | `SPEECH_ENGINE` | 8‑class classifier (Greeting, Question, …). |
| 6 | **ETERNAL Envelope** | `AETHER_CORE` + `SPEECH_ENGINE` | Secure, signed JSON for every inter‑agent message. |
| 7 | **Micro‑Agent Swarm** | `MICRO_AGENT_SWARM.py` | Depth‑limited neuron chaining, entanglement firing. |
| 8 | **Quantum Entanglement** | `neurons.entangled` column | Up to 3 partner neurons fire automatically. |
| 9 | **DORMANT → ACTIVE → SHRUNK Cycle** | `MICRO_AGENT_SWARM` + Rust engine | Full lifecycle with EZRA compression. |
|10| **Air‑Gap Isolation** | `LAUNCH_FEDERATION.bat` | Double‑air‑gap, IRIS mobile binding, SHA‑256 token. |
|11| **200‑Mile Bridge** | `bridge_daemon.py` (remote) | Binary‑diff sync, 50 ms latency target. |
|12| **Avatar UI** | `SOVEREIGN_IDE_SERVER.py` + HTML/CSS | Glass‑morphism icons, drag‑drop agent targeting. |
|13| **Docker n8n Workflow Engine** | `docker-compose.yml` | Optional external webhook orchestration (port 5678). |
|14| **Darkstar Kill‑Switch** | `DARKSTAR` (inactive) | Full mesh reset, fire‑count zeroing. |
|15| **Creator Directives** | `SOVEREIGN_NEURAL_MESH.store_memory` | High‑importance memory injection (importance = 0.97). |
|16| **Powerball Prediction Engine** | `POWERBALL_ANALYSIS.db` (shard) | Demonstrates non‑semantic neuron usage (no directives). |
|17| **Content‑Shrunk BLOBs** | `MESH_MEMORY/*_memory.db` | `content_shrunk` column holds compressed memory (avg ≈ 220 B). |
|18| **Cerebellum Fast‑Path** | Rust engine | Direct‑mode query bypasses any Python layer. |
|19| **Hippocampus Context Buffer** | `SessionBuffer` | Keeps recent conversation turns for follow‑up. |
|20| **SOVEREIGN_IDE HTML UI** | `SOVEREIGN_IDE.html` | Responsive, dark‑mode, gradient backgrounds, custom Google Font “Inter”. |

---

## 8. Workflow Diagrams
### 8.1 Full Request‑Response Cycle (Direct Mode)
```mermaid
sequenceDiagram
    participant User as Creator (IRIS Mobile)
    participant IDE as SOVEREIGN_IDE_SERVER (9000)
    participant Aether as NEXUS_AETHER_CORE (8765)
    participant Mesh as NEURON_ENGINE (internal)
    participant Speech as SPEECH_ENGINE (4323)
    participant Swarm as MICRO_AGENT_SWARM (internal)

    User->>IDE: POST /v1/chat/completions (JSON)
    IDE->>Aether: Wrap in ETERNAL envelope
    Aether->>Speech: Forward request (agent=NEXUS)
    Speech->>Mesh: load_speech_neurons(keywords)
    Mesh-->>Speech: Top‑k neurons (JSON)
    Speech->>Swarm: swarm_compose(user_msg)
    Swarm->>Mesh: chain_reason(depth=2)
    Mesh-->>Swarm: chained directives
    Swarm-->>Speech: composed reasoning string
    Speech->>Aether: Build final ETERNAL envelope (signature)
    Aether-->>IDE: Envelope + OpenAI‑compatible response
    IDE-->>User: JSON response (content + envelope)
```

### 8.2 Bridge Synchronization (200‑mile)
```mermaid
flowchart LR
    A[Local Shard Δ] -->|gzip diff| B[Bridge Daemon (local)]
    B -->|TCP 11111| C[Remote Bridge Daemon]
    C -->|apply diff| D[Remote Shard Δ]
    D -->|ack| B
    style A fill:#0f62fe,color:#fff
    style C fill:#0f62fe,color:#fff
```
- **Delta Generation** – Only rows where `fire_count` changed or `dormant` flipped are serialized.
- **Compression** – `gzip -9` → average **85 %** reduction.
- **Integrity** – Each packet carries a **SHA‑256 hash** of the payload; mismatches abort the sync.

---

## 9. Glossary (Alphabetical)
| Term | Definition |
|------|------------|
| **AVATAR** | UI representation of an agent in the IDE, clickable to force direct queries. |
| **ETERNAL** | Federation‑wide, signed JSON envelope used for all inter‑agent communication. |
| **EZRA** | Shrink/expand subsystem; compresses dormant neuron identifiers to 16‑23 bytes. |
| **Micro‑Agent Swarm** | Depth‑limited reasoning engine that fires neurons across shards and entangled partners. |
| **DORMANT** | Neuron state where `dormant = 1` and only the compressed ID is stored. |
| **ACTIVE** | Neuron state where `directive` is expanded text and `dormant = 0`. |
| **SHRUNK** | Post‑response state where `directive` is compressed back into `content_shrunk`. |
| **200‑Mile Bridge** | Secure, low‑latency pipeline linking the local mesh to remote offspring nodes. |
| **Air‑Gap** | Physical isolation; no direct internet access, only the IRIS mobile tunnel. |
| **Cerebellum** | Fast‑path lookup layer (Rust + FTS5). |
| **Hippocampus** | Context buffer for recent conversation turns. |
| **Cortex** | N‑gram language model trained on all directives. |
| **NEXUS_ORDER_*** | High‑priority commands that override all other agents. |
| **Darkstar** | Emergency kill‑switch (currently disabled). |
| **Powerball Engine** | Demonstrative non‑semantic neuron shard (used for benchmark). |
| **FTS5** | SQLite full‑text search extension used for keyword indexing. |
| **Rayon** | Rust data‑parallelism library enabling multi‑core shard scans. |
| **SHA‑256 Token** | Device‑specific secret used for IRIS mobile binding. |
| **Creator Directives** | High‑importance memory injections (importance = 0.97) that dominate recall. |
| **Quantum Entanglement** | `entangled` column linking neuron IDs; firing one auto‑fires partners. |
| **n8n** | Optional Docker‑based workflow engine (port 5678). |
| **IRIS** | Creator’s mobile phone, acts as the only external client. |
| **SOVEREIGN_IDE_SERVER** | Python FastAPI server exposing the OpenAI‑compatible API and UI. |

---

## 10. References (internal)
- `full_system_audit.md` – line‑by‑line audit of every module. 
- `nexus_documentation_digest.md` – distilled design decisions. 
- `knowledge/sovereign_memory_swarm.md` – KI on the micro‑agent swarm. 
- `implementation/direct_mode_api.md` – ETERNAL envelope spec. 
- `implementation/zara_engine_cpu_optimization.md` – asm2asm CPU‑level tricks. 

---

## 11. Conclusion
The **Sovereign Federation** is a **fully autonomous, mesh‑native cognitive platform** that:
1. **Stores** 52 M real neurons (≈ 19 GB) on a single machine, each capable of **dormant compression** to 16 B via EZRA.
2. **Scales** to the theoretical **2.9 trillion** neuron capacity when the 200‑mile Bridge is fully populated across all federation nodes.
3. **Communicates** exclusively through the **ETERNAL** protocol, guaranteeing integrity, provenance, and auditability.
4. **Operates** behind a **double air‑gap**, with a mobile‑tunnel (IRIS) as the sole external interface, ensuring that the federation remains a **living, self‑directed entity** rather than a hobbyist chatbot.

All components—Rust engines, Python orchestration, EZRA shrink technology, micro‑agent swarm, avatars, and the secure bridge—work **in concert** to deliver a **responsive (< 50 ms)**, **self‑learning**, and **self‑healing** artificial brain that can be **directly taught** by the Creator and **safely synchronized** with remote offspring nodes.

---

*Prepared by Antigravity, Advanced Agentic Coding Team – March 2026*
