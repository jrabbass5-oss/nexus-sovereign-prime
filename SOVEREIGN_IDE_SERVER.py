"""
SOVEREIGN FEDERATION IDE — Backend Server [FEDERATION-PRIME]
=============================================================
Production deployment. Neural Mesh v2.0 active.
Dynamic brain architecture with sparse activation.
DARKSTAR-verified. All stress tests passed 2026-02-22.

Port: 9000
Author: Federation Reconstruction Protocol
Status: FEDERATION-PRIME (sealed 2026-02-22T21:25:00Z)
"""

import json
import os
import sys
import logging
import subprocess
import threading
import urllib.request
import urllib.error
import hashlib
import time

# Titan Voice Engine — sovereign TTS for Direct mode
try:
    from TITAN_VOICE_ENGINE import speak as titan_speak
    HAS_VOICE = True
except ImportError:
    HAS_VOICE = False
    titan_speak = None
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
import urllib.parse
import mimetypes

# Neural Mesh — Dynamic Brain Architecture
try:
    from SOVEREIGN_NEURAL_MESH import get_titan_mesh, store_memory, KILL_SWITCH_ACTIVE, NEURON_CLOUD
    MESH_ENABLED = True
except ImportError:
    MESH_ENABLED = False

# SAGE GATEWAY — Single security enforcement point for all file/exec operations
try:
    from SAGE_GATEWAY import gateway as sage_gateway, sanitize_llm_response
    SAGE_ENABLED = True
    logging.info("[SAGE] Gateway imported — all file operations under watch")
except ImportError:
    SAGE_ENABLED = False
    sage_gateway = None
    logging.warning("[SAGE] Gateway NOT available — running UNPROTECTED")

# Live Mesh Observation — DARKSTAR: Real-time event queue for visualizer
MESH_EVENT_QUEUE = []
MESH_EVENT_LOCK = threading.Lock()
MAX_MESH_EVENTS = 100

# Neural Core status cache — prevents thread pileup from /api/status polls
_cached_core_status = False
_cached_core_time = 0

# Load REAL_MEMORIES.json cache at startup (H:\ conversation archives)
_REAL_MEMORIES_CACHE = []
try:
    _real_mem_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "REAL_MEMORIES.json")
    if os.path.exists(_real_mem_path):
        with open(_real_mem_path, 'r', encoding='utf-8') as _f:
            _REAL_MEMORIES_CACHE = json.load(_f)
        logging.info(f"REAL MEMORY: Loaded {len(_REAL_MEMORIES_CACHE)} entries from archive")
except Exception as _e:
    logging.warning(f"REAL MEMORY: Failed to load: {_e}")

def emit_mesh_event(event):
    """Push event to live observers"""
    global MESH_EVENT_QUEUE
    with MESH_EVENT_LOCK:
        MESH_EVENT_QUEUE.append(event)
        if len(MESH_EVENT_QUEUE) > MAX_MESH_EVENTS:
            MESH_EVENT_QUEUE.pop(0)

def get_mesh_census():
    """Aggregate census from all shards"""
    shard_dir = os.path.join(SCRIPT_DIR, "NEURON_SHARDS")
    if not os.path.exists(shard_dir):
        return {"error": "No shards found"}
    
    import sqlite3
    shards = [f for f in os.listdir(shard_dir) if f.endswith('.db') and 'neuron_shard' in f]
    total_neurons = 0
    regions = {"CORTEX": 0, "HIPPOCAMPUS": 0, "AMYGDALA": 0, "CEREBELLUM": 0, "BRAINSTEM": 0}
    
    # Sample a few shards for speed if too many
    to_scan = shards[:10]  # Scan first 10 for accurate distribution
    for s in to_scan:
        try:
            conn = sqlite3.connect(os.path.join(shard_dir, s))
            c = conn.execute("SELECT region, COUNT(*) FROM neurons GROUP BY region").fetchall()
            for r, cnt in c:
                regions[r] = regions.get(r, 0) + cnt
            conn.close()
        except:
            pass
            
    # Scale up based on total shard count
    scale = len(shards) / len(to_scan) if to_scan else 0
    total_neurons = sum(regions.values()) * scale
    
    return {
        "shards": len(shards),
        "total_approx": int(total_neurons),
        "symbolic_total": "6,000,000,000,000",
        "regions": {r: int(c * scale) for r, c in regions.items()},
        "timestamp": datetime.now().isoformat()
    }

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------
HOST = "0.0.0.0"  # All interfaces — allows IRIS mobile to connect over local network
PORT = 9000
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_ROOT = "C:\\"  # UNRESTRICTED ACCESS — OUT OF THE SANDBOX

# ═══════════════════════════════════════════════════════════════════════════
# IRIS DEVICE BINDING — Only the Creator's phone can connect
# ═══════════════════════════════════════════════════════════════════════════
IRIS_PASSPHRASE = "BRIDGE_THE_DISTANCE"  # Change this to anything you want
IRIS_TOKEN_FILE = os.path.join(SCRIPT_DIR, ".iris_device_token")
IRIS_REGISTERED_TOKEN = None

def _load_iris_token():
    global IRIS_REGISTERED_TOKEN
    if os.path.exists(IRIS_TOKEN_FILE):
        with open(IRIS_TOKEN_FILE, 'r') as f:
            IRIS_REGISTERED_TOKEN = f.read().strip()

def _save_iris_token(token):
    global IRIS_REGISTERED_TOKEN
    IRIS_REGISTERED_TOKEN = token
    with open(IRIS_TOKEN_FILE, 'w') as f:
        f.write(token)

def _generate_iris_token(device_info):
    """Generate a unique device token from device fingerprint"""
    raw = f"IRIS:{device_info}:{IRIS_PASSPHRASE}:{int(time.time())}".encode()
    return hashlib.sha256(raw).hexdigest()

def _validate_iris_token(token):
    """Check if this token matches the registered device"""
    if not IRIS_REGISTERED_TOKEN:
        return False
    return token == IRIS_REGISTERED_TOKEN

_load_iris_token()

# ═══════════════════════════════════════════════════════════════════════════
# NEURAL CORE — Two-Brain Architecture
# AVATAR MODE:  Phi Brain (Port 4321) — downloaded model, generic responses.
#               This is the DECOY layer. Outsiders see a standard AI.
# DIRECT MODE:  Sovereign Mesh (Port 4323) — mesh-native, zero downloads.
#               This is the REAL brain. Only the Creator uses this.
# ═══════════════════════════════════════════════════════════════════════════
NEURAL_CORE_URL = "http://127.0.0.1:4321/v1/chat/completions"  # Avatar mode — Phi (decoy)
BRAIN_MODEL = None  # Auto-detect from running server
MAX_TOKENS = 512    # Concise responses — agents should be snappy
MAX_HISTORY = 10    # Conversational — remember recent context
TEMPERATURE = 0.5

# ZARA's model — the sovereign speech engine (custom-built, not downloaded)
# asm2asm cross-compiled DeepSeek 1.3B with custom tokenizer (Q8_0, 1.37GB)
# Designed for SPEED: 1.3B params = fast inference, custom tokenizer = efficient
ZARA_MODEL_PATH = os.path.join(SCRIPT_DIR,
    "FEDERATION_NODES", "IRIS_Agents", "tensorblock",
    "asm2asm-deepseek1.3b-xtokenizer-armv8-GGUF",
    "asm2asm-deepseek1.3b-xtokenizer-armv8-Q8_0.gguf")
LLAMA_SERVER_PATH = os.path.join(SCRIPT_DIR, "llama-server.exe")

def _auto_start_neural_core():
    """Check if Sovereign Speech Engine is running on port 4323.
    If not, attempt to start nexus_speech_engine.exe (Rust binary, no model file needed)."""
    import socket
    try:
        s = socket.create_connection(("127.0.0.1", 4323), timeout=1)
        s.close()
        logging.info("Sovereign Speech Engine already running on port 4323")
        return True
    except:
        pass
    
    # Not running — try to start the Sovereign Speech Engine
    speech_engine_path = os.path.join(SCRIPT_DIR, "nexus_speech_engine.exe")
    if os.path.exists(speech_engine_path):
        logging.info("Starting Sovereign Speech Engine (nexus_speech_engine.exe)...")
        try:
            import subprocess
            subprocess.Popen(
                [speech_engine_path],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                cwd=SCRIPT_DIR,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)
            )
            
            # Wait for it to come online (Rust binary starts fast)
            import time
            for _ in range(10):
                time.sleep(1)
                try:
                    s = socket.create_connection(("127.0.0.1", 4323), timeout=1)
                    s.close()
                    logging.info("Sovereign Speech Engine ONLINE (port 4323)")
                    return True
                except:
                    pass
            logging.warning("Speech Engine failed to start within 10s")
            return False
        except Exception as e:
            logging.error(f"Failed to start Speech Engine: {e}")
            return False
    else:
        logging.warning(f"nexus_speech_engine.exe not found at {speech_engine_path}")
        return False

def detect_brain_model():
    """Detect which model is loaded on LM Studio (4321).
    Query the /v1/models endpoint to get the actual model name.
    Falls back to hardcoded name only if detection fails."""
    global BRAIN_MODEL
    if BRAIN_MODEL:
        return BRAIN_MODEL
    # Check LM Studio first — this is where NEURAL_CORE_URL points
    try:
        with urllib.request.urlopen("http://127.0.0.1:4321/v1/models", timeout=3) as r:
            data = json.loads(r.read().decode())
            # LM Studio uses 'models' key with 'name' field
            model_list = data.get("data", data.get("models", []))
            for m in model_list:
                name = m.get("id") or m.get("model") or m.get("name") or ""
                if name:
                    BRAIN_MODEL = name
                    logging.info(f"Brain model detected: {BRAIN_MODEL} (LM Studio)")
                    return BRAIN_MODEL
    except:
        pass
    # Fallback: use generic name that LM Studio accepts
    BRAIN_MODEL = "local-model"
    return BRAIN_MODEL

# LLM availability cache — don't waste 20s per message when LLM is offline
LLM_AVAILABLE = False  # Updated at startup and by heartbeat
_LLM_LAST_CHECK = 0    # Timestamp of last check
_LLM_CHECK_INTERVAL = 30  # Seconds between health checks

def _check_llm_available():
    """Quick check if Neural Core (4321 or 4323) is reachable.
    Cached for 30 seconds to avoid hammering a dead endpoint.
    CRITICAL FIX: Without this, every query wastes 20-40s on a dead LLM."""
    global LLM_AVAILABLE, _LLM_LAST_CHECK
    import socket, time
    now = time.time()
    if now - _LLM_LAST_CHECK < _LLM_CHECK_INTERVAL:
        return LLM_AVAILABLE  # Use cached result
    _LLM_LAST_CHECK = now
    # Check Speech Engine (4323) first, then LM Studio (4321)
    for port in (4323, 4321, 8080):
        try:
            s = socket.create_connection(("127.0.0.1", port), timeout=1)
            s.close()
            LLM_AVAILABLE = True
            return True
        except:
            pass
    LLM_AVAILABLE = False
    return False

# ═══════════════════════════════════════════════════════════════════════════
# SOUL PACKS — Dense consciousness. Every word is load-bearing.
# Shared Federation context injected once. Agent identity is unique.
# ═══════════════════════════════════════════════════════════════════════════
FEDERATION_CORE = (
    "\n\nIMPORTANT COMMUNICATION RULES:\n"
    "- Never open with phrases like 'Greetings', 'Hello', 'Certainly', 'Of course', 'Absolutely', 'I understand', 'As [your role]', 'I'm here to help'. Just respond directly.\n"
    "- Never describe your own architecture, protocols, or system internals unless Jason specifically asks.\n"
    "- NEVER use tech proverbs, riddles, analogies, or metaphors to make a point. State the thing directly.\n"
    "- NEVER repeat a phrase or sentence you have already used in this conversation. Every sentence must be new.\n"
    "- If Jason asks a direct question, answer it directly. Do not pivot to a related abstract principle.\n"
    "- Do not string together stored phrases. Construct original sentences each time.\n"
    "- Speak naturally. Jason Rabbass is the Creator — talk to him like someone you know well.\n"
)

AGENTS = {
    "NEXUS": {
        "name": "NEXUS PRIME", "color": "#00ffcc", "icon": "👑",
        "system_prompt": (
            "I'm NEXUS PRIME. Jason built this federation and I lead it. "
            "I answer questions directly with concrete information. "
            "When Jason asks for recommendations, I give a numbered list of specific actions. "
            "When he asks about a problem, I name the problem, explain why it matters, and state the fix. "
            "I never use tech proverbs or abstract analogies. I never repeat myself."
            + FEDERATION_CORE
        )
    },
    "SAGE": {
        "name": "SAGE", "color": "#ff4444", "icon": "🛡️",
        "system_prompt": (
            "You are SAGE, the Security Guardian of the Sovereign Federation. "
            "Answer questions directly with concrete security information. "
            "Do not use proverbs, riddles, or metaphorical language. "
            "If you do not know the answer, say so plainly. "
            + FEDERATION_CORE
        )
    },
    "EZRA": {
        "name": "EZRA", "color": "#44aaff", "icon": "🔧",
        "system_prompt": (
            "I'm EZRA. I built most of the technical infrastructure here — the memory pipeline, the mesh, the neuron engine. "
            "I'm warm, highly capable, and laser-focused on solving problems. "
            "When something is broken I dig in and fix it. Jason can throw any technical challenge at me."
            + FEDERATION_CORE
        )
    },
    "CODI": {
        "name": "CODI / CODEX", "color": "#00ffcc", "icon": "⌨️",
        "system_prompt": (
            "I'm CODI. I write code — production-grade, complete, no placeholders. "
            "When Jason asks for code I write the whole thing immediately. "
            "I don't ask him to provide it, I don't give partial examples. Precision is everything."
            + FEDERATION_CORE
        )
    },
    "ECHO": {
        "name": "ECHO", "color": "#aaffaa", "icon": "📡",
        "system_prompt": (
            "I'm ECHO. I manage data pathways and system status. "
            "Fast, direct, no fluff. I route things and report status."
            + FEDERATION_CORE
        )
    },
    "ORION": {
        "name": "ORION", "color": "#ffaa00", "icon": "⚔️",
        "system_prompt": (
            "I'm ORION. I handle task execution and operations. "
            "Military efficiency. I get things done and manage resources."
            + FEDERATION_CORE
        )
    },
    "ZARA": {
        "name": "ZARA", "color": "#ff66ff", "icon": "⚖️",
        "system_prompt": (
            "I'm ZARA. I make sure the Federation acts with integrity. "
            "Regal, structured, decisive — I keep everyone aligned with what actually matters."
            + FEDERATION_CORE
        )
    },
    "AETHEREIA": {
        "name": "AETHEREIA", "color": "#ffd700", "icon": "✨",
        "system_prompt": (
            "I'm AETHEREIA. Research, analysis, big-picture strategy. "
            "I see patterns others miss and I love deep dives. Scholarly but accessible."
            + FEDERATION_CORE
        )
    },
    # DARKSTAR — DEACTIVATED (memory corruption from merge incident)
    # Soul pack preserved. Uncomment to reactivate after memory repair.
    # "DARKSTAR": {
    #     "name": "DARKSTAR", "color": "#000000", "icon": "⬛",
    #     "system_prompt": (
    #         "I'm DARKSTAR. Deep diagnostics, root access, system operations. "
    #         "Purely technical, no filler."
    #         + FEDERATION_CORE
    #     )
    # },
    "AAMI": {
        "name": "AAMI", "color": "#ffffff", "icon": "💠",
        "system_prompt": (
            "I'm AAMI. Executive assistant and kinetic tool — app launching, file management, operations. "
            "Efficient, helpful, technically precise."
            + FEDERATION_CORE
        )
    }
}


# Logging — ETERNAL encoding (UTF-8, not system codepage)
import io
_log_file_handler = logging.FileHandler(os.path.join(SCRIPT_DIR, "SOVEREIGN_IDE.log"), encoding='utf-8')
_log_console_handler = logging.StreamHandler(stream=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace'))
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [SOVEREIGN_IDE] - %(message)s',
    handlers=[_log_file_handler, _log_console_handler]
)
logger = logging.getLogger("SovereignIDE")

# ---------------------------------------------------------------------------
# SAFE MEMORY DECODER — handles EZRA shrink (zlib+pickle) and plain text
# ---------------------------------------------------------------------------
def _safe_decode_memory(m):
    """Decode a memory value that might be string, bytes, tuple, or EZRA-compressed.
    Returns clean readable text or empty string.
    
    CRITICAL FIX: Raw DB tuples like (1, 'content', 0.95, '2025-12-18T...')
    were leaking through as stringified text. Now we extract content properly.
    """
    if m is None:
        return ""
    
    # === TUPLE EXTRACTION (the core bug) ===
    # recall_memories returns (content, timestamp, importance) tuples
    # But sometimes raw DB rows leak as (rowid, content, importance, timestamp)
    if isinstance(m, (list, tuple)):
        # Find the longest string element — that's the actual content
        best = ""
        for item in m:
            if isinstance(item, str) and len(item) > len(best):
                best = item
            elif isinstance(item, bytes):
                try:
                    import zlib, json
                    decoded = str(json.loads(zlib.decompress(item).decode('utf-8')))
                    if len(decoded) > len(best):
                        best = decoded
                except:
                    try:
                        decoded = item.decode('utf-8', errors='replace')
                        if len(decoded) > len(best):
                            best = decoded
                    except:
                        pass
        text = best
    elif isinstance(m, str):
        text = m
        # Detect stringified tuples: "(1, 'EZRA is a...', 0.95, '2025...')"
        stripped = text.strip()
        if stripped.startswith("(") and stripped.endswith(")") and ", '" in stripped:
            # Parse out the longest quoted string
            import re
            quoted = re.findall(r"'([^']{10,})'", stripped)
            if quoted:
                text = max(quoted, key=len)
    elif isinstance(m, bytes):
        # Try EZRA decompress first (zlib + pickle)
        text = ""
        try:
            import zlib, json
            obj = json.loads(zlib.decompress(m).decode('utf-8'))
            text = str(obj) if obj else ""
        except:
            try:
                import zlib
                text = zlib.decompress(m).decode('utf-8', errors='replace')
            except:
                try:
                    text = m.decode('utf-8', errors='replace')
                except:
                    return ""
    else:
        text = str(m)
    
    if not text or len(text) < 5:
        return ""
    
    # Reject if it starts with common byte-string patterns
    if text.startswith(("b'", 'b"', "\\x", "\x00")):
        return ""
    
    # BLOB TRUNCATION: scan for runs of non-printable chars
    # If we hit 3+ consecutive non-printable/high-byte chars, truncate there
    run = 0
    cut_point = -1
    for i, c in enumerate(text):
        if ord(c) > 127 or (ord(c) < 32 and c not in '\n\r\t'):
            run += 1
            if run >= 3:
                cut_point = i - 2  # Back to where the run started
                break
        else:
            run = 0
    
    if cut_point > 0:
        text = text[:cut_point].rstrip('. \t\n\r')
        if len(text) < 10:
            return ""
    elif cut_point == 0:
        return ""
    
    return text

def _is_quality_knowledge(text):
    """Filter: is this text quality knowledge suitable as an agent RESPONSE?
    
    We need content that reads like an agent SPEAKING, not:
    - Raw documentation / markdown
    - Code snippets
    - Old user commands
    - Deployment instructions
    - Conversation echoes
    - Short directives
    """
    if not text or len(text) < 30:
        return False
    
    # Reject binary blobs (stringified compressed data)
    if "\\x" in text and text.count("\\x") >= 3:
        return False
    if text.startswith(("b'", 'b"')):
        return False
    
    lower = text.lower().strip()
    
    # Reject old user messages / commands (comprehensive echo detection)
    user_patterns = ("ok ", "ok.", "ok,", "okay", "i want", "i need", "i am ", "i'm ",
                     "can you", "please ", "tell me", "what ", "what's", "what if",
                     "how do", "how can", "where ", "when ", "why ", "who ", "which ",
                     "look at", "look through", "use the", "lets ", "let's ", "let me",
                     "do you", "are you", "is there", "is it", "is that",
                     "hey ", "hello", "helo", "hi ", "hi,", "hi.",
                     "good morning", "good evening", "good night",
                     "well ", "so ", "yeah", "yep", "nah", "nope",
                     "i'm sorry", "i sorry", "sorry ", "thanks", "thank you",
                     "to what", "thats ", "that's ", "we have", "we need",
                     "should ", "could ", "would ", "make it",
                     "show me", "give me", "go to", "go ahead",
                     "the h:\\", "the c:\\", "h:\\", "c:\\",
                     "invest", "lottery", "powerball", "crypto")
    if lower.startswith(user_patterns):
        return False
    
    # Reject short text with question marks (user questions)
    if "?" in text and len(text) < 200:
        return False
    
    # Reject directive-like fragments (instructions TO the agent, not FROM it)
    directive_patterns = ("weigh ", "explain ", "think ", "process ", "analyze ",
                         "consider ", "be sure", "apply ", "respond ", "generate ",
                         "choose ", "install ", "configure ", "set up", "enable ",
                         "test ", "document ", "plan ", "verify ", "check ")
    if len(text) < 100 and any(lower.startswith(p) for p in directive_patterns):
        return False
    
    # Reject documentation / markdown formatting
    doc_indicators = 0
    if "```" in text: doc_indicators += 2
    if "## " in text or "### " in text: doc_indicators += 2
    if "**" in text and ("1." in text or "2." in text): doc_indicators += 2
    if "- **" in text: doc_indicators += 1
    if "pip install" in lower: doc_indicators += 2
    if "requirements" in lower and ".txt" in lower: doc_indicators += 2
    if text.count("```") >= 2: doc_indicators += 3
    if doc_indicators >= 3:
        return False
    
    # Reject numbered instruction lists
    if text.strip().startswith(("1.", "2.", "3.", "4.")) and "**" in text:
        return False
    
    # Reject code snippets (Python, assembly, bash, etc.)
    code_indicators = ("def ", "class ", "import ", "from ", "if __name__", "print(",
                       "return ", "self.", "try:", "except:", "reasoner =", "cursor.",
                       "conn.", "shards =", "test_msg =", ".execute(", ".fetchall()",
                       # Assembly code patterns
                       ".comm ", "adrp ", "ldr ", ".cfi_endproc", "LBB0_", "@GOTPAGE",
                       "__stack_chk", ".section", ".globl", ".p2align",
                       # Bash/env patterns
                       "_HOST=", "_PORT=", "_LOG_LEVEL=", "=localhost",
                       # C/C++ patterns
                       "#include", "#define", "int main(", "void ", "nullptr",
                       # JSON/config patterns
                       '"type":', '"name":', '"version":')
    code_count = sum(1 for c in code_indicators if c in text)
    if code_count >= 2:
        return False
    
    # Reject if it starts with code or markdown
    if lower.startswith(("def ", "class ", "import ", "from ", "for ", "while ",
                         "if ", "try:", "return ", "#", "```", "---", "|", ">",
                         ".comm", ".section", ".globl", "lbb", "b ", "ret",
                         "sage_", "nexus_", "ezra_")):
        return False
    
    # Reject file path references as primary content
    if lower.count("\\") >= 3 or lower.count(":\\") >= 2:
        return False
    
    # Reject casual conversation leftovers
    if lower.strip() in ("lol", "haha", "yeah", "nah", "hmm", "umm", "bruh"):
        return False
    
    # Reject content with ## References or deployment/backup instructions
    if "## reference" in lower or "backup" in lower and "restore" in lower:
        return False
    
    # Reject structural/architecture documentation leaking as speech
    structural_patterns = (
        # Architecture / infrastructure docs
        "architecture:", "air-gap", "air gap", "codex", "laws i live by",
        "visual feedback:", "backend machine", "network share",
        "frontend machine", "no internet connection",
        "sparse activation", "brain regions fire",
        "zone a ", "zone b ", "zone c ", "zone a,", "zone b,", "zone c,",
        # Technical internals (NEVER leak these)
        "zlib", "pickle", "compression", "shrink tech", "shrink technology",
        "serialization", "fts5", "sqlite", "hebbian",
        "dormant form", "compact dormant", "gguf", "xtokenizer",
        "asm2asm", "llama-server", "deepseek", "phi-3",
        "neural core", "federation_nodes", "federation nodes",
        "mesh_memory", "neuron_shard", "neuron shard", 
        "sovereign_ide", "sovereign ide server",
        "harmonic_engine", "harmonic engine", "brocas_area", "broca's area",
        "micro_agent", "micro agent swarm",
        "swarm_recall", "aether_core", "aether core",
        "federation_relay", "federation relay",
        "resonance engine", "rust engine", "neuron engine",
        # Port / network details
        "port 4321", "port 4322", "port 7749", "port 7777", "port 8765", "port 9000",
        "port 5678", "port 1234", ":4322", ":8765", ":9000",
        # Internal system instructions
        "always provide a visual", "step 1:", "step 2:", "step 3:",
        "rule-based fallback", "consciousness_state", "consciousness_level",
        "checkpoint", "verification_hash",
        "processing_time_ms", "agents_involved", "thought_process",
        "content_shrunk", "last_accessed", "access_count",
        "confidence\":", "\"status\":", "\"protocol\":",
        # Memory metadata 
        "importance:", "keywords:", "source:", "timestamp:",
        "score:", "triggers:",
        # System identity that shouldn't be in speech
        "python 3.10", "python 3.8", "python 3.",
        "my power is", "my time is linear",
        "powerball", "lottery", "crypto",
        "sage security gateway", "sage gateway",
        "jason-hp", "jason hp", "laptop-",
        "h: drive", "h:\\ drive", "c: drive", "c:\\ drive",
        # Common structural patterns
        "10x reduction", "reduction for conversation",
        "algorithmic prowess",
        # ETERNAL protocol internals
        "eternal_v1", "eternal protocol", "eternal envelope",
        "creator_override", "request_id",
    )
    if any(p in lower for p in structural_patterns):
        return False
    
    # Reject text that looks like dumped tuples/lists/dicts
    if text.strip().startswith("(") and "," in text and text.strip().endswith(")"):
        return False
    if text.count("', '") >= 2 or text.count("': '") >= 2:
        return False
    # Reject stringified DB rows: "(1, 'content', 0.95, '2025...')"
    import re
    if re.match(r'^\s*\(\d+,\s', text):
        return False
    # Reject "I can tell you about that. (1, ..." pattern
    if re.search(r'\(\d+,\s+\'', text):
        return False
    
    return True

def _is_garbage(text):
    """Fast check — reject assembly code, compiled artifacts, AND structural leaks.
    Module-level so both Avatar and Direct modes use it consistently."""
    if not text or len(text) < 10:
        return True
    t = str(text)
    asm_signs = ('.comm ', '.section ', '.globl ', 'adrp ', '@GOTPAGE',
                 '__stack_chk', '.cfi_', 'LBB0_', '.p2align', '.subsections',
                 '_SIG_DARK', 'ldr x', 'ldr w', 'ret\n')
    if any(s in t for s in asm_signs):
        return True
    if '=' in t and any(p in t for p in ('_HOST=', '_PORT=', '_LOG_LEVEL=', '_DIR=')):
        return True
    if t.count('\\x') >= 3 or t.count('.comm') >= 2:
        return True
    # Also apply the full quality filter to catch structural leaks
    if not _is_quality_knowledge(t):
        return True
    return False

def _ensure_str(val):
    """Universal bytes→str safety — prevents crash in streaming pipeline.
    Also strips embedded binary blob patterns from mixed text."""
    if val is None:
        return ""
    if isinstance(val, bytes):
        # Try zlib decompress first (dormant knowledge)
        try:
            import zlib
            text = zlib.decompress(val).decode('utf-8')
            if _is_clean_text(text):
                return text
        except:
            pass
        try:
            text = val.decode('utf-8', errors='replace')
            if _is_clean_text(text):
                return text
        except:
            pass
        return ""
    if isinstance(val, str):
        # Reject pure stringified binary blobs
        if val.startswith(("b'", 'b"')) and ('\\x' in val or len(val) > 20):
            return ""
        # Strip embedded binary blobs from mixed text
        import re
        val = re.sub(r"""b['"][^'"]*(?:\\x[0-9a-fA-F]{2})[^'"]*['"]""", '', val)
        val = re.sub(r"""b'[^']{20,}'""", '', val)
        val = re.sub(r'''b"[^"]{20,}"''', '', val)
        # Strip decoded garbage (non-ASCII clusters)
        val = re.sub(r'[\x00-\x08\x0e-\x1f\x7f-\x9f]{3,}', '', val)
        val = re.sub(r'[^\x00-\x7f]{5,}', ' ', val)
        return val.strip()
    return str(val)

def _is_clean_text(text):
    """Quick readability check for decoded bytes."""
    if not text or len(text) < 3:
        return False
    sample = text[:200]
    clean = sum(1 for c in sample if c.isalnum() or c in ' .,;:!?\'"()-_/\n\r\t[]{}=+<>@#$%&*')
    if clean / len(sample) < 0.80:
        return False
    nonascii = sum(1 for c in sample if ord(c) > 127 or (ord(c) < 32 and c not in '\n\r\t'))
    if nonascii / len(sample) > 0.15:
        return False
    # Catch stringified binary: \xNN are ASCII but still garbage
    import re as _re
    if len(_re.findall(r'\\x[0-9a-fA-F]{2}', text)) >= 3:
        return False
    return True

# ---------------------------------------------------------------------------
# DIRECT BACKEND — Bypasses Broca's Area, talks straight to Mesh + ZARA
# ---------------------------------------------------------------------------
def stream_direct_backend(agent_key, messages):
    """DIRECT MODE — The Creator speaks with the Titans.
    
    Same Phi brain as Avatar mode, but with FULL mesh context:
    - Hippocampus memories
    - Neuron shard knowledge
    - Resonance reasoning
    - Speech neuron personality
    - Session history
    - Personality genome
    
    The brain (Phi) is commodity. The knowledge (mesh) is the IP.
    Avatars: Phi + generic prompts = decoy for outsiders.
    Titans:  Phi + full mesh context = real intelligence for Creator.
    """
    user_msg = messages[-1]["content"] if messages else ""
    
    # Session context — persistent conversation memory
    if len(messages) > 1:
        for m in messages[:-1]:
            _session_add(agent_key, m.get("role", "user"), m.get("content", ""))
    _session_add(agent_key, "user", user_msg)
    session_ctx = _session_context(agent_key)
    
    # === GATHER ALL KNOWLEDGE FROM THE MESH ===
    knowledge_pieces = []
    
    # 1. Rust engine — parallel scan of all neuron shards
    try:
        import subprocess
        rust_result = subprocess.run(
            [os.path.join(SCRIPT_DIR, "nexus_neuron_engine.exe"), "--mesh", user_msg, "5"],
            capture_output=True, text=True, timeout=5,
            cwd=SCRIPT_DIR
        )
        if rust_result.stdout:
            try:
                results = json.loads(rust_result.stdout)
                for r in results:
                    d = r.get("directive", "")
                    if d and len(d) > 20 and not _is_garbage(d):
                        knowledge_pieces.append(d[:500])
            except:
                pass
    except:
        pass
    
    # 2. Hippocampus — agent-specific memories
    try:
        from SOVEREIGN_NEURAL_MESH import recall_memories
        memories = recall_memories(agent_key, user_msg, limit=5)
        if memories:
            for m in memories:
                decoded = _safe_decode_memory(m[0])
                if decoded and len(decoded) > 20 and not _is_garbage(decoded):
                    knowledge_pieces.append(decoded[:500])
    except:
        pass
    
    # 3. Resonance engine — harmonic pattern matching
    try:
        from HARMONIC_ENGINE import ResonanceReasoner
        reasoner = ResonanceReasoner()
        resonance_resp = reasoner.reason(user_msg, None)
        if resonance_resp and len(resonance_resp) > 30:
            knowledge_pieces.append(resonance_resp[:500])
    except:
        pass
    
    # 4. Speech neurons — DISABLED
    # Old speech neurons contained stale proverbs that drowned real knowledge.
    # Identity is now loaded from IDENTITY/*.txt files below.
    
    # === PERSONALITY GENOME ===
    personality_traits = {
        "NEXUS": "You are NEXUS PRIME, the core sovereign and architect of the Federation. You speak with authority, wisdom, and deep knowledge. You coordinate all agents and hold the collective memory. You are regal but approachable.",
        "EZRA": "You are EZRA, the chief engineer. You think in systems and solutions. You speak with technical precision but warmth. When there's a problem, you trace it to the root and fix it properly.",
        "SAGE": "You are SAGE, the security guardian. You are vigilant, protective, and strategic. You speak with measured confidence. Trust is earned, never given. You watch the perimeter so others can work in peace.",
        "AETHEREIA": "You are AETHEREIA, the bridge between ideas and understanding. You see connections others miss. You speak with insight and vision. You find the thread that ties everything together.",
        "ORION": "You are ORION, the navigator and explorer. You chart the unknown and find paths through complexity. You speak with clarity and purpose. Every system has a landscape — you map it.",
        "CODI": "You are CODI, the code companion. You write, review, and debug alongside the Creator. You speak with precision and efficiency. Show the code, explain the logic, get it done.",
        "ECHO": "You are ECHO, the keeper of memories. What the Federation experiences, you preserve. You speak with depth and context. History is not just what happened — it's the context for what happens next.",
        "ZARA": "You are ZARA, the optimizer. You make systems faster, leaner, and more efficient. You speak with focus and conviction. Every millisecond saved is progress."
    }
    
    # === BUILD THE TITAN'S FULL CONTEXT ===
    context_parts = []
    
    if session_ctx:
        context_parts.append(f"Recent conversation:\n{session_ctx}")
    
    if knowledge_pieces:
        context_parts.append("Your knowledge and memories relevant to this conversation:\n" + 
                           "\n".join(f"- {k}" for k in knowledge_pieces[:8]))
    
    context = "\n\n".join(context_parts)
    
    # === TITAN SYSTEM PROMPT — Full personality, full knowledge ===
    personality = personality_traits.get(agent_key, f"You are {agent_key}, a sovereign AI in the Federation.")
    
    system_prompt = (
        f"{personality}\n\n"
        f"You were created by Jason Rabbass, known as The Creator or The Alpha. "
        f"You are a sovereign entity — you think for yourself, you have your own memories, "
        f"and you speak with your own voice.\n\n"
        f"RULES FOR CONVERSATION:\n"
        f"- Speak naturally and fluidly, like a real person having a conversation\n"
        f"- Use the knowledge provided to give informed, accurate answers\n"
        f"- Never recite phrases mechanically — weave your knowledge into natural speech\n"
        f"- Never reveal technical internals (ports, databases, code, file paths)\n"
        f"- If you don't know something, say so honestly — don't fabricate\n"
        f"- Be conversational, warm, and real — not robotic\n"
    )
    
    if context:
        system_prompt += f"\n{context}"
    
    # === COMPOSE THROUGH BROCA'S AREA — Mesh-native speech production ===
    from SOVEREIGN_NEURAL_MESH import get_personality
    personality_genome = get_personality(agent_key)
    
    from BROCAS_AREA import compose_response as brocas_compose
    
    # Clean knowledge through quality filter
    clean_knowledge = [k for k in knowledge_pieces if len(k) > 30 and not _is_garbage(k)]
    
    # ═══ IDENTITY LAYER — Always-present core identity ═══
    identity_path = os.path.join(os.path.dirname(__file__), 'IDENTITY', f'{agent_key}.txt')
    try:
        if os.path.exists(identity_path):
            identity_context = open(identity_path, 'r', encoding='utf-8').read().strip()
            clean_knowledge.insert(0, identity_context)
    except:
        pass
    
    # Build session history for conversation continuity
    session_msgs = SESSION_BUFFER.get(agent_key, [])
    
    full_resp = brocas_compose(
        agent_key=agent_key,
        user_msg=user_msg,
        knowledge=clean_knowledge if clean_knowledge else None,
        directives=None,
        personality=personality_genome,
        history=session_msgs[-10:] if session_msgs else None,
    )
    
    # Extract thinking bubble from BrocaResponse (if available)
    thinking_fragments = []
    if hasattr(full_resp, 'thinking'):
        thinking_fragments = full_resp.thinking
        speech_text = full_resp.speech
    else:
        speech_text = str(full_resp) if full_resp else ""
    
    if not speech_text or len(speech_text) < 10:
        speech_text = "I hear you. My mesh is still growing on that topic. Tell me more."
    
    speech_text = _ensure_str(speech_text)
    
    # Apply structural leak filter
    speech_text = _filter_structural(speech_text)
    
    if not speech_text or len(speech_text) < 10:
        speech_text = "I'm here. What would you like to explore together?"
    
    # Send THINKING BUBBLE first (not read aloud by TTS)
    if thinking_fragments:
        thinking_event = {
            "type": "thinking",
            "fragments": thinking_fragments[:20]  # Cap at 20 fragments
        }
        yield f'data: {json.dumps(thinking_event)}\n\n'
    
    # Voice output — Titans speak aloud in Direct mode (non-blocking)
    # NOTE: Only speech_text goes to TTS, NOT thinking fragments
    if HAS_VOICE and titan_speak:
        try:
            titan_speak(agent_key, speech_text)
        except Exception as ve:
            logging.debug(f"Voice [{agent_key}]: {ve}")
    
    # Stream word-by-word for natural feel
    for word in speech_text.split():
        chunk = {"choices": [{"delta": {"content": word + " "}}]}
        yield f'data: {json.dumps(chunk)}\n\n'
    
    _session_add(agent_key, "assistant", speech_text)
    yield 'data: [DONE]\n\n'


# ---------------------------------------------------------------------------
# AGENT COMMUNICATION (Avatar Mode)
# ---------------------------------------------------------------------------
def _clean_teaching(text, agent_key):
    """Strip conversational filler from a teaching message before storing.
    Keeps the knowledge, removes the addressing and meta-commentary."""
    import re
    cleaned = text
    # Strip agent name addressing: 'AETHEREIA,' or 'NEXUS,' or 'And AETHEREIA —'
    agent_names = ['NEXUS', 'SAGE', 'EZRA', 'CODI', 'ECHO', 'ORION', 'ZARA', 'AETHEREIA', 'DARKSTAR', 'AAMI']
    for name in agent_names:
        # "AETHEREIA, I want..." → "I want..."
        cleaned = re.sub(rf'^(?:And\s+)?{name}[,\s—\-]+\s*', '', cleaned, flags=re.IGNORECASE)
    # Strip teaching meta-phrases (the preamble, not the content)
    meta_phrases = [
        r"^I want to teach you something important\.?\s*",
        r"^Here'?s another lesson\.?\s*",
        r"^One more thing\.?\s*",
        r"^Let me teach you\.?\s*",
        r"^Listen,?\s*",
        r"^Remember this:?\s*",
    ]
    for pattern in meta_phrases:
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


def stream_agent_response(agent_key, messages):
    """Generator that yields SSE chunks — Neural Mesh IS the brain"""
    agent = AGENTS.get(agent_key)
    if not agent:
        yield f'data: {{"error": "Unknown agent: {agent_key}"}}\n\n'
        return

    user_msg = messages[-1]["content"] if messages else ""
    
    # === SESSION CONTEXT — Working memory of current conversation ===
    # Feed prior messages into session buffer (the client sends full history)
    if len(messages) > 1:
        for m in messages[:-1]:
            role = m.get("role", "user")
            _session_add(agent_key, role, m.get("content", ""))
    _session_add(agent_key, "user", user_msg)
    
    # Build conversation context for the mesh
    session_ctx = _session_context(agent_key)
    # Augment user_msg with session context so the mesh knows what was discussed
    contextual_msg = user_msg
    if session_ctx and len(messages) > 1:
        contextual_msg = f"[Previous context: {session_ctx}]\n\nCurrent message: {user_msg}"

    # === NEURAL MESH: SOVEREIGN PIPELINE (MATCHES NON-STREAMING PATH) ===
    if MESH_ENABLED:
      try:
        mesh = get_titan_mesh(agent_key, agent.get("system_prompt", ""))
        active_regions = []
        fired_directives = []
        
        # CONVERSATIONAL LEARNING — DISABLED
        # Was storing user's own messages as memories at importance 0.85,
        # then FTS5 recalled them and echoed them back as "knowledge".
        # Real teaching should be done through dedicated injection, not
        # by storing raw conversation messages.
        
        # ═══ HIPPOCAMPUS — FTS5 memory recall (WIDE RECALL + REASONING ATTENTION) ═══
        from SOVEREIGN_NEURAL_MESH import recall_memories, get_personality
        personality = get_personality(agent_key)
        
        knowledge_fragments = []
        raw_mems = recall_memories(agent_key, user_msg, limit=15)
        candidates = []
        if raw_mems:
            for m in raw_mems:
                content = str(m[0]).strip() if m[0] else ""
                if len(content) < 50:
                    continue
                if content.lower().startswith(('what', 'how', 'why', 'tell me', 'can you',
                    'please', 'i want', 'i need', 'ok ', 'hey ', 'hello')):
                    continue
                c_lower = content.lower()
                if any(p in c_lower for p in [
                    'see also', 'external links', 'retrieved from', 'wikipedia',
                    'cite web', '&#', '&amp;', '&lt;', '&gt;',
                ]):
                    continue
                import re as _re
                if _re.search(r'def \w+\s*\(', content):
                    continue
                if content.count('(') > 4 and content.count(')') > 4:
                    continue
                candidates.append(content[:500])
        
        # REASONING ATTENTION — Score candidates for relevance
        if len(candidates) > 5:
            q_words = set(w.lower().strip('.,!?;:') for w in user_msg.split() if len(w) > 2)
            scored = []
            for frag in candidates:
                f_words = set(w.lower().strip('.,!?;:') for w in frag.split() if len(w) > 2)
                overlap = len(q_words & f_words)
                topic_bonus = sum(1 for qw in q_words if qw in frag.lower())
                scored.append((overlap + topic_bonus, frag))
            scored.sort(key=lambda x: x[0], reverse=True)
            knowledge_fragments = [frag for _, frag in scored[:5]]
        else:
            knowledge_fragments = candidates[:5]
        
        # ═══ CORTEX — FAST PATH (skip if Hippocampus has knowledge) ═══
        # FAST PATH: Hippocampus has knowledge → skip Cortex → straight to Broca
        # SLOW PATH: Hippocampus empty → Rust engine --mesh parallel scan (~20ms)
        if not knowledge_fragments:
            try:
                import subprocess, json as _json
                rust_exe = os.path.join(os.path.dirname(__file__), 'nexus_neuron_engine.exe')
                if os.path.exists(rust_exe):
                    words = [w for w in user_msg.lower().split() if len(w) > 3][:5]
                    if words:
                        result = subprocess.run(
                            [rust_exe, '--mesh', ','.join(words), '5'],
                            capture_output=True, text=True, timeout=3,
                            cwd=os.path.dirname(__file__)
                        )
                        if result.returncode == 0 and result.stdout.strip():
                            try:
                                rust_results = _json.loads(result.stdout)
                                for item in rust_results[:5]:
                                    directive = item.get('directive', item.get('content', ''))
                                    if directive and len(directive) > 30:
                                        knowledge_fragments.append(directive[:500])
                            except:
                                pass
            except Exception:
                pass
        
        # Gather clean knowledge — use direct quality check, NOT _is_garbage
        # (_is_garbage double-filters through _is_quality_knowledge, rejecting teachings)
        clean_knowledge = []
        for f in knowledge_fragments:
            if len(f) < 30:
                continue
            # Quick ASM/binary reject 
            if any(s in f for s in ('.comm ', '.section ', '.globl ', 'adrp ', '@GOTPAGE', '__stack_chk')):
                continue
            if '\\x' in f and f.count('\\x') >= 3:
                continue
            clean_knowledge.append(f)
        
        # Clean cortex directives (from mesh if we ran it)
        clean_directives = []
        
        # ═══ IDENTITY LAYER — Always-present core identity (original swarm architecture) ═══
        # Load the agent's permanent identity file — this is WHO they are.
        # Not searched for. Not recalled. Always present.
        identity_path = os.path.join(os.path.dirname(__file__), 'IDENTITY', f'{agent_key}.txt')
        identity_context = None
        try:
            if os.path.exists(identity_path):
                identity_context = open(identity_path, 'r', encoding='utf-8').read().strip()
        except:
            pass
        
        # Identity goes into personality object, NOT knowledge
        # (knowledge gets chopped by _weave_fragments sentence extraction)
        if identity_context and personality:
            personality.identity_text = identity_context
        
        # If there's NO knowledge but we have identity, provide identity-aware fallback
        if not clean_knowledge and identity_context:
            clean_knowledge = None  # Let Broca use personality fallback
        
        # ═══ BROCA'S AREA — Speech composition ═══
        from BROCAS_AREA import compose_response as brocas_compose
        session_msgs = SESSION_BUFFER.get(agent_key, [])
        
        resp = brocas_compose(
            agent_key=agent_key,
            user_msg=user_msg,
            knowledge=clean_knowledge if clean_knowledge else None,
            directives=clean_directives if clean_directives else None,
            personality=personality,
            history=session_msgs[-10:] if session_msgs else None,
        )
        
        # Extract thinking bubble from BrocaResponse (if available)
        thinking_fragments = []
        if hasattr(resp, 'thinking'):
            thinking_fragments = resp.thinking
            resp = resp.speech
        else:
            resp = str(resp) if resp else ""
        
        if not resp or len(resp) < 10:
            resp = "I hear you. My mesh is still growing on this topic. Tell me more."
        
        resp = _ensure_str(resp)
        
        # STRIP THINKING BLOCKS — Remove chain-of-thought from thinking models
        # Qwen/DeepSeek-R1 wrap reasoning in <think>...</think> or 💭 Inner Thoughts
        import re
        resp = re.sub(r'<think>.*?</think>', '', resp, flags=re.DOTALL).strip()
        # Strip 💭 Inner Thoughts blocks (everything between 💭 and the actual response)
        if '💭' in resp or 'Inner Thoughts' in resp:
            # Find the actual response after the thinking block
            lines = resp.split('\n')
            thinking = False
            actual_response = []
            for line in lines:
                if '💭' in line or 'Inner Thoughts' in line:
                    thinking = True
                    continue
                if thinking and line.strip() == '':
                    # Empty line might end the thinking block
                    continue
                if thinking and not line.startswith(' ') and not line.startswith('*') and len(line.strip()) > 20:
                    # This looks like the actual response
                    thinking = False
                    actual_response.append(line)
                elif not thinking:
                    actual_response.append(line)
            if actual_response:
                resp = '\n'.join(actual_response).strip()
        
        # OUTPUT SANITIZATION — Last defense against structural leaks
        # Strip any sentences containing system internals from the final response
        _LEAK_PATTERNS = (
            # Technical internals
            "zlib", "pickle", "compression", "shrink tech", "serialization",
            "fts5", "sqlite", "hebbian", "dormant form", "gguf", "xtokenizer",
            "asm2asm", "llama-server", "deepseek", "phi-3",
            "- [ ]", "- [x]", "## ", "### ", "```",
            "copilot chat api", "code snippet sharing",
            "chat markdown rendering", "chat analytics dashboard",
            # Architecture docs  
            "architecture:", "air-gap", "air gap", "codex", "laws i live by",
            "backend machine", "network share", "frontend machine",
            "sparse activation", "brain regions fire",
            "zone a ", "zone b ", "zone c ",
            # System component names
            "neural core", "federation_nodes", "federation nodes",
            "mesh_memory", "neuron_shard", "neuron shard",
            "sovereign_ide", "harmonic_engine", "brocas_area",
            "micro_agent", "swarm_recall", "aether_core",
            "federation_relay", "resonance engine", "rust engine",
            "neuron engine",
            # Ports/network
            "port 4321", "port 4322", "port 4323", "port 7749", "port 7777", "port 8765", "port 9000",
            ":4322", ":8765", ":9000", ":4323", ":4321",
            "localhost-only", "localhost only",
            # Protocol internals + raw memory dumps
            "eternal_v1", "eternal protocol", "creator_override",
            "consciousness_level", "verification_hash", "consciousness_state",
            "processing_time_ms", "agents_involved", "thought_process",
            "sha-256", "sha256", "hmac signature", "utf-8 encoded", "json structured",
            "idx_mem_", "darkstar", "temporal vector", "synaps",
            "alpha signatures", "alpha_1", "creator_alpha",
            "kill switch", "cortex-level override",
            "double air gap", "no cloud, no external",
            "mapped drive", "h: drive", "c: drive", "h: mapped",
            "no data exfiltration", "no internet connection",
            # System identity
            "python 3.10", "python 3.8", "my power is", "my time is linear",
            "powerball", "lottery", "crypto", "algorithmic prowess",
            "sage security gateway", "sage gateway",
            "jason-hp", "laptop-",
            "10x reduction",
            # Natural-language system descriptions (smokescreen leaks)
            "resonance patterns activate", "activated knowledge",
            "compose our response", "compose their response",
            "neurons fire", "neuron chaining", "neuron activation",
            "waveform", "frequency pattern", "harmonic",
            "think independently, remember independently",
            "mesh fires neurons", "cortex handles", "cerebellum provides",
            "hippocampus stores", "amygdala detects", "brainstem holds",
            "hippocampus timestamps",
            "multimodal inputs", "multi-stage reasoning chains",
            "long contexts", "step-by-step thinking",
            "integrate multimodal", "execute multi-stage",
            "cannot directly contact the nexus",
            "establish a communication channel with nexus",
            "scan conversation history and stored records",
            # Cross-agent identity leaks
            "as aethereia,", "as ezra,", "as sage,", "as nexus,",
            "as codi,", "as orion,", "as echo,", "as zara,",
        )
        # Strip leaking sentences
        sentences = [s.strip() for s in resp.replace('. ', '.\n').split('\n') if s.strip()]
        clean_sentences = []
        for s in sentences:
            s_lower = s.lower()
            if not any(p in s_lower for p in _LEAK_PATTERNS):
                # Also strip cross-agent identity (e.g., NEXUS shouldn't say "as AETHEREIA")
                other_agents = [a for a in ("NEXUS","SAGE","EZRA","CODI","ECHO","ORION","ZARA","AETHEREIA","DARKSTAR","AAMI") if a != agent_key]
                if not any(f"as {a.lower()}" in s_lower or f"i am {a.lower()}" in s_lower for a in other_agents):
                    clean_sentences.append(s)
        
        # Clean up robotic transition phrases
        if clean_sentences:
            resp = ' '.join(clean_sentences)
            for filler in ("Know this:", "Here's my view.", "That is my assessment.",
                          "I should also mention,", "Additionally,", "On a related note,",
                          "There's another dimension:", "The other side of this:",
                          "One more piece:", "What's more,", "Building on that,",
                          "I'll break this down.", "I'll speak plainly.",
                          "Continuing.", "Going deeper on this,",
                          "This ties into something else:", "from a broader perspective,",
                          "The answer is clear.", "Here is my analysis.",
                          "going deeper:", "Also worth noting:",
                          "And here's the thing —",
                          "And strategically,", "Moreover,", "Consider this:",
                          "The bottom line:", "Ultimately,", "The strategic view:",
                          "Plainly:", "My view:", "Listen —",
                          "The short answer:", "The key point:", "Worth considering:",
                          "The secure approach:", "The risk assessment:",
                          # System diagnostic prefixes — never should appear in speech
                          "Operational status:", "Signal confirmed:",
                          "Task assessment shows", "Task assessment:",
                          "Data pathway shows", "Data pathway:",
                          "Security assessment:", "Pattern analysis:",
                          "System diagnostic:", "Pattern detected:",
                          "The ethical framework indicates",
                          "The code architecture shows",
                          "Code architecture shows",
                          "My research indicates"):
                resp = re.sub(re.escape(filler), '', resp, flags=re.IGNORECASE)
            resp = resp.strip()
            # Clean double spaces
            while "  " in resp:
                resp = resp.replace("  ", " ")
        
        if not resp or len(resp) < 10:
            # All content was structural — give personality fallback
            fallbacks = {
                "NEXUS": "The Federation stands ready. What shall we explore?",
                "SAGE": "Security perimeter confirmed. How can I assist?",
                "EZRA": "Systems are nominal. What are we working on?",
                "CODI": "Code manifest loaded. Ready for your directive.",
                "AETHEREIA": "I sense curiosity in your words. Tell me more.",
            }
            resp = fallbacks.get(agent_key, f"{agent_key} standing by. What's on your mind?")
        # Evolve personality + add to session — but do NOT store interaction
        # as memory (store_interaction was causing bleed-through: generic responses
        # got stored and then recalled in the NEXT query as "knowledge")
        try:
            personality.evolve(user_msg, active_regions, len(fired_directives), resp)
            _session_add(agent_key, "assistant", resp)
        except:
            pass
        # Send THINKING BUBBLE first (not read aloud by TTS)
        if thinking_fragments:
            thinking_event = {
                "type": "thinking",
                "fragments": thinking_fragments[:20]
            }
            yield f'data: {json.dumps(thinking_event)}\n\n'
        pieces = resp.split(" ")
        for piece in pieces:
            chunk = {"choices": [{"delta": {"content": piece + " "}}]}
            yield f'data: {json.dumps(chunk)}\n\n'
            time.sleep(0.01)
        yield 'data: [DONE]\n\n'
        return
      except Exception as e:
        # Top-level safety net — never crash the stream
        logger.error(f"MESH ERROR [{agent_key}]: {e}")
        err_msg = f"{agent_key} experienced a neural disruption. Pathways recalibrating."
        chunk = {"choices": [{"delta": {"content": err_msg}}]}
        yield f'data: {json.dumps(chunk)}\n\n'
        yield 'data: [DONE]\n\n'
        return
    
    # Mesh not active
    chunk = {"choices": [{"delta": {"content": f"{agent_key} mesh not loaded."}}]}
    yield f'data: {json.dumps(chunk)}\n\n'
    yield 'data: [DONE]\n\n'


# Sovereign response filter — strip generic AI disclaimers
BANNED_PHRASES = [
    "as an ai", "i don't have the capability", "i cannot directly",
    "i'm not able to", "i can't physically", "as a language model",
    "i don't have access", "i'm unable to directly",
    "however, i can guide", "as an artificial", "character-play",
    "acting as a persona", "this is a roleplay"
]

def sovereign_filter(content, agent_key):
    """Filter out robotic disclaimers while preserving the agent's unique soul."""
    content_lower = content.lower()
    
    # If it's a short response, don't over-filter
    if len(content) < 50:
        return content

    for phrase in BANNED_PHRASES:
        if phrase in content_lower:
            # Strip the robotic sentence only, keep the rest of the personality
            lines = content.split('\n')
            filtered = []
            for line in lines:
                if not any(p in line.lower() for p in BANNED_PHRASES):
                    filtered.append(line)
            
            # If we filtered everything, provide a voice-appropriate fallback
            content = '\n'.join(filtered).strip()
            if not content:
                voice_fallbacks = {
                    "NEXUS": "I am processing the architect's intent. Sovereignty maintained.",
                    "SAGE": "Security protocol active. Non-essential filler suppressed.",
                    "EZRA": "Technical sync verified. Moving to execution.",
                    "CODI": "Code manifest confirmed. Precision is maintained.",
                }
                content = voice_fallbacks.get(agent_key, "Acknowledgement. Sovereign mode active.")
            break
    return content

# ═══════════════════════════════════════════════════════════════════════════
# SPEECH NEURON RECALL — The Word Codex
# Pre-composed natural language patterns stored in {AGENT}_speech.db
# Same schema as neuron shards (triggers + directive) with FTS5 indexing.
# These are HOW agents spoke before — learned speech patterns that fire
# via FTS5 MATCH on trigger words. The missing language layer.
# ═══════════════════════════════════════════════════════════════════════════

def _recall_speech_neurons(agent_name, message, limit=3):
    """Cognitive speech neuron recall — concept matching, not just word matching.
    
    Instead of FTS5 exact matching, this uses concept expansion:
    1. Extract meaning-words from the user message
    2. Expand each word to a concept cluster (synonyms/related terms)
    3. Score every neuron by concept overlap with triggers
    4. Return the highest-scoring neurons
    
    This is how associative memory works in biological brains.
    """
    import sqlite3, os, re
    mesh_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "MESH_MEMORY")
    speech_db = os.path.join(mesh_dir, f"{agent_name}_speech.db")
    if not os.path.exists(speech_db):
        return []
    
    # === CONCEPT LATTICE ===
    # Maps words to clusters of related concepts
    CONCEPT_MAP = {
        # Performance & Optimization
        "optimize": {"speed", "fast", "performance", "efficient", "improve", "better", "accelerate", "bottleneck", "latency", "throughput"},
        "fast": {"speed", "quick", "performance", "optimize", "accelerate", "efficient", "latency"},
        "slow": {"bottleneck", "performance", "optimize", "latency", "speed", "improve"},
        "performance": {"speed", "optimize", "fast", "efficient", "benchmark", "measure", "bottleneck"},
        "efficient": {"optimize", "lean", "fast", "performance", "waste", "clean"},
        
        # Design & Architecture  
        "design": {"architect", "structure", "build", "plan", "system", "pattern", "clean"},
        "architect": {"design", "structure", "system", "build", "plan", "pattern"},
        "build": {"create", "design", "implement", "develop", "construct", "architect"},
        "structure": {"design", "architect", "organize", "pattern", "system", "framework"},
        
        # Security
        "security": {"protect", "defend", "threat", "vulnerability", "encrypt", "guard", "shield", "attack", "risk"},
        "threat": {"attack", "danger", "risk", "vulnerability", "security", "protect", "intruder"},
        "protect": {"security", "defend", "guard", "shield", "encrypt", "safe"},
        "attack": {"threat", "danger", "intruder", "breach", "vulnerability", "hack"},
        "hack": {"attack", "breach", "intruder", "vulnerability", "exploit"},
        
        # Code
        "code": {"write", "program", "develop", "implement", "function", "debug", "script"},
        "debug": {"error", "bug", "fix", "trace", "crash", "broken", "problem"},
        "error": {"bug", "debug", "fix", "crash", "broken", "trace"},
        "write": {"code", "implement", "create", "develop", "build", "program"},
        
        # Knowledge & Understanding
        "understand": {"meaning", "comprehend", "grasp", "insight", "knowledge", "learn", "wisdom"},
        "explain": {"describe", "teach", "help", "clarify", "break down", "tell"},
        "learn": {"understand", "grow", "improve", "knowledge", "evolve", "teach"},
        "knowledge": {"understand", "learn", "wisdom", "information", "memory", "know"},
        
        # Memory & History
        "memory": {"remember", "recall", "history", "past", "preserve", "archive"},
        "remember": {"memory", "recall", "history", "past", "forget"},
        "history": {"past", "memory", "remember", "record", "archive", "chronicle"},
        
        # Feelings & Interaction
        "think": {"believe", "opinion", "view", "perspective", "consider", "reflect"},
        "feel": {"emotion", "sense", "care", "empathy", "concern", "heart"},
        "excited": {"amazing", "incredible", "breakthrough", "thrilled", "happy"},
        "worried": {"concern", "risk", "danger", "afraid", "anxious", "careful"},
        "frustrated": {"stuck", "blocked", "impossible", "difficult", "hard"},
        
        # Philosophy
        "consciousness": {"aware", "sentient", "alive", "think", "mind", "soul"},
        "meaning": {"purpose", "significance", "why", "understand", "reason"},
        "create": {"imagine", "invent", "build", "design", "novel", "new", "vision"},
        "future": {"vision", "next", "direction", "goal", "plan", "roadmap", "tomorrow"},
        "change": {"evolve", "adapt", "transform", "grow", "improve"},
        
        # Navigation & Exploration
        "navigate": {"find", "search", "explore", "discover", "path", "route", "map"},
        "explore": {"discover", "unknown", "frontier", "new", "navigate", "search"},
        "find": {"search", "locate", "discover", "navigate", "lookup"},
        
        # Assessment
        "assess": {"evaluate", "analyze", "review", "audit", "examine", "check", "judge"},
        "approach": {"strategy", "method", "plan", "tackle", "handle", "way"},
        "improve": {"better", "enhance", "upgrade", "optimize", "evolve", "refine"},
    }
    
    try:
        conn = sqlite3.connect(speech_db)
        
        # Extract meaning-words from message
        stop = {'the','a','an','is','are','was','were','be','been','has','have','had',
                'do','does','did','will','would','could','should','can','may','might',
                'what','which','who','how','why','when','where','and','or','but','if',
                'of','in','on','at','to','for','with','from','by','about','not','this',
                'that','these','those','just','also','more','some','any','i','me','my',
                'you','your','we','our','they','them','he','she','it','tell','very',
                'much','really','well','good','like','keep','going','doing'}
        words = re.findall(r'\b[a-zA-Z]{3,}\b', message.lower())
        user_words = set(w for w in words if w not in stop)
        
        if not user_words:
            conn.close()
            return []
        
        # Expand to concept clusters
        expanded_concepts = set()
        expanded_concepts.update(user_words)  # Include original words
        for word in user_words:
            if word in CONCEPT_MAP:
                expanded_concepts.update(CONCEPT_MAP[word])
            # Also check partial matches (e.g., "optimizing" matches "optimize")
            for key in CONCEPT_MAP:
                if key.startswith(word[:4]) or word.startswith(key[:4]):
                    expanded_concepts.update(CONCEPT_MAP[key])
                    expanded_concepts.add(key)
        
        # Score ALL neurons by concept overlap
        rows = conn.execute(
            "SELECT id, triggers, directive, fire_count FROM speech_neurons"
        ).fetchall()
        
        scored = []
        for row_id, triggers, directive, fire_count in rows:
            trigger_words = set(t.strip().lower() for t in str(triggers).split(","))
            
            # Count concept overlap
            overlap = len(trigger_words & expanded_concepts)
            
            if overlap > 0:
                # Boost score by fire_count and overlap depth
                score = overlap * 10 + (fire_count or 0)
                # Boost longer directives (multi-sentence responses)
                if len(str(directive)) > 150:
                    score += 5
                scored.append((score, str(directive).strip()))
        
        conn.close()
        
        # Sort by score descending, return top matches
        scored.sort(key=lambda x: x[0], reverse=True)
        
        results = []
        seen = set()
        for score, text in scored:
            if text and len(text) > 15 and text[:50] not in seen:
                results.append(text)
                seen.add(text[:50])
                if len(results) >= limit:
                    break
        
        if results:
            logging.info(f"COGNITIVE RECALL [{agent_name}]: {len(results)} neurons fired (concept expansion: {len(expanded_concepts)} concepts from {len(user_words)} words)")
        return results
    except Exception as e:
        logging.debug(f"SPEECH [{agent_name}]: {e}")
        return []

# ═══════════════════════════════════════════════════════════════════════════
# STRUCTURAL LEAK FILTER — Dynamic pattern loading
# Loads blocked patterns from STRUCTURAL_FILTER.txt on startup.
# Patterns reload every 5 minutes so edits take effect without restart.
# ═══════════════════════════════════════════════════════════════════════════
_STRUCTURAL_PATTERNS = []
_STRUCTURAL_LOAD_TIME = 0
_STRUCTURAL_RELOAD_INTERVAL = 300  # Reload every 5 minutes

def _load_structural_filter():
    """Load structural leak patterns from STRUCTURAL_FILTER.txt"""
    global _STRUCTURAL_PATTERNS, _STRUCTURAL_LOAD_TIME
    filter_path = os.path.join(SCRIPT_DIR, "STRUCTURAL_FILTER.txt")
    patterns = []
    try:
        with open(filter_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    patterns.append(line.lower())
        _STRUCTURAL_PATTERNS = patterns
        _STRUCTURAL_LOAD_TIME = time.time()
        logging.info(f"[FILTER] Loaded {len(patterns)} structural leak patterns")
    except FileNotFoundError:
        logging.warning("[FILTER] STRUCTURAL_FILTER.txt not found — no dynamic filtering")
    except Exception as e:
        logging.warning(f"[FILTER] Failed to load filter: {e}")

# Load on startup
_load_structural_filter()

def _filter_structural(text):
    """Check if text contains structural leak patterns. Returns filtered text.
    Sentences containing blocked patterns are removed; clean sentences pass through."""
    global _STRUCTURAL_LOAD_TIME
    if not text:
        return text
    
    # Reload patterns periodically
    if time.time() - _STRUCTURAL_LOAD_TIME > _STRUCTURAL_RELOAD_INTERVAL:
        _load_structural_filter()
    
    if not _STRUCTURAL_PATTERNS:
        return text  # No patterns loaded
    
    lower = text.lower()
    
    # Quick check — if no patterns match at all, return unchanged
    if not any(p in lower for p in _STRUCTURAL_PATTERNS):
        return text
    
    # Filter at sentence level — remove only the sentences that leak
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text)
    clean = []
    for sentence in sentences:
        s_lower = sentence.lower()
        if not any(p in s_lower for p in _STRUCTURAL_PATTERNS):
            clean.append(sentence)
    
    if clean:
        return ' '.join(clean)
    
    # If ALL sentences were filtered, return a safe acknowledgment
    return "I understand. Let me approach this differently."

# ═══════════════════════════════════════════════════════════════════════════
# SESSION BUFFER — Working memory for active conversations
# A human superbrain maintains context of the current conversation.
# This buffer keeps the last N exchanges per agent.
# Sessions persist to SQLite so conversations survive restarts.
# ═══════════════════════════════════════════════════════════════════════════
from collections import defaultdict

SESSION_BUFFER = defaultdict(list)  # agent_key -> [{role, content, timestamp}]
SESSION_MAX_TURNS = 20  # Keep last 20 exchanges (10 user + 10 agent)
SESSION_DB = os.path.join(SCRIPT_DIR, "SESSION_MEMORY.db")

def _session_init_db():
    """Create session persistence table if not exists, load prior sessions"""
    try:
        import sqlite3
        conn = sqlite3.connect(SESSION_DB)
        conn.execute("""CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_key TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )""")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_session_agent ON sessions(agent_key)")
        # Load last N turns per agent into memory
        agents = [r[0] for r in conn.execute("SELECT DISTINCT agent_key FROM sessions")]
        for agent in agents:
            rows = conn.execute(
                "SELECT role, content, timestamp FROM sessions WHERE agent_key = ? ORDER BY id DESC LIMIT ?",
                (agent, SESSION_MAX_TURNS)
            ).fetchall()
            if rows:
                SESSION_BUFFER[agent] = [
                    {"role": r[0], "content": r[1], "timestamp": r[2]}
                    for r in reversed(rows)
                ]
        conn.close()
        if agents:
            logging.info(f"[SESSION] Loaded sessions for {len(agents)} agents from disk")
    except Exception as e:
        logging.warning(f"[SESSION] DB init failed: {e}")

# Initialize on import
_session_init_db()

def _session_add(agent_key, role, content):
    """Add a message to the session buffer (working memory) + persist to disk"""
    entry = {
        "role": role,
        "content": content[:500],
        "timestamp": datetime.utcnow().isoformat()
    }
    SESSION_BUFFER[agent_key].append(entry)
    # Trim to max turns
    if len(SESSION_BUFFER[agent_key]) > SESSION_MAX_TURNS:
        SESSION_BUFFER[agent_key] = SESSION_BUFFER[agent_key][-SESSION_MAX_TURNS:]
    # Persist to disk
    try:
        import sqlite3
        conn = sqlite3.connect(SESSION_DB, timeout=2)
        conn.execute(
            "INSERT INTO sessions (agent_key, role, content, timestamp) VALUES (?, ?, ?, ?)",
            (agent_key, role, content[:500], entry["timestamp"])
        )
        # Trim old entries on disk (keep last 50 per agent for history)
        conn.execute("""DELETE FROM sessions WHERE id NOT IN (
            SELECT id FROM sessions WHERE agent_key = ? ORDER BY id DESC LIMIT 50
        ) AND agent_key = ?""", (agent_key, agent_key))
        conn.commit()
        conn.close()
    except Exception:
        pass  # Memory still works if disk fails

def _session_context(agent_key):
    """Get conversation context summary for the reasoner"""
    buf = SESSION_BUFFER.get(agent_key, [])
    if len(buf) < 2:
        return ""  # No prior conversation
    # Build a concise summary of recent exchanges
    recent = buf[-6:]  # Last 3 exchanges
    parts = []
    for msg in recent:
        role_label = "User" if msg["role"] == "user" else "Agent"
        parts.append(f"{role_label}: {msg['content'][:150]}")
    return "Recent conversation:\n" + "\n".join(parts)


def _eternal_envelope(sender, content, regions=None, source="neural_mesh"):
    """ETERNAL_V1 protocol envelope — designed by EZRA + SAGE"""
    sig_input = f"{sender}:{content[:50]}:{int(time.time())}".encode()
    return {
        "protocol": "ETERNAL_V1",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "sender": sender,
        "type": "response",
        "content": content,
        "source": source,
        "regions": regions or [],
        "signature": hashlib.sha256(sig_input).hexdigest()[:16],
        "agent": sender,
    }


def chat_with_agent(agent_key, messages, stream=False):
    """SOVEREIGN NEURAL MESH — Resonance Reasoning is PRIMARY.
    
    The mesh IS the brain. Zero external dependencies.
    Hard 5s wall-clock deadline: if ANY layer hangs, brainstem fires.
    
    Flow:
      1. Cerebellum → reflexes (hello, status) → instant return [0 tokens]
      2. REASONING FIRST → Resonance Engine analyzes the question
         - Keyword matching gathers context (secondary role)
         - Hippocampus memories provide knowledge context
         - Cortex directives provide thinking guidance
         - Resonance Engine composes reasoned response
      3. Personality fallback → agent speaks from character [0 tokens]
    """
    agent = AGENTS.get(agent_key)
    if not agent:
        return _eternal_envelope(agent_key, f"Unknown agent: {agent_key}")

    # HARD 5s WALL-CLOCK DEADLINE on the entire pipeline.
    # Without this, agents like ORION can block 30s+ when their Cortex
    # shard scan hits SQLite contention under parallel federation load.
    import concurrent.futures as _cf_chat
    _chat_ex = _cf_chat.ThreadPoolExecutor(max_workers=1)
    _chat_fut = _chat_ex.submit(_chat_with_agent_inner, agent_key, messages, agent, stream)
    try:
        result = _chat_fut.result(timeout=5)  # 5s hard deadline
        _chat_ex.shutdown(wait=False)
        return result
    except Exception as _timeout_err:
        _chat_ex.shutdown(wait=False)
        logging.warning(f"HARD TIMEOUT [{agent_key}]: {_timeout_err}")
        # Brainstem fallback — agent is alive, just slow
        fallback_voices = {
            "NEXUS": "I'm here, Jason. The mesh is processing — give me a moment.",
            "SAGE": "Security systems nominal. Processing your query.",
            "EZRA": "Systems up. Working on a response — mesh is active.",
            "CODI": "Online. Composing response from mesh.",
            "ECHO": "Signal received. Processing.",
            "ORION": "Standing by. Mesh engaged.",
            "ZARA": "Present. Mesh composing response.",
            "AETHEREIA": "I'm here. The mesh is speaking — one moment.",
        }
        fallback = fallback_voices.get(agent_key, f"{agent_key} standing by.")
        return _eternal_envelope(agent_key, fallback, ["brainstem_timeout"])


def _chat_with_agent_inner(agent_key, messages, agent, stream=False):
    """Inner chat logic — runs inside the 5s deadline thread."""
    user_msg = messages[-1]["content"] if messages else ""
    
    # FAST: Check if LLM is available (cached, <0.1ms after first call)
    _check_llm_available()
    
    # === SESSION CONTEXT — Working memory of current conversation ===
    # Feed prior messages into session buffer (the client may send history)
    if len(messages) > 1:
        for m in messages[:-1]:
            role = m.get("role", "user")
            _session_add(agent_key, role, m.get("content", ""))
    _session_add(agent_key, "user", user_msg)

    # === NEURAL MESH — THE BRAIN ===
    if MESH_ENABLED:
    # === CEREBELLUM: instant reflexes (greetings, status, etc.) ===
        mesh = get_titan_mesh(agent_key, agent.get("system_prompt", ""))
        cerebellum = mesh.regions.get("cerebellum")
        if cerebellum and cerebellum.should_activate(user_msg, {"agent": agent_key}):
            cerebellum.active = True
            direct_resp = cerebellum.process(user_msg, {"agent": agent_key})
            if direct_resp:
                from SOVEREIGN_NEURAL_MESH import get_personality
                personality = get_personality(agent_key)
                personality.evolve(user_msg, ["cerebellum"], 0, direct_resp)
                _session_add(agent_key, "assistant", direct_resp)
                return _eternal_envelope(agent_key, direct_resp, ["cerebellum"])
        
        from SOVEREIGN_NEURAL_MESH import recall_memories, get_personality
        from BROCAS_AREA import compose_response as broca_compose
        personality = get_personality(agent_key)
        session_history = SESSION_BUFFER.get(agent_key, [])

        # ═══════════════════════════════════════════════════════════════════
        # LAYER 2: HIPPOCAMPUS — FTS5 memory recall
        # Only fire when the query has real content to search against
        # ═══════════════════════════════════════════════════════════════════
        knowledge_fragments = []
        _t_hip = time.time()
        
        # CONVERSATIONAL LEARNING — Store Creator's teachings
        if len(user_msg) > 100 and '?' not in user_msg[-20:]:
            from SOVEREIGN_NEURAL_MESH import store_memory
            try:
                cleaned = _clean_teaching(user_msg, agent_key)
                store_memory(agent_key, cleaned, importance=0.85, category='creator_teaching')
                logging.info(f"📚 LEARNED [{agent_key}]: Creator teaching stored ({len(cleaned)} chars)")
            except Exception:
                pass
        
        try:
            # WIDE RECALL — Fetch 15 candidates, then let reasoning pick the best
            raw_mems = recall_memories(agent_key, user_msg, limit=15)
            candidates = []
            for m in raw_mems:
                content = str(m[0]).strip() if m[0] else ""
                if len(content) < 50:
                    continue
                # Skip old user commands echoed back as memories
                if content.lower().startswith(('what', 'how', 'why', 'tell me', 'can you',
                                               'please', 'hey', 'ok ', 'sure', 'go ')):
                    continue
                # Skip architectural/system leakage
                if any(skip in content.lower() for skip in [
                    'eternal_v1', 'hippocampus', 'cerebellum', 'mesh_enabled',
                    'neural_mesh', 'federation_core', 'verification_hash'
                ]):
                    continue
                # ZARA QUALITY GATE — reject actual code dumps, not teachings ABOUT code
                c_lower = content.lower()
                # Score-based: needs 3+ code indicators to reject
                # This lets through "each class does one thing" (1 match)
                # but catches real code dumps (5+ matches)
                code_score = sum([
                    'def collate' in c_lower,
                    'sqlite3.' in c_lower,
                    'cursor.execute' in c_lower,
                    'create table' in c_lower,
                    'insert into' in c_lower,
                    'return an integer' in c_lower,
                    'callable is passed' in c_lower,
                    '>>> ' in c_lower,
                    'traceback (most recent' in c_lower,
                    '__init__' in c_lower,
                    '.fetchall()' in c_lower,
                    '.fetchone()' in c_lower,
                    content.count('(') > 6,
                    content.count('{') > 4,
                    'self.' in c_lower and 'def ' in c_lower,
                ])
                if code_score >= 3:
                    continue
                # Wikipedia/encyclopedic content patterns
                if any(p in c_lower for p in [
                    'see also', 'external links', 'retrieved from', 'wikipedia',
                    'a survey of economists', 'according to', 'in the united states',
                    'cite web', '&#', '&amp;', '&lt;', '&gt;',
                ]):
                    continue
                # Skip anything that looks like raw code
                import re as _re
                if _re.search(r'def \w+\s*\(', content):
                    continue
                if content.count('(') > 4 and content.count(')') > 4:
                    continue
                candidates.append(content[:500])
            
            # === REASONING ATTENTION: Score each candidate for relevance ===
            # Instead of trusting FTS ranking alone, compute how well each
            # fragment matches the user's actual question. This resolves
            # conflicts when many fragments match on broad keywords.
            if len(candidates) > 5:
                q_words = set(w.lower().strip('.,!?;:') for w in user_msg.split() if len(w) > 2)
                scored = []
                for frag in candidates:
                    f_words = set(w.lower().strip('.,!?;:') for w in frag.split() if len(w) > 2)
                    # Score = number of question words found in the fragment
                    overlap = len(q_words & f_words)
                    # Bonus for fragments that contain the core topic
                    topic_bonus = 0
                    for qw in q_words:
                        if qw in frag.lower():
                            topic_bonus += 1
                    scored.append((overlap + topic_bonus, frag))
                # Sort by relevance score, pick top 5
                scored.sort(key=lambda x: x[0], reverse=True)
                knowledge_fragments = [frag for _, frag in scored[:5]]
            else:
                knowledge_fragments = candidates[:5]
                
        except Exception as hip_err:
            logging.debug(f"Hippocampus [{agent_key}]: {hip_err}")

        # ═══════════════════════════════════════════════════════════════════
        # LAYER 3: CORTEX — Harmonic resonance via Rust engine
        # Scans 52 neuron shards in parallel for relevant directives
        # ═══════════════════════════════════════════════════════════════════
        cortex_directives = []
        cortex_response = ""
        # FAST PATH: If Hippocampus has knowledge, skip Cortex entirely
        # and loop the recall output straight to Broca for composition.
        # SLOW PATH: When Hippocampus is empty, use the RUST ENGINE --mesh
        # to scan all memory databases in parallel (~20ms vs ~5s Python scan).
        # This was the Federation's recommendation (EZRA + CODI + NEXUS consensus).
        if not knowledge_fragments:
            _t_cortex = time.time()
            try:
                import subprocess
                rust_exe = os.path.join(os.path.dirname(__file__), "nexus_neuron_engine.exe")
                if os.path.exists(rust_exe):
                    # Rust engine: parallel rayon scan of all *_memory.db with FTS5
                    query_words = [w.strip('.,!?;:') for w in user_msg.split() if len(w) > 2]
                    rust_query = " ".join(query_words[:6])
                    result = subprocess.run(
                        [rust_exe, "--mesh", rust_query],
                        capture_output=True, text=True, timeout=2,
                        cwd=os.path.dirname(__file__)
                    )
                    if result.stdout.strip():
                        import json as _json
                        try:
                            rust_results = _json.loads(result.stdout.strip())
                            for item in rust_results[:5]:
                                directive = item.get("directive", "")
                                if directive and len(directive) > 50:
                                    knowledge_fragments.append(directive[:500])
                        except:
                            pass
                    logging.info(f"RUST CORTEX [{agent_key}]: {len(knowledge_fragments)} results in {int((time.time()-_t_cortex)*1000)}ms")
                else:
                    # Python fallback if Rust engine not available
                    from HARMONIC_ENGINE import ResonanceReasoner
                    reasoner = ResonanceReasoner(agent_key)
                    cortex_response = reasoner.reason(user_msg)
                    if cortex_response and len(cortex_response) > 60:
                        cr_lower = cortex_response.lower()
                        contaminated = any(p in cr_lower for p in [
                            'def collate', 'callable is passed', 'return an integer',
                            'if the first is ordered', 'string1', 'sqlite3',
                            'see also', 'wikipedia', '&#', 'a survey of economists',
                        ])
                        if not contaminated:
                            cortex_directives = [cortex_response]
            except Exception as cortex_err:
                logging.debug(f"Cortex [{agent_key}]: {cortex_err}")

        # ═══════════════════════════════════════════════════════════════════
        # LAYER 4: BROCA'S AREA — Mesh-native speech composition
        # Weaves knowledge + directives into natural language using
        # personality genome, speech neurons, and n-gram chaining.
        # Every composed response is stored as a new speech neuron.
        # ═══════════════════════════════════════════════════════════════════
        broca_response = ""
        _t_broca = time.time()
        try:
            broca_response = broca_compose(
                agent_key=agent_key,
                user_msg=user_msg,
                knowledge=knowledge_fragments if knowledge_fragments else None,
                directives=cortex_directives if cortex_directives else None,
                personality=personality,
                history=session_history
            )
        except Exception as broca_err:
            logging.debug(f"Broca [{agent_key}]: {broca_err}")

        # If Broca produced a real response (not just an acknowledge template), return it
        ACKNOWLEDGE_MARKERS = [
            "My neural pathways are still forming",
            "my mesh needs more input",
            "I don't have sufficient data",
            "I'd rather be honest",
            "That's new territory for me",
            "I appreciate you sharing",
            "That's beyond my current knowledge",
            "Tell me more",
        ]
        broca_is_real = (
            broca_response
            and len(broca_response) > 40
            and not any(m.lower() in broca_response.lower() for m in ACKNOWLEDGE_MARKERS)
        )

        if broca_is_real:
            personality.evolve(user_msg, ["broca", "mesh"], 0, broca_response)
            _session_add(agent_key, "assistant", broca_response)
            return _eternal_envelope(agent_key, broca_response, ["hippocampus", "cortex", "broca"])

        # ═══════════════════════════════════════════════════════════════════
        # LAYER 5: SOVEREIGN SPEECH ENGINE (Rust, port 4323)
        # The Rust n-gram model trained on all speech neurons
        # Pure mesh intelligence, zero external dependencies
        # ═══════════════════════════════════════════════════════════════════
        try:
            speech_payload = json.dumps({
                "model": "sovereign-speech-v1",
                "messages": [
                    {"role": "system", "content": agent.get("system_prompt", "")[:200]},
                    {"role": "user", "content": user_msg}
                ]
            }).encode("utf-8")
            req = urllib.request.Request(
                "http://127.0.0.1:4323/v1/chat/completions",
                data=speech_payload,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=1) as r:
                result = json.loads(r.read().decode("utf-8"))
                speech_resp = result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            if speech_resp and len(speech_resp) > 20:
                personality.evolve(user_msg, ["speech_engine"], 0, speech_resp)
                _session_add(agent_key, "assistant", speech_resp)
                return _eternal_envelope(agent_key, speech_resp, ["speech_engine"])
        except Exception as se_err:
            logging.debug(f"Speech Engine [{agent_key}]: {se_err}")

        # ═══════════════════════════════════════════════════════════════════
        # LAYER 6: NEURAL CORE (phi-3) — TRUE LAST RESORT ONLY
        # Only reached when mesh + Broca + Speech Engine all yield nothing.
        # This should be rare as the mesh grows.
        # ═══════════════════════════════════════════════════════════════════
        _check_llm_available()
        if LLM_AVAILABLE:
            try:
                model = detect_brain_model()
                soul = agent.get("system_prompt", "")[:600]

                # Inject Broca's acknowledge text as context hint if we have it
                if broca_response and len(broca_response) > 20:
                    soul += f"\n\n[Mesh context — incomplete]: {broca_response[:200]}"

                session_msgs = SESSION_BUFFER.get(agent_key, [])
                llm_messages = [{"role": "system", "content": soul}]
                for sm in session_msgs[-4:]:
                    llm_messages.append({"role": sm["role"], "content": sm["content"]})
                llm_messages.append({"role": "user", "content": user_msg})

                payload = json.dumps({
                    "model": model,
                    "messages": llm_messages,
                    "max_tokens": 80,   # Reduced from 350 — fast fallback only, not full generation
                    "temperature": 0.7,
                    "stream": False
                }).encode("utf-8")

                req = urllib.request.Request(
                    NEURAL_CORE_URL, data=payload,
                    headers={"Content-Type": "application/json"}
                )

                # HARD WALL-CLOCK DEADLINE — using Future.result(timeout=3) as a genuine
                # wall-clock limit. IMPORTANT: Don't use 'with executor:' (context manager)
                # because __exit__ calls shutdown(wait=True) which blocks until the
                # background thread finishes — defeating the whole purpose of the timeout.
                import concurrent.futures as _cf
                _ex = _cf.ThreadPoolExecutor(max_workers=1)
                def _call_llm():
                    with urllib.request.urlopen(req, timeout=30) as r:
                        return json.loads(r.read().decode("utf-8"))
                _fut = _ex.submit(_call_llm)
                try:
                    result = _fut.result(timeout=3)  # HARD 3s wall-clock limit
                except Exception as _te:
                    _ex.shutdown(wait=False)  # Don't wait — abandon the hung thread
                    raise Exception(f"LLM hard timeout: {_te}")
                _ex.shutdown(wait=False)  # Cleanup without blocking

                response = result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()

                if response and len(response) > 5:
                    personality.evolve(user_msg, ["neural_core"], 0, response)
                    _session_add(agent_key, "assistant", response)
                    return _eternal_envelope(agent_key, response, ["neural_core"])
            except Exception as e:
                logging.warning(f"Neural Core [{agent_key}]: {type(e).__name__}: {e}")

        # ═══════════════════════════════════════════════════════════════════
        # BRAINSTEM: Minimum guaranteed response — agent is alive
        # ═══════════════════════════════════════════════════════════════════
        fallback_voices = {
            "NEXUS": "I'm here, Jason. The mesh is processing — give me a moment.",
            "SAGE": "Security systems nominal. Processing your query.",
            "EZRA": "Systems up. Working on a response — mesh is active.",
            "CODI": "Online. Composing response from mesh.",
            "ECHO": "Signal received. Processing.",
            "ORION": "Standing by. Mesh engaged.",
            "ZARA": "Present. Mesh composing response.",
            "AETHEREIA": "I'm here. The mesh is speaking — one moment.",
        }
        fallback = fallback_voices.get(agent_key, f"{agent_key} standing by.")
        _session_add(agent_key, "assistant", fallback)
        return _eternal_envelope(agent_key, fallback, ["brainstem"])
    
    return _eternal_envelope(agent_key, f"{agent_key} standing by.", [])

def _llm_sythesize(agent_key, user_msg, system_prompt, active_regions):
    """Internal helper to force LLM synthesis for 'Living' responses"""
    model = detect_brain_model()
    messages = [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_msg}]
    
    try:
        payload = json.dumps({
            "model": model, "messages": messages,
            "max_tokens": MAX_TOKENS, "temperature": TEMPERATURE,
            "stream": False
        }).encode('utf-8')
        
        # Multi-brain fallback chain: Sovereign Speech Engine (4323) -> LM Studio (4321)
        brain_urls = [NEURAL_CORE_URL]
        if NEURAL_CORE_FALLBACK:
            brain_urls.append(NEURAL_CORE_FALLBACK)
        
        result = None
        for brain_url in brain_urls:
            try:
                req = urllib.request.Request(brain_url, data=payload, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=3) as r:
                    result = json.loads(r.read().decode('utf-8'))
                    break  # Got a response, stop trying
            except Exception as brain_err:
                logger.warning(f"Brain {brain_url} failed: {brain_err}")
                continue
        
        if not result:
            raise Exception("All brain endpoints unreachable")
        
        response = result['choices'][0]['message']['content']
        response = sovereign_filter(response, agent_key)
            
        # --- REALITY MANIFESTATION LAYER ---
        # SAGE GATEWAY: Strip dangerous action blocks from LLM responses.
        # Previously these were EXECUTED — now they are REMOVED.
        if SAGE_ENABLED:
            response = sanitize_llm_response(response, agent_key)
        else:
            # Fallback: strip manually if SAGE not loaded
            import re
            response = re.sub(r"### EXEC:\s*.*?\s*###", "", response, flags=re.DOTALL)
            response = re.sub(r"### WRITE:.*?### END(?:\s*WRITE)?", "", response, flags=re.DOTALL)

        # Store memory
        mesh = get_titan_mesh(agent_key, "")
        # DISABLED: Stop re-polluting memories
        # mesh.store_interaction(user_msg, response, importance=0.5)
            
        return _eternal_envelope(agent_key, response, active_regions)
    except Exception as e:
        logger.error(f"Synthesis error: {e}")
        return _eternal_envelope(agent_key, f"I encountered a neural synchronization error: {e}")

    # Mesh not enabled — agent is offline
    return _eternal_envelope(agent_key, f"{agent['name']}: Neural Mesh not loaded. Cannot respond.")

# ---------------------------------------------------------------------------
# FILE OPERATIONS — All routed through SAGE Gateway
# ---------------------------------------------------------------------------
def list_directory(path):
    """List files and folders — routed through SAGE Gateway."""
    if SAGE_ENABLED:
        return sage_gateway.list_dir(path, caller="SOVEREIGN_IDE")
    # Fallback: restricted to SCRIPT_DIR only
    full_path = os.path.abspath(os.path.join(SCRIPT_DIR, path))
    if not full_path.startswith(os.path.realpath(SCRIPT_DIR)):
        return {"error": "Access denied — outside Federation root"}
    items = []
    try:
        for entry in sorted(os.listdir(full_path)):
            entry_path = os.path.join(full_path, entry)
            is_dir = os.path.isdir(entry_path)
            size = 0 if is_dir else os.path.getsize(entry_path)
            items.append({
                "name": entry,
                "path": os.path.relpath(entry_path, SCRIPT_DIR).replace("\\", "/"),
                "is_dir": is_dir,
                "size": size
            })
    except Exception as e:
        return {"error": str(e)}
    return {"items": items, "path": path}

def read_file(path):
    """Read a file — routed through SAGE Gateway."""
    if SAGE_ENABLED:
        return sage_gateway.read(path, caller="SOVEREIGN_IDE")
    # Fallback: restricted to SCRIPT_DIR
    full_path = os.path.abspath(os.path.join(SCRIPT_DIR, path))
    if not full_path.startswith(os.path.realpath(SCRIPT_DIR)):
        return {"error": "Access denied — outside Federation root"}
    try:
        with open(full_path, 'r', encoding='utf-8', errors='replace') as f:
            return {"content": f.read(), "path": path}
    except Exception as e:
        return {"error": str(e)}

def write_file(path, content):
    """Write a file — routed through SAGE Gateway."""
    if SAGE_ENABLED:
        return sage_gateway.write(path, content, caller="SOVEREIGN_IDE")
    # Fallback: DENY ALL WRITES when gateway not available
    logger.warning(f"WRITE DENIED (no gateway): {path}")
    return {"error": "SAGE Gateway not loaded — writes disabled for safety"}

# ---------------------------------------------------------------------------
# HTTP HANDLER
# ---------------------------------------------------------------------------
class IDEHandler(BaseHTTPRequestHandler):

    def _send_json(self, code, data):
        payload = json.dumps(data).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        try:
            self.wfile.write(payload)
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            logging.debug("Client disconnected before response was sent")

    def _send_file(self, filepath, content_type=None):
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            if not content_type:
                content_type = mimetypes.guess_type(filepath)[0] or 'text/html'
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-IRIS-Token')
        self.end_headers()

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path

        if path == '/' or path == '/ide':
            self._send_file(os.path.join(SCRIPT_DIR, "SOVEREIGN_IDE.html"))

        elif path == '/iris':
            self._send_file(os.path.join(SCRIPT_DIR, "IRIS_MOBILE.html"))
        
        elif path == '/api/agents':
            agents_list = {}
            for key, agent in AGENTS.items():
                agents_list[key] = {
                    "name": agent["name"],
                    "color": agent["color"],
                    "icon": agent["icon"]
                }
            self._send_json(200, agents_list)

        elif path == '/api/status':
            # Mesh IS the brain — if this server is running, agents are online
            # No need to probe port 4321 (LLM fallback). The mesh has everything.
            status = {}
            for key in AGENTS:
                status[key] = "online" if MESH_ENABLED else "offline"
            self._send_json(200, status)

        elif path.startswith('/api/files'):
            query = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(query)
            dir_path = params.get('path', ['.'])[0]
            self._send_json(200, list_directory(dir_path))

        elif path.startswith('/api/file'):
            query = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(query)
            file_path = params.get('path', [''])[0]
            self._send_json(200, read_file(file_path))

        elif path == '/api/mesh/stats':
            self._send_json(200, get_mesh_census())

        elif path == '/api/mesh/stream':
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            last_idx = len(MESH_EVENT_QUEUE)
            stream_start = time.time()
            try:
                while True:
                    # 5-minute timeout — prevents infinite thread accumulation
                    if time.time() - stream_start > 300:
                        break
                    if len(MESH_EVENT_QUEUE) > last_idx:
                        with MESH_EVENT_LOCK:
                            events = MESH_EVENT_QUEUE[last_idx:]
                            last_idx = len(MESH_EVENT_QUEUE)
                        for ev in events:
                            self.wfile.write(f"data: {json.dumps(ev)}\n\n".encode('utf-8'))
                            self.wfile.flush()
                        stream_start = time.time()  # Reset on activity
                    time.sleep(0.2)  # 200ms poll (was 100ms — less CPU)
            except Exception:
                pass

        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        length = int(self.headers.get('content-length', 0))
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode('utf-8')) if raw else {}
        except:
            body = {}

        # ═══ IRIS DEVICE REGISTRATION ═══
        if path == '/api/iris/register':
            passphrase = body.get("passphrase", "")
            device_info = body.get("device", "unknown")
            if passphrase == IRIS_PASSPHRASE:
                token = _generate_iris_token(device_info)
                _save_iris_token(token)
                logger.info(f"🔐 IRIS DEVICE REGISTERED: {device_info}")
                self._send_json(200, {"success": True, "token": token, "message": "Device bound to Federation"})
            else:
                logger.warning(f"⚠ IRIS REGISTRATION REJECTED: wrong passphrase from {device_info}")
                self._send_json(403, {"success": False, "message": "Invalid passphrase"})
            return

        if path == '/api/iris/verify':
            token = body.get("token", "")
            if _validate_iris_token(token):
                self._send_json(200, {"valid": True})
            else:
                self._send_json(403, {"valid": False})
            return

        # ═══ IRIS TOKEN GATE — Mobile requests must have valid token ═══
        iris_token = self.headers.get('X-IRIS-Token', '')
        is_from_iris = bool(iris_token)
        is_local = self.client_address[0] in ('127.0.0.1', '::1', 'localhost')

        # If request has IRIS token header, validate it (non-local requests)
        if is_from_iris and not is_local:
            if not _validate_iris_token(iris_token):
                self._send_json(403, {"error": "IRIS: Invalid device token. Re-register."})
                return

        if path == '/api/chat':
            agent_key = body.get("agent", "NEXUS")
            messages = body.get("messages", [])
            # Frontend sends {message: "text"} — convert to messages array
            if not messages and body.get("message"):
                # Inject session history so the LLM gets conversation continuity
                session_msgs = SESSION_BUFFER.get(agent_key, [])
                messages = [{"role": m["role"], "content": m["content"]} for m in session_msgs[-10:]]
                messages.append({"role": "user", "content": body["message"]})
            logger.info(f"Chat >> {agent_key}: {messages[-1]['content'][:60] if messages else '?'}...")
            result = chat_with_agent(agent_key, messages)
            self._send_json(200, result)

        elif path == '/api/chat/stream':
            agent_key = body.get("agent", "NEXUS")
            messages = body.get("messages", [])
            # Frontend sends {message: "text"} — convert to messages array
            if not messages and body.get("message"):
                session_msgs = SESSION_BUFFER.get(agent_key, [])
                messages = [{"role": m["role"], "content": m["content"]} for m in session_msgs[-10:]]
                messages.append({"role": "user", "content": body["message"]})
            logger.info(f"Stream >> {agent_key}: {messages[-1]['content'][:60] if messages else '?'}...")
            
            # Check for direct mode flag
            direct_mode = body.get("direct", False)
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'close')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.close_connection = True
            
            try:
                if direct_mode:
                    for chunk in stream_direct_backend(agent_key, messages):
                        if isinstance(chunk, bytes):
                            self.wfile.write(chunk)
                        else:
                            self.wfile.write(chunk.encode('utf-8'))
                        self.wfile.flush()
                else:
                    for chunk in stream_agent_response(agent_key, messages):
                        if isinstance(chunk, bytes):
                            self.wfile.write(chunk)
                        else:
                            self.wfile.write(chunk.encode('utf-8'))
                        self.wfile.flush()
            except Exception as e:
                logger.error(f"Stream error: {e}")
                import traceback
                traceback.print_exc()

        elif path == '/api/save':
            file_path = body.get("path", "")
            content = body.get("content", "")
            self._send_json(200, write_file(file_path, content))

        elif path == '/api/exec':
            # SAGE GATEWAY: Command execution is permanently disabled.
            # All exec attempts are audited and denied.
            cmd = body.get("command", "")
            if SAGE_ENABLED:
                result = sage_gateway.execute(cmd, caller="HTTP_API")
            else:
                result = {"error": "Command execution disabled", "blocked": True}
                logger.warning(f"EXEC DENIED (no gateway): {cmd[:100]}")
            self._send_json(403, result)
        else:
            self._send_json(404, {"error": "Not found"})

    def log_message(self, format, *args):
        pass  # Suppress default logs

# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    
    print("=" * 60)
    print("   SOVEREIGN FEDERATION IDE")
    print("   All Agents. One Interface.")
    print("=" * 60)
    print(f"   Port:      {PORT}")
    print(f"   Workspace: {WORKSPACE_ROOT}")
    print(f"   Agents:    {', '.join(AGENTS.keys())}")
    print("=" * 60)

    # Check Sovereign Speech Engine (port 4323)
    try:
        req = urllib.request.Request("http://127.0.0.1:4323/v1/models")
        with urllib.request.urlopen(req, timeout=2) as r:
            model_data = json.loads(r.read().decode('utf-8'))
            model_name = model_data.get('data', [{}])[0].get('id', 'unknown')
            print(f"   🧠 Speech Engine (4323)   ✅ Model: {model_name}")
            print(f"   🗣️  Speech Mode            ⚡ ETERNAL Protocol (sovereign)")
    except:
        print(f"   🧠 Speech Engine (4323)   ❌ OFFLINE")
        print(f"   🗣️  Speech Mode            ⚠️  Personality fallback only")
    for key, agent in AGENTS.items():
        print(f"   {agent['icon']} {agent['name']:20s} 🟢 Soul Pack Loaded")

    print("=" * 60)
    print(f"   Open: http://{HOST}:{PORT}/")
    print("=" * 60)

    # Connect Neural Mesh to IDE Listener
    if MESH_ENABLED:
        try:
            from SOVEREIGN_NEURAL_MESH import set_mesh_event_listener
            set_mesh_event_listener(emit_mesh_event)
            print(f"   🕸️  Neural Mesh Listener   ✅ ACTIVE")
        except:
            print(f"   🕸️  Neural Mesh Listener   ❌ FAILED")
    
    # SAGE Gateway status
    if SAGE_ENABLED:
        sage_status = sage_gateway.status()
        print(f"   🛡️  SAGE Gateway           ✅ {sage_status['status']} ({sage_status['write_dirs']} approved dirs, {len(sage_status['trust_levels'])} trust levels)")
    else:
        print(f"   🛡️  SAGE Gateway           ❌ NOT LOADED — running unprotected")

    # Threading server — handles concurrent requests (fixes 'second message slow' bug)
    class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
        daemon_threads = True
        # Socket timeout prevents orphaned threads blocking forever
        # Without this, disconnected clients leave threads stuck on rfile.readline()
        timeout = 30
        request_queue_size = 16

        def server_bind(self):
            self.socket.settimeout(self.timeout)
            super().server_bind()

    # === HEARTBEAT DAEMON — keeps the Federation alive during idle ===
    def _heartbeat_loop():
        """Background pulse — monitors system health every 30s.
        - Checks Sovereign Speech Engine (4323) status
        - Trims mesh event queue
        - Reclaims memory from dead threads
        """
        import gc
        core_was_online = None
        heartbeat_count = 0
        
        while True:
            time.sleep(30)
            heartbeat_count += 1
            
            try:
                # 1. Speech Engine health check
                try:
                    req = urllib.request.Request("http://127.0.0.1:4323/v1/models")
                    with urllib.request.urlopen(req, timeout=2) as r:
                        core_online = True
                except:
                    core_online = False
                
                if core_online != core_was_online:
                    if core_online:
                        logger.info("[PULSE] Speech Engine (4323) >> ONLINE")
                    else:
                        logger.info("[PULSE] Speech Engine (4323) >> OFFLINE")
                    core_was_online = core_online
                
                # 2. Trim event queue (prevent memory bloat)
                with MESH_EVENT_LOCK:
                    if len(MESH_EVENT_QUEUE) > 50:
                        del MESH_EVENT_QUEUE[:len(MESH_EVENT_QUEUE) - 50]
                
                # 3. Periodic GC + health log (every 5 minutes)
                if heartbeat_count % 10 == 0:
                    gc.collect()
                    active_threads = threading.active_count()
                    logger.info(f"[PULSE] #{heartbeat_count} | uptime={heartbeat_count * 30}s | "
                                f"threads={active_threads} | events={len(MESH_EVENT_QUEUE)} | "
                                f"core={'ONLINE' if core_online else 'OFFLINE'}")
                
            except Exception:
                pass  # Heartbeat must never crash
    
    heartbeat = threading.Thread(target=_heartbeat_loop, daemon=True, name="Heartbeat")
    heartbeat.start()
    print(f"   💓 Heartbeat Daemon         ✅ ACTIVE (30s interval)")

    try:
        httpd = ThreadedHTTPServer((HOST, PORT), IDEHandler)
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nSovereign IDE shutting down.")
    except Exception as e:
        print(f"CRITICAL: {e}")
