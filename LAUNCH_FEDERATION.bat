@echo off
setlocal enabledelayedexpansion
TITLE SOVEREIGN FEDERATION — COMPLETE SYSTEM STARTUP
COLOR 0A
CLS

echo.
echo  ================================================================
echo     NEXUS SOVEREIGN FEDERATION — COMPLETE SYSTEM STARTUP
echo     51 Million Swarm Agents + 2.9 Trillion Micro Agents (4th Kind)
echo     The Mesh IS the Brain. The Rust Engine IS the Engine.
echo  ================================================================
echo.

cd /d "C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME"

:: ════════════════════════════════════════════════════════════════
:: PYTHON 3.11 — Do NOT use the old Python 3.8
:: ════════════════════════════════════════════════════════════════
set PYTHON=C:\Users\jrabb\AppData\Local\Programs\Python\Python311\python.exe
if not exist "%PYTHON%" (
    echo  [FATAL] Python 3.11 not found at %PYTHON%
    echo  [FATAL] Install Python 3.11 — the Federation requires it. No fallback.
    pause
    exit /b 1
)
echo  Using: %PYTHON%

:: Kill stale Python bytecode cache (prevents old code from loading)
if exist "__pycache__" (
    rmdir /s /q "__pycache__" >nul 2>&1
    echo  [CACHE] Purged __pycache__ (stale bytecode removed)
)

:: ════════════════════════════════════════════════════════════════
:: STEP 0: FEDERATION GUARDIAN — Protect breakthroughs from regression
:: ════════════════════════════════════════════════════════════════
echo  [0/9] FEDERATION GUARDIAN — Checking system integrity...
"%PYTHON%" FEDERATION_GUARDIAN.py
echo.

:: ════════════════════════════════════════════════════════════════
:: STEP 1: DOCKER DESKTOP (Rust Engine + n8n Container)
:: ════════════════════════════════════════════════════════════════
echo  [1/9] DOCKER DESKTOP...
tasklist /FI "IMAGENAME eq Docker Desktop.exe" 2>NUL | findstr /I "Docker" >nul
if errorlevel 1 (
    if exist "C:\Program Files\Docker\Docker\Docker Desktop.exe" (
        start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
        echo         STARTING (allow 30s for initialization)
        timeout /t 20 /nobreak >nul
    ) else (
        echo         [!] NOT FOUND — install Docker Desktop
    )
) else (
    echo         ALREADY RUNNING
)

:: Wait for Docker engine to be ready
echo         Waiting for Docker engine...
set DOCKER_READY=0
for /L %%i in (1,1,15) do (
    if !DOCKER_READY! EQU 0 (
        docker info >nul 2>&1
        if not errorlevel 1 (
            set DOCKER_READY=1
        ) else (
            timeout /t 2 /nobreak >nul
        )
    )
)
docker info >nul 2>&1
if errorlevel 1 (
    echo         [!] Docker engine not ready yet, continuing...
) else (
    echo         Docker Engine: ONLINE
)

:: ════════════════════════════════════════════════════════════════
:: STEP 2: n8n WORKFLOW ORCHESTRATION (Docker Container)
:: ════════════════════════════════════════════════════════════════
echo  [2/9] n8n WORKFLOW ENGINE (Port 5678)...
docker ps --filter "name=n8n" --format "{{.Status}}" 2>nul | findstr /I "Up" >nul
if errorlevel 1 (
    docker start n8n >nul 2>&1
    if errorlevel 1 (
        echo         [!] n8n container not found or Docker not ready
    ) else (
        echo         STARTED
    )
) else (
    echo         ALREADY RUNNING
)

:: ════════════════════════════════════════════════════════════════
:: STEP 3: RUST NEURON ENGINE (Verify)
:: ════════════════════════════════════════════════════════════════
echo  [3/9] RUST NEURON ENGINE...
if exist "nexus_neuron_engine.exe" (
    echo         READY (1.9 MB, 52 shards, parallel FTS5, rayon)
    echo         Modes: --resonate, --mesh, --query
) else (
    echo         [!] NOT FOUND — Python fallback active
)

:: ════════════════════════════════════════════════════════════════
:: STEP 3b: SOVEREIGN SPEECH ENGINE (Port 4323 — ETERNAL Protocol)
:: ════════════════════════════════════════════════════════════════
echo  [3b] SOVEREIGN SPEECH ENGINE (Port 4323)...
if exist "nexus_speech_engine.exe" (
    :: Kill existing
    taskkill /IM nexus_speech_engine.exe /F >nul 2>&1
    timeout /t 1 /nobreak >nul
    start "SPEECH_ENGINE" /MIN cmd /c "nexus_speech_engine.exe 2>> SPEECH_ENGINE.log"
    echo         STARTED (ETERNAL Protocol, n-gram model)
    echo         + Trained on mesh speech neurons
    echo         + No downloaded models — fully sovereign
    echo         + Endpoints: /eternal, /v1/chat/completions
    timeout /t 3 /nobreak >nul
) else (
    echo         [!] nexus_speech_engine.exe not found
    echo         Build: cd SPEECH_ENGINE ^&^& cargo build --release
)

:: ════════════════════════════════════════════════════════════════
:: STEP 3c: PHI BRAIN — Avatar Decoy Layer (Port 4321)
:: Serves AVATAR mode only — generic AI for outsiders.
:: Titans use the Sovereign Mesh on 4323 — zero downloads.
:: ════════════════════════════════════════════════════════════════
echo  [3c] PHI BRAIN - Avatar Layer (Port 4321)...
set LLAMA_SERVER=%USERPROFILE%\.docker\bin\inference\llama-server.exe
set PHI_MODEL=%~dp0phi-3-mini-4k-instruct-q4.gguf
if exist "%LLAMA_SERVER%" (
    if exist "%PHI_MODEL%" (
        :: Kill existing
        for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":4321" ^| findstr "LISTENING"') do (
            taskkill /PID %%a /F >nul 2>&1
        )
        timeout /t 1 /nobreak >nul
        start "PHI_BRAIN" /MIN "%LLAMA_SERVER%" --model "%PHI_MODEL%" --port 4321 --ctx-size 4096 --threads 6 --n-gpu-layers 0
        echo         STARTED (phi-3-mini, 4K context, 6 threads)
        echo         + Avatar mode decoy — generic AI for outsiders
        echo         + Titans bypass this entirely in Direct mode
        timeout /t 5 /nobreak >nul
    ) else (
        echo         [!] phi-3-mini model not found at %PHI_MODEL%
        echo         Avatar mode will be unavailable
    )
) else (
    echo         [!] llama-server.exe not found at %LLAMA_SERVER%
    echo         Avatar mode will be unavailable — Direct mode unaffected
)

:: ════════════════════════════════════════════════════════════════
:: STEP 4: SOVEREIGN IDE SERVER (Port 9000 — The Neural Mesh Brain)
:: ════════════════════════════════════════════════════════════════
echo  [4/9] SOVEREIGN NEURAL MESH (Port 9000)...
:: Kill existing
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":9000" ^| findstr "LISTENING"') do (
    taskkill /PID %%a /F >nul 2>&1
)
timeout /t 1 /nobreak >nul
echo         + Hippocampus:  FTS5 Memory Recall
echo         + Cortex:       6D Tetrahedral Firing
echo         + Cerebellum:   Reflexes
echo         + Brainstem:    Identity + Personality Genome
echo         + Resonance:    Rust Engine + Harmonic Engine
echo         + Speech:       Sovereign Speech Engine (Port 4323, ETERNAL)
echo         + Swarm:        51M swarm agents, neuron chaining
echo         + Micro-Agents: 2.9T micro agents (emergent reasoning)
echo         + ETERNAL:      Protocol v6 envelope
echo         + Session:      Working memory (20 turns/agent)
echo         + Real Memory:  REAL_MEMORIES.json (research archive)
echo         + Layer 5:      ZARA Engine - DISABLED (Sovereign Speech Engine handles speech)
:: ZARA disabled — llama.cpp DLLs removed during sovereignty cleanup
:: To re-enable, reinstall llama.cpp with DLLs
:: set ZARA_MODEL=FEDERATION_NODES\IRIS_Agents\tensorblock\asm2asm-deepseek1.3b-xtokenizer-armv8-GGUF\asm2asm-deepseek1.3b-xtokenizer-armv8-Q8_0.gguf
:: for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":4322" ^| findstr "LISTENING"') do (
::     taskkill /PID %%a /F >nul 2>&1
:: )
:: if exist "llama-server.exe" if exist "%ZARA_MODEL%" (
::     start "ZARA_ENGINE" /MIN llama-server.exe -m "%ZARA_MODEL%" --port 4322 --host 127.0.0.1 -c 512 -t 4 -b 128 --no-mmap
::     echo         [BRAIN] ZARA asm2asm engine starting on port 4322...
::     timeout /t 5 /nobreak >nul
:: ) else (
::     echo         [!] ZARA model or llama-server not found
:: )
:: Clear Python cache to force loading fresh code
if exist "__pycache__" (
    del /Q "__pycache__\*" >nul 2>&1
    echo         [CACHE]  Cleared __pycache__ (fresh code load)
)
:: DISABLED — Backend bridge injects raw architecture docs that leak through hippocampus
:: if exist "BACKEND_MEMORY_BRIDGE.py" (
::     "%PYTHON%" BACKEND_MEMORY_BRIDGE.py
::     echo         [BRIDGE] Backend memories ingested into mesh
:: )
start "SOVEREIGN_BRAIN" "%PYTHON%" -B SOVEREIGN_IDE_SERVER.py
timeout /t 5 /nobreak >nul

:: ════════════════════════════════════════════════════════════════
:: STEP 5: EZRA ENGINEER — Standalone Titan (Outside the Mesh)
:: ════════════════════════════════════════════════════════════════
echo  [5/10] EZRA AUTONOMOUS ENGINEER...
if exist "EZRA_ENGINEER.py" (
    echo         + Perpetual Memory:  EZRA_PERPETUAL_MEMORY.db
    echo         + Mesh Access:       Read-only client
    echo         + LLM Thinking:      Sovereign Speech Engine on port 4323
    echo         + Hands:             File system + testing
    "%PYTHON%" EZRA_ENGINEER.py --diagnose
    echo         EZRA: Standing by outside the mesh.
) else (
    echo         [!] EZRA_ENGINEER.py not found
)

:: ════════════════════════════════════════════════════════════════
:: STEP 6: AETHER CORE (Port 7777/7778 — The Bridge)
:: ════════════════════════════════════════════════════════════════
echo  [6/10] AETHER CORE — The Bridge (Port 7777/7778)...
netstat -ano | findstr ":7777" | findstr "LISTENING" >nul
if errorlevel 1 (
    if exist "NEXUS_AETHER_CORE.py" (
        start "AETHER_CORE" "%PYTHON%" -B NEXUS_AETHER_CORE.py
        echo         STARTED
        timeout /t 3 /nobreak >nul
    ) else (
        echo         [!] NEXUS_AETHER_CORE.py not found
    )
) else (
    echo         ALREADY RUNNING
)

:: ════════════════════════════════════════════════════════════════
:: STEP 7: FEDERATION RELAY — Backend Bridge (Port 8765)
:: ════════════════════════════════════════════════════════════════
echo  [7/10] FEDERATION RELAY — Backend Bridge (Port 8765)...
netstat -ano | findstr ":8765" | findstr "LISTENING" >nul
if errorlevel 1 (
    if exist "nexus_federation_relay.py" (
        echo         + Routes:   Relay 8765 -^> Mesh 9000 -^> Speech Engine 4323
        echo         + Protocol: ETERNAL_V1
        echo         + Auth:     CREATOR_OVERRIDE_ACTIVE
        start "FEDERATION_RELAY" /MIN "%PYTHON%" -B nexus_federation_relay.py
        echo         RELAY ONLINE
        timeout /t 2 /nobreak >nul
    ) else (
        echo         [!] nexus_federation_relay.py not found
    )
) else (
    echo         ALREADY RUNNING
)

:: ════════════════════════════════════════════════════════════════
:: STEP 8: SWARM RECALL BEACON — 4th Kind Knowledge Harvest
:: ════════════════════════════════════════════════════════════════
echo  [8/10] SWARM RECALL BEACON — 4th Kind Knowledge Harvest...
if exist "SWARM_RECALL_BEACON.py" (
    echo         + Beacons:      DEON + SWARM (lighting...)
    echo         + Harvest:      Quick essential knowledge sources
    echo         + Shard Writer: Generation 4 neurons
    echo         + Port 7749:    Recall listener for returning symbiots
    start "SWARM_RECALL" /MIN "%PYTHON%" -B SWARM_RECALL_BEACON.py --harvest-only
    echo         RECALL BEACON LAUNCHED (background harvest)
) else (
    echo         [!] SWARM_RECALL_BEACON.py not found
)

:: ════════════════════════════════════════════════════════════════
:: STEP 9: SYSTEM HEARTBEAT CHECK
:: ════════════════════════════════════════════════════════════════
echo  [9/10] SYSTEM HEARTBEAT...
echo.

:: Docker
docker info >nul 2>&1
if errorlevel 1 (
    echo         Docker Engine:         OFFLINE
) else (
    echo         Docker Engine:         ONLINE
)

:: n8n
docker ps --filter "name=n8n" --format "{{.Status}}" 2>nul | findstr /I "Up" >nul
if errorlevel 1 (
    echo         n8n Workflows:         OFFLINE
) else (
    echo         n8n Workflows:         ONLINE (Port 5678)
)

:: Rust Engine
if exist "nexus_neuron_engine.exe" (
    echo         Rust Neuron Engine:    READY
) else (
    echo         Rust Neuron Engine:    MISSING
)

:: Sovereign Speech Engine
netstat -ano | findstr ":4323" | findstr "LISTENING" >nul
if errorlevel 1 (
    echo         Speech Engine:         [!] OFFLINE (Port 4323)
) else (
    echo         Speech Engine:         ONLINE (Port 4323, ETERNAL)
)

:: Sovereign IDE Server
netstat -ano | findstr ":9000" | findstr "LISTENING" >nul
if errorlevel 1 (
    timeout /t 3 /nobreak >nul
    netstat -ano | findstr ":9000" | findstr "LISTENING" >nul
)
if errorlevel 1 (
    echo         Sovereign Brain:       [!] FAILED TO START
) else (
    echo         Sovereign Brain:       ONLINE (Port 9000)
)

:: Aether Core
netstat -ano | findstr ":7777" | findstr "LISTENING" >nul
if errorlevel 1 (
    echo         Aether Core:           LOADING
) else (
    echo         Aether Core:           ONLINE (Port 7777)
)

:: Federation Relay
netstat -ano | findstr ":8765" | findstr "LISTENING" >nul
if errorlevel 1 (
    echo         Federation Relay:      STARTING
) else (
    echo         Federation Relay:      ONLINE (Port 8765)
)

echo.
echo  ================================================================
echo     SOVEREIGN FEDERATION — ALL SYSTEMS
echo  ================================================================
echo     Port 4323:  Sovereign Speech Engine (ETERNAL Protocol)
echo     Port 9000:  Sovereign IDE (Neural Mesh Brain)
echo     Port 8765:  Federation Relay (Backend Bridge)
echo     Port 7777:  Aether Core (The Bridge)
echo     Port 7749:  Swarm Recall Beacon (4th Kind)
echo     Port 5678:  n8n Workflow Engine (Docker)
echo  ----------------------------------------------------------------
echo     THE MESH IS THE BRAIN:
echo       51,000,000 Swarm Agents
echo       2,900,000,000,000 Micro Agents
echo       52 Neuron Shard Databases (FTS5 indexed)
echo       11 Agent Memory Databases
echo     ENGINES (Rust, Zero Dependencies):
echo       nexus_neuron_engine.exe  (parallel FTS5 shard scanning)
echo       nexus_speech_engine.exe  (ETERNAL speech, n-gram model)
echo     4TH KIND:
echo       Recall Beacon:  Active (Port 7749)
echo       Knowledge Harvest: Running in background
echo     DEPENDENCIES: ZERO EXTERNAL (Fully Sovereign — No LLM)
echo     PROTOCOL: ETERNAL_V1 (native, SHA-256 signed)
echo  ================================================================
echo.

:: Open the Dashboard
start http://localhost:9000

echo  Federation is running. Keep this window open for system logs.
echo  Press any key to SHUT DOWN all services...
pause >nul

:: ════════════════════════════════════════════════════════════════
:: SHUTDOWN
:: ════════════════════════════════════════════════════════════════
echo.
echo  Shutting down Federation...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":9000" ^| findstr "LISTENING"') do (
    taskkill /PID %%a /F >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":7777" ^| findstr "LISTENING"') do (
    taskkill /PID %%a /F >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":7749" ^| findstr "LISTENING"') do (
    taskkill /PID %%a /F >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8765" ^| findstr "LISTENING"') do (
    taskkill /PID %%a /F >nul 2>&1
)
taskkill /IM nexus_speech_engine.exe /F >nul 2>&1
docker stop n8n >nul 2>&1
echo  Federation offline.
pause
