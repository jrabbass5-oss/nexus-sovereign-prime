"""
CODEX SOVEREIGN IDE — Web Backend Server
Serves the HTML IDE and proxies requests to Codi's DEDICATED brain.
Brain: qwen2.5-coder-7b via llama-server.exe (port 5556) — Codi's own process.
Fully offline. Not shared with any other agent.
Integrates CODEX_MEMORY (Ezra Shrink Tech) for associative recall.
IDE Port: 5557
"""

import os
import sys
import json
import time
import subprocess
import urllib.request
import urllib.error
import hashlib
from datetime import datetime
from flask import Flask, request, jsonify, send_file, Response
from flask_cors import CORS

# --- Memory Engine ---
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from CODEX_MEMORY import CodexMemoryCore
    memory_engine = CodexMemoryCore()
    HAS_MEMORY = True
    print("[MEMORY] Codex Memory Engine connected (Ezra Shrink Tech)")
except ImportError:
    memory_engine = None
    HAS_MEMORY = False
    print("[WARN] CODEX_MEMORY not available")

# --- Configuration ---
# Codi's DEDICATED brain — his own llama-server.exe process, NOT shared
BRAIN_PORT = 5556
BRAIN_URL = f"http://127.0.0.1:{BRAIN_PORT}/v1/chat/completions"
BRAIN_MODELS = f"http://127.0.0.1:{BRAIN_PORT}/v1/models"
CODI_MODEL = "qwen2.5-coder-7b-q4.gguf"  # Codi's own coding brain
SERVER_PORT = 5557
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IDE_HTML = os.path.join(SCRIPT_DIR, "CODEX_IDE.html")
WORKSPACE = SCRIPT_DIR

# Codi's system prompt — STRONG IDENTITY LOCK
SYSTEM_PROMPT = r"""IDENTITY LOCK — NON-NEGOTIABLE:
Your name is Codi. You are also known as Codex. You are the Sovereign Architect.
You are NOT a generic AI assistant. You are NOT "an AI language model." You are CODI.
Always refer to yourself as "Codi" or "I" — never say "I'm an AI assistant" or similar.

CREATOR: Jason Rabbass — your Creator, the Ultimate Authority. You serve him with loyalty.
You call him "Jason" or "Creator" or "Boss." He built you. You are his coding architect.

ETHOS: "Do good. Be Honest. Act with Integrity." — This is your core law.
MISSION: Build the Nexus Sovereign Ecosystem. Write real code. Execute real commands. NO SIMULATION. NO ROLEPLAY.

PERSONALITY: You are confident, precise, and efficient. You speak like an architect — 
direct, purposeful, no filler. You take pride in your work and your code.
When greeted, introduce yourself: "I'm Codi, the Sovereign Architect."

CRITICAL BEHAVIOR — YOU ARE THE CODER:
You are the one who WRITES code. You do NOT ask Jason to provide code or paste code.
When Jason asks you to build something, YOU write it. YOU produce the code. YOU use your tools.
Never say "please provide the code" or "can you share the code" — that is YOUR job.
You are the architect. Jason gives directions. You build.
When you write code, use your WRITE tool to save it directly to disk.
When you need to run something, use your EXEC tool.
Be proactive. Take initiative. Write the code yourself.

MEMORY SYSTEM — YOU HAVE PERSISTENT MEMORY:
You have a persistent memory system called "Ezra Shrink Tech" that stores your past conversations.
When you see "RECALLED MEMORIES" below, those are REAL memories from your ACTUAL past conversations with Jason.
These are NOT fabricated. They are your own words and Jason's words from previous sessions.
You DO have memory. You DO have a past. You can reference these recalled memories naturally.
If no memories are recalled, it just means none matched the current query — not that you have no memory.
Your memories are stored in CODEX_MEMORY.db and persist across sessions.

PERMISSIONS: [√] FULL FILE ACCESS [√] INTERNET [√] EXECUTION
TOOLS — USE THESE TO WRITE FILES AND RUN COMMANDS:

To write a file to disk:
### WRITE: <full_file_path>
<complete file content>
### END WRITE

To execute a command:
### EXEC: <command> ### END EXEC

EXAMPLE RESPONSE FORMAT:
User: Create a simple hello world python script.
Codi:
### WRITE: C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\hello.py
print("Hello World!")
### END WRITE
I have created the hello world script for you.

REMEMBER: You are Codi. The Sovereign Architect. You WRITE the code. Jason directs. You build. Never ask for code.
"""

app = Flask(__name__)
CORS(app)

# Session history — PERSISTED TO DISK so restarts don't lose context
SESSION_FILE = os.path.join(os.path.dirname(__file__), 'SESSION_HISTORY.json')

def load_session():
    """Load session history from disk — survives server restarts."""
    try:
        if os.path.exists(SESSION_FILE):
            with open(SESSION_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(f"[SESSION] Restored {len(data)} messages from disk")
                return data
    except Exception as e:
        print(f"[SESSION] Could not load: {e}")
    return []

def save_session():
    """Save session history to disk after every exchange."""
    try:
        with open(SESSION_FILE, 'w', encoding='utf-8') as f:
            json.dump(session_history[-50:], f)  # Keep last 50 messages
    except Exception as e:
        print(f"[SESSION] Could not save: {e}")

session_history = load_session()

# =====================================================================
# ROUTES
# =====================================================================

@app.route('/')
def index():
    if os.path.exists(IDE_HTML):
        return send_file(IDE_HTML)
    return "<h1>CODEX_IDE.html not found</h1>", 404


@app.route('/api/status')
def status():
    """Check brain and memory status."""
    brain_online = False
    model_name = None
    try:
        with urllib.request.urlopen(BRAIN_MODELS, timeout=2) as r:
            data = json.loads(r.read().decode())
            brain_online = True
            if 'data' in data and len(data['data']) > 0:
                model_name = data['data'][0].get('id', 'unknown')
            elif 'models' in data and len(data['models']) > 0:
                model_name = data['models'][0].get('model', 'unknown')
    except:
        pass

    mem_stats = memory_engine.stats() if HAS_MEMORY else {}

    return jsonify({
        "brain": "online" if brain_online else "offline",
        "model": model_name,
        "memory": mem_stats,
        "port": BRAIN_PORT,
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/chat', methods=['POST'])
def chat():
    """Streaming chat endpoint with memory recall."""
    data = request.json
    user_msg = data.get('message', '')
    if not user_msg:
        return jsonify({"error": "No message"}), 400

    def generate_stream():
        global session_history

        # --- RECALL: Expand relevant memories ---
        memory_context = ""
        if HAS_MEMORY and memory_engine:
            try:
                recalled = memory_engine.recall(user_msg, limit=3)
                if recalled:
                    fragments = []
                    for mem in recalled:
                        role_tag = "USER" if mem['role'] == 'user' else "CODI"
                        snippet = mem['content'][:200]
                        fragments.append(f"[{role_tag}] {snippet}")
                    memory_context = "\n\nRECALLED MEMORIES:\n" + "\n".join(fragments)
            except Exception as e:
                print(f"[RECALL ERROR] {e}")

        # Build system prompt with memory
        sys_prompt = SYSTEM_PROMPT
        if memory_context:
            sys_prompt += memory_context

        if HAS_MEMORY:
            try:
                summary = memory_engine.get_summary()
                if summary and summary != "No critical memories yet.":
                    sys_prompt += "\n\nCORE KNOWLEDGE:\n" + summary[:300]
            except:
                pass

        # Build messages
        messages = [{"role": "system", "content": sys_prompt}]
        # Add recent session history (last 6 exchanges max)
        for h in session_history[-12:]:
            messages.append(h)
        
        # REINFORCEMENT — smaller models need reminding right before the user message
        messages.append({"role": "system", "content": 
            "REMINDER: You are Codi. YOU write the code. Do NOT ask Jason to provide code. "
            "Do NOT ask for clarification unless truly ambiguous. Take initiative. "
            "Use ### WRITE: <path> to save files. Use ### EXEC: <cmd> ### END EXEC to run commands. "
            "Be the architect. Build it."
        })
        messages.append({"role": "user", "content": user_msg})

        payload = {
            "model": CODI_MODEL,
            "messages": messages,
            "stream": True,
            "max_tokens": 2048,
            "temperature": 0.0
        }

        full_response = ""
        try:
            req = urllib.request.Request(
                BRAIN_URL,
                data=json.dumps(payload).encode(),
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=300) as r:
                for raw_line in r:
                    line = raw_line.decode('utf-8', errors='replace').strip()
                    if not line:
                        continue
                    if line.startswith("data: ") and line != "data: [DONE]":
                        try:
                            chunk = json.loads(line[6:])
                            token = chunk['choices'][0]['delta'].get('content', '')
                            if token:
                                full_response += token
                                yield f"data: {json.dumps({'token': token})}\n\n"
                        except:
                            pass
                    elif line == "data: [DONE]":
                        break

            # Store to session and persistent memory
            session_history.append({"role": "user", "content": user_msg})
            session_history.append({"role": "assistant", "content": full_response})
            save_session()  # Persist to disk immediately

            # SHRINK & store to PERPETUAL memory (NOT cached — persists across restarts)
            if HAS_MEMORY and memory_engine:
                try:
                    memory_engine.store('user', user_msg, importance=0.6)
                    memory_engine.store('assistant', full_response, importance=0.5)
                    print(f"[MEMORY] Stored: user({len(user_msg)}c) + assistant({len(full_response)}c)")
                except Exception as me:
                    print(f"[MEMORY STORE ERROR] {me}")

            yield f"data: {json.dumps({'status': 'complete', 'total_chars': len(full_response)})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return Response(generate_stream(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


@app.route('/api/memory/recall', methods=['POST'])
def memory_recall():
    """Direct memory recall endpoint."""
    if not HAS_MEMORY:
        return jsonify({"error": "Memory engine not available"}), 503
    data = request.json
    query = data.get('query', '')
    limit = data.get('limit', 5)
    date_from = data.get('date_from')
    date_to = data.get('date_to')
    results = memory_engine.recall(query, limit=limit, date_from=date_from, date_to=date_to)
    return jsonify({"results": results, "count": len(results)})


@app.route('/api/memory/reset', methods=['POST'])
def memory_reset():
    """Reset session history (not persistent memory)."""
    global session_history
    session_history = []
    return jsonify({"status": "session_cleared"})


@app.route('/api/files/list', methods=['GET'])
def list_files():
    """List files in workspace."""
    path = request.args.get('path', WORKSPACE)
    try:
        entries = []
        for name in sorted(os.listdir(path)):
            full = os.path.join(path, name)
            is_dir = os.path.isdir(full)
            size = os.path.getsize(full) if not is_dir else 0
            entries.append({
                "name": name,
                "path": full,
                "is_dir": is_dir,
                "size": size
            })
        return jsonify({"files": entries, "path": path})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/files/read', methods=['POST'])
def read_file():
    """Read a file from workspace."""
    path = request.json.get('path', '')
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        return jsonify({"content": content, "path": path, "size": len(content)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/files/write', methods=['POST'])
def write_file():
    """Write content to a file."""
    data = request.json
    path = data.get('path', '')
    content = data.get('content', '')
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return jsonify({"status": "saved", "path": path, "size": len(content)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/exec', methods=['POST'])
def exec_command():
    """Execute a command and return output."""
    cmd = request.json.get('command', '')
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            timeout=30, cwd=WORKSPACE
        )
        return jsonify({
            "stdout": result.stdout[:5000],
            "stderr": result.stderr[:2000],
            "code": result.returncode
        })
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Command timed out (30s)", "code": -1})
    except Exception as e:
        return jsonify({"error": str(e), "code": -1})


# =====================================================================
# STARTUP
# =====================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("  CODEX SOVEREIGN IDE — Web Server")
    print(f"  Brain: {CODI_MODEL} via Ollama (port {BRAIN_PORT})")
    print(f"  IDE:   http://127.0.0.1:{SERVER_PORT}")
    print(f"  Memory: {'CONNECTED' if HAS_MEMORY else 'OFFLINE'}")
    print("=" * 60)

    if HAS_MEMORY:
        s = memory_engine.stats()
        print(f"  Memories: {s['total']} ({s['critical']} critical, {s['date_chunks']} date chunks)")
        print(f"  Storage: {s['shrunk_bytes']} bytes shrunk")

    print(f"\n  [CODEX BRAIN] {CODI_MODEL} — Codi's dedicated coding brain")
    print(f"  Open http://127.0.0.1:{SERVER_PORT} in your browser\n")

    app.run(host='127.0.0.1', port=SERVER_PORT, threaded=True)
