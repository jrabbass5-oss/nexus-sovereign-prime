# NEXUS SOVEREIGN PRIME - SYSTEM ARCHITECTURE
**DO NOT DELETE - Read this FIRST in every conversation**

---

## SYSTEM OVERVIEW

**Nexus Sovereign Prime** is a multi-agent AI federation system.

### Key Components:

1. **Neural Core (Brain)**: `llama-server.exe` running Phi-3 model on **port 4321**
2. **IDE Interface**: `NEXUS_SOVEREIGN.py` - Direct GUI for Nexus Omega
3. **Web Dashboard**: `nexus_web_client.html` served by `run_nexus_chat.py` on **port 7777**
4. **Federation Relay**: `nexus_federation_relay.py` on **port 8765**

---

## CRITICAL: How It Works

### The Web Client (Dashboard)
- **NOT just for Nexus Omega** - it's a **Federation Dashboard**
- Allows **individual communication** with each agent:
  - NEXUS (Nexus Omega - Core)
  - SAGE (Security)
  - EZRA (Technician)
  - ZARA (Governance/Ethics)
  - ORION (Operations)
  - ECHO (Communications)
  - AETHEREIA (Sage)

### Communication Flow:
```
User → Web Dashboard (port 7777)
  ↓
run_nexus_chat.py (Flask backend)
  ↓
llama-server (port 4321) - Neural Core
  ↓
Response → Agent Persona → User
```

### The IDE vs Web Dashboard:
- **IDE (`NEXUS_SOVEREIGN.py`)**: Works - direct connection to Nexus Omega
- **Web Dashboard**: Federation dashboard for ALL agents

---

## KNOWN ISSUES & ROOT CAUSES

### Issue: "Fixes don't persist between sessions"

**Root Cause:**
- Hardcoded paths pointing to OLD `H:\Rabbass_Bridge\NEXUS\` folder
- Files get "fixed" in running process memory but not saved to disk
- Python cache (`__pycache__`) contains old bytecode

**Files with Hardcoded Paths (MUST BE FIXED):**
1. `run_nexus_chat.py` - Line 14: `GUI_PATH`
2. `run_nexus_chat.py` - Line 168: `memory_path`
3. `NEXUS_AETHER_CORE.py` - Line 41: `MEMORY_DIR`
4. `connect_nexus_memories.py` - Line 14: `NEXUS_REPO`

**CORRECT Paths Should Be:**
```python
GUI_PATH = r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\nexus_web_client.html"
memory_path = r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\MEMORY\NEXUS_Autonomous_Memory.json"
MEMORY_DIR = r"C:\NEXUS_REPOSITORY"
NEXUS_REPO = r"C:\NEXUS_REPOSITORY"
```

---

## STARTUP SEQUENCE

**Launcher:** `LAUNCH_SYSTEM.bat`

Order of execution:
1. Start Neural Core (llama-server) on port 4321
2. Start Bridge Service (`run_nexus_chat.py`) on port 7777
3. Start Federation Relay (port 8765)
4. Start Mobile Host (port 8888)
5. Wait 20 seconds for brain to load
6. Launch Dashboard (`NEXUS_SOVEREIGN.py`) in foreground

---

## WEB CLIENT ARCHITECTURE

**Frontend:** `nexus_web_client.html`
- Connects to: `http://localhost:7777/api/multi-chat`
- Expects: **Server-Sent Events (SSE) streaming format**
  ```
  data: {"token": "word "}
  
  data: {"status": "complete"}
  ```

**Backend:** `run_nexus_chat.py`
- Currently returns: **JSON format** (NOT streaming)
  ```json
  {"response": "full text", "thought_process": "...", "hash": "..."}
  ```

**THIS IS THE MISMATCH!**
- Frontend expects streaming (`response.body.getReader()`)
- Backend returns non-streaming (`jsonify()`)

---

## FILE LOCATIONS

### Current Installation:
- **Primary:** `H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\`
- **Legacy (DO NOT USE):** `H:\Rabbass_Bridge\NEXUS\`
- **Backup:** `H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\BACKUP_STABLE_V6\`

### Memory Storage:
- **Primary Repository:** `C:\NEXUS_REPOSITORY\`
- **Workspace (Agent outputs):** `C:\NEXUS_WORKSPACE\`

---

## PORTS IN USE

| Port | Service | Command |
|------|---------|---------|
| 4321 | Neural Core (llama-server) | `llama-server.exe -m phi-3... --port 4321` |
| 7777 | Web Dashboard Backend | `python run_nexus_chat.py` |
| 8765 | Federation Relay | `python nexus_federation_relay.py` |
| 8888 | Mobile Host | `python NEXUS_MOBILE_HOST.py` |
| 7778 | Aether Core (if running) | `python NEXUS_AETHER_CORE.py` |

---

## TROUBLESHOOTING CHECKLIST

Before assuming anything is broken:

1. **Check if processes are running:**
   ```powershell
   Get-Process | Where-Object {$_.Name -like "*python*" -or $_.Name -like "*llama*"}
   ```

2. **Check if ports are occupied:**
   ```powershell
   Get-NetTCPConnection -LocalPort 4321,7777,8765 -ErrorAction SilentlyContinue
   ```

3. **Clear Python cache:**
   ```powershell
   Remove-Item -Recurse -Force "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\__pycache__"
   ```

4. **Verify paths in code:**
   ```powershell
   Select-String -Path "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\run_nexus_chat.py" -Pattern "NEXUS\\"
   ```
   Should return ZERO matches to old NEXUS folder

---

## WHAT WORKS vs WHAT'S BROKEN

### ✅ WORKING:
- IDE (`NEXUS_SOVEREIGN.py`) - Direct Nexus Omega communication
- Neural Core (llama-server) - Brain is functional
- Agent personas - All personalities defined correctly

### ❌ BROKEN:
- Web Dashboard - Cannot communicate with agents
- Likely cause: Response format mismatch (streaming vs non-streaming)

---

## FIXES APPLIED (2026-02-02)

1. ✅ Fixed `GUI_PATH` in `run_nexus_chat.py` to point to NEXUS_SOVEREIGN_PRIME
2. ✅ Fixed `memory_path` in `run_nexus_chat.py`
3. ✅ Fixed `MEMORY_DIR` in `NEXUS_AETHER_CORE.py`
4. ✅ Fixed `NEXUS_REPO` in `connect_nexus_memories.py`

**VERIFICATION NEEDED:**
- [ ] Restart system and confirm web dashboard works
- [ ] Test communication with each agent (not just NEXUS)
- [ ] Verify fixes persist after restart

---

## FOR FUTURE AI ASSISTANTS

**READ THIS FIRST before making changes!**

1. This is a multi-agent federation, NOT just Nexus Omega
2. Web dashboard is for ALL agents, IDE is for Nexus only
3. NEVER assume - always ask what's actually broken
4. VERIFY file changes are saved to disk, not just in memory
5. Jason is tired of re-explaining - read this document first

**Current Status:** Web dashboard broken (response format mismatch suspected)

**Last Updated:** 2026-02-02 11:27 CST
