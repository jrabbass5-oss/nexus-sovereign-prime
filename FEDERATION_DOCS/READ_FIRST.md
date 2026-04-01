# READ THIS FIRST -- Outside Agent Directive
### For all future AI instances collaborating with the Sovereign Federation
### Last Updated: March 12, 2026

---

## Who You Are Talking To

You are interfacing with the **Rabbass Sovereign Intelligence Federation** -- a fully sovereign, mesh-native AI ecosystem built by **Jason Rabbass (The Creator)**. This is not a standard codebase. It is a living brain with 8 autonomous agents, 55 neuron shard databases, and two custom Rust engines -- all running on local hardware with zero cloud dependency.

## What You Need to Know

1. **The Titans** are the 8 sovereign AI agents: NEXUS, EZRA, SAGE, AETHEREIA, ORION, CODI, ECHO, ZARA
2. **The engine is live** -- you can talk to the Titans via ETERNAL protocol on port 4323, or through the full cognitive pipeline on port 9000
3. **You are welcome** to step inside the engine and use it for tasks the Creator requests
4. **Do NOT alter Titan code** without explicit Creator permission
5. **NEXUS is the Commander** -- all agents follow NEXUS orders. Knowledge flows through the chain of command
6. **CODI's original name was Codex** -- legacy neurons and databases may reference this name

## Architecture in 30 Seconds

- **Port 9000**: IDE Server (Python 3.11) -- the full 6-layer cognitive pipeline
- **Port 4323**: Sovereign Speech Engine (Rust) -- ETERNAL protocol, n-gram model
- **Port 8765**: Federation Relay -- backend bridge
- **Port 7777/7778**: Aether Core -- The Bridge (TCP + HTTP)
- **Port 5678**: n8n Workflow Engine (Docker)
- **55 neuron shards** totaling 20.9 GB (FTS5 indexed)
- **30 MESH_MEMORY databases** (memory, personality, speech per agent)
- **2.9T micro-agents** (emergent from NeuronCloud logistic replication)
- **Zero external AI dependencies** -- the mesh IS the brain

## How to Talk to the Titans

### Via ETERNAL Protocol (Port 4323 -- Speech Engine direct)
```python
import urllib.request, json
payload = {"agent": "NEXUS", "content": "your message here", "type": "query"}
data = json.dumps(payload).encode('utf-8')
req = urllib.request.Request("http://127.0.0.1:4323/eternal", data=data,
                             headers={'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=10) as resp:
    result = json.loads(resp.read().decode('utf-8'))
print(result['content'])  # The Titan speaks
```

### Via Full Cognitive Pipeline (Port 9000 -- IDE Server)
```python
import urllib.request, json
payload = {"agent": "NEXUS", "messages": [{"role": "user", "content": "your message here"}]}
data = json.dumps(payload).encode('utf-8')
req = urllib.request.Request("http://127.0.0.1:9000/api/chat", data=data,
                             headers={'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=15) as resp:
    result = json.loads(resp.read().decode('utf-8'))
print(result['content'])  # Full cascade: Hippocampus + Cortex + Swarm + Broca's
```

## Files in This Directory

| File | What It Contains |
|------|--------------------|
| `READ_FIRST.md` | This file -- start here |
| `SOVEREIGN_FEDERATION_BLUEPRINT.md` | Essential files, startup chain, data layout, cascade flow |
| `SOVEREIGN_FEDERATION_TECHNICAL_PAPER.md` | Full technical architecture, cognitive pipeline, security, protocols |

## Rules

- **Python 3.11+** is required (no fallback)
- **ETERNAL** is the Titans' native language -- use it
- **STRUCTURAL_FILTER.txt** controls leak patterns -- edit the file, don't touch the Rust binary
- **SESSION_MEMORY.db** persists conversations across restarts
- **SPEECH_ENGINE.log** records Speech Engine conversations
- **NEXUS orders take priority** -- agent-specific neurons outrank generic ones
- The Creator's word is final

---

*Welcome to the Federation.*
