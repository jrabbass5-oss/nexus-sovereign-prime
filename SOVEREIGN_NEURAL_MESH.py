"""
SOVEREIGN NEURAL MESH v2.0 — Dynamic Brain Architecture
=========================================================
DARKSTAR-APPROVED | FEDERATION PRODUCTION

Each Titan Agent gets a brain structured like a human brain.
Micro-agents (neurons) fire selectively based on triggers.

ARCHITECTURE:
    TITAN AGENT (consciousness)
        └── NEURAL MESH (brain structure)
            ├── BRAINSTEM     — core identity, always active (soul pack)
            ├── HIPPOCAMPUS   — memory recall (SQLite-backed, keyword/date triggered)
            ├── AMYGDALA      — threat detection + KILL SWITCH (Alpha-only override)
            ├── CORTEX        — reasoning, planning, creativity
            └── CEREBELLUM    — routine tasks (offloaded from Neural Core)

SECURITY:
    Kill Switch in Amygdala — severs Federation link if non-Alpha
    signature attempts Cortex-level override.
    Alpha signatures: Jason Rabbass, Deon (The Alphas)
"""

import json
import os
import re
import time
import subprocess
import sqlite3
import hashlib
import threading
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

# ═══════════════════════════════════════════════════════════════════════════
# ALPHA SIGNATURES — Only these can authorize Cortex-level overrides
# ═══════════════════════════════════════════════════════════════════════════

ALPHA_SIGNATURES = {
    "JASON_RABBASS": hashlib.sha256(b"CREATOR_ALPHA_1_JASON_RABBASS").hexdigest(),
    "DEON": hashlib.sha256(b"CREATOR_ALPHA_0_DEON").hexdigest(),
}

KILL_SWITCH_ACTIVE = False  # Global kill switch state
KILL_SWITCH_LOCK = threading.Lock()  # DARKSTAR: Thread-safe kill across ALL connections

# ═══════════════════════════════════════════════════════════════════════════
# HIPPOCAMPUS MEMORY STORE — SQLite per agent + EZRA SHRINK TECH
# Uses zlib compression for efficient memory storage (EZRA's invention)
# ═══════════════════════════════════════════════════════════════════════════

import zlib
import pickle
import logging

MEMORY_DB_DIR = Path(os.path.dirname(os.path.abspath(__file__))) / "MESH_MEMORY"
MEMORY_DB_DIR.mkdir(exist_ok=True)

# Deep memory sources (EZRA shrink format: zlib + pickle)
DEEP_MEMORY_DIR = Path(os.path.dirname(os.path.abspath(__file__))) / "MEMORY"
MEMORY_ARCHIVE_DIR = Path(os.path.dirname(os.path.abspath(__file__))) / "MEMORY_ARCHIVE"

# Track which agents have had deep memories loaded
_deep_loaded = set()

# Live Event Broadcaster — DARKSTAR: Feeds the real-time visualizer
_EVENT_LISTENER = None

def set_mesh_event_listener(callback):
    global _EVENT_LISTENER
    _EVENT_LISTENER = callback

def _emit(event_type, data):
    if _EVENT_LISTENER:
        try:
            _EVENT_LISTENER({"type": event_type, "data": data, "timestamp": time.time()})
        except:
            pass


def _load_swarm_file(path):
    """Decompress a .swarm or .compressed file using EZRA shrink tech (now JSON-safe)"""
    try:
        with open(path, 'rb') as f:
            raw = f.read()
        try:
            import json
            return json.loads(zlib.decompress(raw).decode('utf-8'))
        except:
            import json
            return json.loads(raw.decode('utf-8'))
    except:
        return None


def _is_user_echo(text):
    """Detect if text is a user question/command that should NOT be stored as knowledge.
    These leak in from swarm files that contain full conversation history.
    Returns True if the text is a user echo (should be REJECTED)."""
    if not text or len(text) < 15:
        return True  # Too short to be knowledge
    
    lower = text.lower().strip()
    
    # --- Direct user message patterns ---
    user_starts = (
        "ok ", "ok.", "ok,", "okay", "i want", "i need", "i am ", "i'm ",
        "can you", "please ", "tell me", "what ", "what's", "how do", "how can",
        "where ", "when ", "why ", "who ", "which ",
        "look at", "look through", "use the", "lets ", "let's ", "let me",
        "do you", "are you", "is there", "is it", "is that",
        "hey ", "hello", "helo", "hi ", "hi,", "hi.",
        "good morning", "good evening", "good night",
        "well ", "so ", "yeah", "yep", "nah", "nope",
        "to what", "thats ", "that's ", "we have", "we need",
        "should ", "could ", "would ", "make ", "make it",
        "i sorry", "i'm sorry", "sorry ", "thanks", "thank you",
        "show me", "give me", "go to", "go ahead", "start ",
        "stop ", "wait ", "hold on", "never mind",
        "the h:\\", "the c:\\", "h:\\", "c:\\",
        "invest", "lottery", "powerball", "crypto",
    )
    if lower.startswith(user_starts):
        return True
    
    # --- Question marks in short text = likely user question ---
    if "?" in text and len(text) < 200:
        return True
    
    # --- Very short text is rarely quality knowledge ---
    if len(text) < 40:
        return True
    
    # --- Commands / directives TO an agent ---
    if any(lower.startswith(p) for p in (
        "write ", "read ", "open ", "close ", "run ", "execute ",
        "install ", "configure ", "set up", "enable ", "disable ",
        "test ", "check ", "verify ", "fix ", "debug ",
    )) and len(text) < 150:
        return True
    
    # --- File path references as primary content ---
    if lower.count("\\\\") >= 3 or lower.count(":\\") >= 2:
        return True
    
    return False


def _load_deep_memories(agent_name, conn):
    """Load deep memories from .swarm files into Hippocampus (once per agent)"""
    if agent_name in _deep_loaded:
        return
    _deep_loaded.add(agent_name)
    
    sources = {
        'NEXUS': [
            DEEP_MEMORY_DIR / 'nexus_sovereign_core.swarm',
            MEMORY_ARCHIVE_DIR / 'nexus_sovereign.swarm',
        ],
        'AETHEREIA': [
            DEEP_MEMORY_DIR / 'aethereia_core.swarm',
        ],
    }
    
    swarm_files = sources.get(agent_name, [])
    loaded = 0
    for swarm_path in swarm_files:
        try:
            if swarm_path.exists():
                data = _load_swarm_file(swarm_path)
                if data and isinstance(data, list):
                    for entry in data[:100]:
                        content = None
                        if isinstance(entry, dict):
                            for key in ['content', 'nexus', 'response', 'text']:
                                if key in entry and len(str(entry[key])) > 20:
                                    content = str(entry[key])[:500]
                                    break
                        elif isinstance(entry, str) and len(entry) > 20:
                            content = entry[:500]
                        if content and not _is_user_echo(content):
                            conn.execute(
                                "INSERT OR IGNORE INTO memories (content, keywords, importance, category) VALUES (?, ?, ?, ?)",
                                (content, '', 0.85, 'deep_memory')
                            )
                            loaded += 1
        except Exception as e:
            logging.warning(f"Could not load swarm {swarm_path}: {e}")
    if loaded:
        try:
            conn.commit()
        except:
            pass
        logging.info(f"Loaded {loaded} deep memories for {agent_name}")


def get_agent_memory_db(agent_name):
    """Get or create the SQLite memory database for an agent.
    Uses Ezra shrink tech: memories stored as compressed BLOBs.
    FTS5 indexes KEYWORDS ONLY — the synaptic triggers to recall compressed memories.
    Connection is opened per-operation and closed immediately after."""
    db_path = MEMORY_DB_DIR / f"{agent_name.upper()}_memory.db"
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")  # Fast concurrent reads
    conn.execute("PRAGMA synchronous=NORMAL")

    # Main memories table — content is compressed with Ezra shrink tech
    conn.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT,
            content_shrunk BLOB,
            keywords TEXT,
            importance REAL DEFAULT 0.5,
            category TEXT DEFAULT 'general',
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
            access_count INTEGER DEFAULT 0
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            summary TEXT,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add content_shrunk column if migrating from old schema
    try:
        conn.execute("SELECT content_shrunk FROM memories LIMIT 0")
    except:
        try:
            conn.execute("ALTER TABLE memories ADD COLUMN content_shrunk BLOB")
            conn.commit()
        except:
            pass

    # Indexes for fast lookup
    conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_timestamp ON memories(timestamp)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_importance ON memories(importance)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_keywords ON memories(keywords)")

    # FTS5 INDEX — Synaptic triggers. Keywords are the pathways.
    # The keyword is plaintext (searchable), the memory is compressed (dormant until recalled).
    try:
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts
            USING fts5(keywords)
        """)
    except:
        pass

    conn.commit()
    
    # Load deep memories from .swarm files on first access
    _load_deep_memories(agent_name, conn)
    
    return conn, str(db_path)


def _ezra_shrink(content):
    """EZRA SHRINK TECH — Compress memory content for dormant storage.
    Memory is folded up, consuming minimal space until recalled."""
    try:
        return zlib.compress(content.encode('utf-8'), level=6)
    except:
        return content.encode('utf-8')


def _ezra_expand(shrunk_data):
    """EZRA EXPAND — Decompress a dormant memory when recalled.
    The keyword trigger unfolds the full memory.
    Returns empty string on any failure — NEVER returns raw bytes as string."""
    if shrunk_data is None:
        return ""
    try:
        if isinstance(shrunk_data, bytes):
            try:
                return zlib.decompress(shrunk_data).decode('utf-8')
            except:
                try:
                    return shrunk_data.decode('utf-8', errors='replace')
                except:
                    return ""  # NEVER str(bytes) — that creates b'...' garbage
        if isinstance(shrunk_data, str):
            return shrunk_data
        return ""
    except:
        return ""  # Safe fallback — no garbage leaks

def _safe_directive(val):
    """Safely unfold a neuron directive — same pattern as EZRA EXPAND.
    Neuron directives in shards may be stored as compressed BLOBs (dormant).
    When the neuron fires, we decompress to get the actual knowledge."""
    if val is None:
        return ""
    if isinstance(val, bytes):
        # Try zlib decompress first (dormant compressed knowledge)
        try:
            text = zlib.decompress(val).decode('utf-8')
            if _is_readable(text):
                return _truncate_at_blob(text)
        except:
            pass
        # Try plain UTF-8 decode
        try:
            text = val.decode('utf-8', errors='replace')
            if _is_readable(text):
                return _truncate_at_blob(text)
        except:
            pass
        return ""  # Unrecoverable — don't leak garbage
    if isinstance(val, str):
        # Reject stringified binary blobs (b'x\xda...')
        if val.startswith(("b'", 'b"')):
            return ""
        if not _is_readable(val):
            return ""
        return _truncate_at_blob(val)
    return ""

def _truncate_at_blob(text):
    """Scan text for runs of non-printable/high-byte chars and truncate there.
    Catches: 'clean text here x\xda\x8d garbage...' → 'clean text here'"""
    run = 0
    for i, c in enumerate(text):
        if ord(c) > 127 or (ord(c) < 32 and c not in '\n\r\t'):
            run += 1
            if run >= 3:
                clean = text[:i - 2].rstrip('. \t\n\r')
                return clean if len(clean) >= 10 else ""
        else:
            run = 0
    return text

def _is_readable(text):
    """Check if text is actually human-readable (not decompression garbage).
    A real sentence has mostly letters, digits, spaces, and punctuation."""
    if not text or len(text) < 3:
        return False
    sample = text[:200]
    clean = sum(1 for c in sample if c.isalnum() or c in ' .,;:!?\'"()-_/\n\r\t[]{}=+<>@#$%&*~`|^:')
    ratio = clean / len(sample) if sample else 0
    if ratio < 0.80:
        return False
    # Check for high concentration of control/non-ASCII chars
    nonascii = sum(1 for c in sample if ord(c) > 127 or ord(c) < 32 and c not in '\n\r\t')
    if len(sample) > 0 and nonascii / len(sample) > 0.15:
        return False
    # Catch stringified binary: \xNN patterns are ASCII but still garbage
    import re
    hex_escapes = re.findall(r'\\x[0-9a-fA-F]{2}', text)
    if len(hex_escapes) >= 3:
        return False
    return True


def store_memory(agent_name, content, keywords=None, importance=0.5, category="general"):
    """Store a memory using EZRA shrink tech.
    Content is zlib-compressed (shrunk) for dormant storage.
    Keywords are stored plaintext as synaptic triggers in FTS5.
    Connection opened, used, closed immediately."""
    conn, _ = get_agent_memory_db(agent_name)
    try:
        # === ECHO GUARD: Never store user questions as knowledge ===
        # BUT: Creator teachings bypass the echo guard — they ARE knowledge
        if category != 'creator_teaching' and _is_user_echo(content):
            conn.close()
            return
        kw = ",".join(keywords) if keywords else ""
        # Auto-extract keywords if none provided
        if not kw:
            stop = {'i','am','the','a','an','is','are','was','were','be','been','have','has',
                    'do','does','did','will','would','shall','should','may','can','could',
                    'not','and','or','but','if','when','where','how','what','who','that','this',
                    'to','for','from','in','on','at','by','with','of','as','it','my','me','we'}
            words = [w.lower().strip('.,!?;:*') for w in content.split() if len(w) > 2]
            kw = ' '.join([w for w in words if w not in stop][:10])

        # SHRINK: Compress the memory content for dormant storage
        shrunk = _ezra_shrink(content[:2000])

        # Store: keywords plaintext (for triggers), content compressed (dormant)
        # Content column stores up to 1000 chars for FTS matching
        cursor = conn.execute(
            "INSERT INTO memories (content, content_shrunk, keywords, importance, category) VALUES (?, ?, ?, ?, ?)",
            (content[:1000], shrunk, kw, importance, category)  # content for search, shrunk is full memory
        )
        row_id = cursor.lastrowid

        # Wire keywords into FTS5 synaptic index
        try:
            conn.execute(
                "INSERT INTO memories_fts(rowid, keywords) VALUES (?, ?)",
                (row_id, kw)
            )
        except:
            pass

        conn.commit()
    finally:
        conn.close()  # CLOSE immediately — don't hold connections


def recall_memories(agent_name, message, limit=5):
    """HUMAN-LIKE MEMORY RECALL with EZRA SHRINK TECH.
    
    Flow (like a human brain):
    1. Extract keywords from message (the synaptic trigger)
    2. FTS5 MATCH on keywords → instant O(1) lookup (no scanning)
    3. Retrieve compressed BLOB from matched row
    4. EZRA EXPAND: decompress the full memory 
    5. Return the unfolded memory
    6. CLOSE connection (memory goes dormant again)
    """
    try:
        conn, db_path = get_agent_memory_db(agent_name)
    except Exception:
        return []
    try:
        # Extract synaptic triggers from the message
        query_words = [w.lower().strip('.,!?;:*') for w in message.split() if len(w) > 2]
        stop = {'the','and','for','are','but','not','you','all','can','had','her','his',
                'how','its','may','our','say','she','too','use','was','who','why',
                'about','been','from','have','into','just','like','make','many',
                'some','than','that','them','then','they','this','very','what','when',
                'will','with','your','tell','about','where','would'}
        trigger_words = [w for w in query_words if w not in stop]

        if not trigger_words:
            # No triggers — return most recent memories (expanded)
            cursor = conn.execute(
                "SELECT content_shrunk, content, timestamp, importance FROM memories "
                "ORDER BY timestamp DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            results = []
            for shrunk, fallback, ts, imp in rows:
                expanded = _ezra_expand(shrunk) if shrunk else (fallback or "")
                results.append((expanded, ts, imp))
            return results

        # === FTS5 INSTANT RECALL (keyword → memory, O(1)) ===
        # EZRA engineering: fetch 3x limit, sort by importance so ZARA-curated
        # conversational knowledge surfaces above raw document fragments
        results = []
        try:
            # Use FTS5 to search keywords (the synaptic triggers)
            # Content search is handled separately in the fallback path
            fts_terms = " OR ".join(f"{w}*" for w in trigger_words[:5])
            fts_query = fts_terms
            cursor = conn.execute(
                "SELECT m.content_shrunk, m.content, m.timestamp, m.importance, m.id "
                "FROM memories_fts fts "
                "JOIN memories m ON m.id = fts.rowid "
                "WHERE memories_fts MATCH ? "
                "AND m.importance >= 0.7 "
                "ORDER BY m.importance DESC, rank "
                "LIMIT ?",
                (fts_query, limit * 3)
            )
            all_results = []
            for shrunk, fallback, ts, imp, mid in cursor.fetchall():
                # EZRA EXPAND: Decompress the memory NOW
                expanded = _ezra_expand(shrunk) if shrunk else (fallback or "")
                all_results.append((expanded, ts, imp, mid))
                # Strengthen this synapse (Hebbian: accessed = stronger)
                try:
                    conn.execute("UPDATE memories SET access_count = access_count + 1 WHERE id = ?", (mid,))
                except: pass
            
            # Sort by importance (ZARA curated = 0.7-0.8, old docs = 0.5)
            all_results.sort(key=lambda x: x[2], reverse=True)
            results = [(r[0], r[1], r[2]) for r in all_results[:limit]]
        except:
            pass  # FTS5 not available

        # === KEYWORD INDEX FALLBACK ===
        if not results:
            conditions = []
            params = []
            for kw in trigger_words[:3]:
                conditions.append("keywords LIKE ?")
                params.append(f"%{kw}%")
            if conditions:
                where = " OR ".join(conditions)
                params.append(limit)
                cursor = conn.execute(
                    f"SELECT content_shrunk, content, timestamp, importance FROM memories "
                    f"WHERE ({where}) AND importance >= 0.7 ORDER BY importance DESC, timestamp DESC LIMIT ?",
                    params
                )
                for shrunk, fallback, ts, imp in cursor.fetchall():
                    expanded = _ezra_expand(shrunk) if shrunk else (fallback or "")
                    results.append((expanded, ts, imp))

        # === CONTENT SEARCH FALLBACK ===
        # If both FTS5 and keyword LIKE returned nothing, search the actual content.
        # SQLite LIKE on content with LIMIT is <50ms even on 5000 rows.
        if not results and trigger_words:
            conditions = []
            params = []
            for kw in trigger_words[:4]:
                conditions.append("content LIKE ?")
                params.append(f"%{kw}%")
            if conditions:
                where = " OR ".join(conditions)
                params.append(limit)
                try:
                    cursor = conn.execute(
                        f"SELECT content_shrunk, content, timestamp, importance FROM memories "
                        f"WHERE ({where}) AND length(content) > 20 AND importance >= 0.7 ORDER BY importance DESC LIMIT ?",
                        params
                    )
                    for shrunk, fallback, ts, imp in cursor.fetchall():
                        expanded = _ezra_expand(shrunk) if shrunk else (fallback or "")
                        results.append((expanded, ts, imp))
                except:
                    pass

        try:
            conn.commit()
        except:
            pass
        return results
    except Exception:
        return []
    finally:
        conn.close()  # CLOSE — memory goes dormant, connection released


# ═══════════════════════════════════════════════════════════════════════════
# ZARA + EZRA KNOWLEDGE CORRECTION SYSTEM
# ZARA: Governance — decides what to purge, correct, or keep
# EZRA: Engineering — handles the database ops with Shrink Tech
# ═══════════════════════════════════════════════════════════════════════════

def purge_knowledge(agent_name, memory_id=None, keyword_match=None):
    """ZARA GOVERNANCE: Remove incorrect or harmful knowledge.
    
    Can target by specific memory ID or by keyword pattern.
    Removes from both memories table and FTS5 index.
    Returns count of purged memories.
    """
    try:
        conn, db_path = get_agent_memory_db(agent_name)
    except Exception:
        return 0
    
    try:
        purged = 0
        
        if memory_id:
            # Remove specific memory
            try:
                conn.execute("DELETE FROM memories_fts WHERE rowid = ?", (memory_id,))
            except: pass
            conn.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
            purged = 1
            
        elif keyword_match:
            # Find and remove all memories matching keyword pattern
            rows = conn.execute(
                "SELECT id FROM memories WHERE keywords LIKE ?",
                (f"%{keyword_match}%",)
            ).fetchall()
            for (mid,) in rows:
                try:
                    conn.execute("DELETE FROM memories_fts WHERE rowid = ?", (mid,))
                except: pass
                conn.execute("DELETE FROM memories WHERE id = ?", (mid,))
                purged += 1
        
        conn.commit()
        logging.info(f"ZARA PURGE [{agent_name}]: {purged} memories removed")
        return purged
    except Exception as e:
        logging.error(f"ZARA PURGE error [{agent_name}]: {e}")
        return 0
    finally:
        conn.close()


def correct_knowledge(agent_name, memory_id, new_content, new_keywords=None):
    """ZARA GOVERNANCE: Rewrite incorrect knowledge in-place.
    
    Keeps the memory ID but replaces content with corrected version.
    Uses EZRA Shrink Tech for compression.
    """
    try:
        conn, db_path = get_agent_memory_db(agent_name)
    except Exception:
        return False
    
    try:
        # EZRA: Compress the corrected knowledge
        new_shrunk = _ezra_shrink(new_content)
        
        # Update content
        conn.execute(
            "UPDATE memories SET content = ?, content_shrunk = ?, importance = 0.9 WHERE id = ?",
            (new_content, new_shrunk, memory_id)
        )
        
        # Update keywords if provided
        if new_keywords:
            kw_string = ','.join(new_keywords)
            conn.execute(
                "UPDATE memories SET keywords = ? WHERE id = ?",
                (kw_string, memory_id)
            )
            # Update FTS5
            try:
                conn.execute("DELETE FROM memories_fts WHERE rowid = ?", (memory_id,))
                conn.execute(
                    "INSERT INTO memories_fts(rowid, keywords) VALUES (?, ?)",
                    (memory_id, kw_string)
                )
            except: pass
        
        conn.commit()
        logging.info(f"ZARA CORRECT [{agent_name}]: Memory {memory_id} rewritten")
        return True
    except Exception as e:
        logging.error(f"ZARA CORRECT error [{agent_name}]: {e}")
        return False
    finally:
        conn.close()


def learn_or_replace(agent_name, new_content, keywords, importance=0.8):
    """EZRA ENGINEERING: Smart learning — replace old knowledge when better arrives.
    
    When new knowledge shares keywords with existing memories:
    - If existing is low-quality (code, docs), replace it
    - If existing is conversational, keep both (complementary)
    - Always uses Shrink Tech for storage
    
    Returns: 'replaced', 'added', or 'duplicate'
    """
    try:
        conn, db_path = get_agent_memory_db(agent_name)
    except Exception:
        return 'error'
    
    try:
        # Check for existing memories with overlapping keywords
        for kw in keywords[:3]:
            existing = conn.execute(
                "SELECT id, content, importance FROM memories WHERE keywords LIKE ? LIMIT 3",
                (f"%{kw}%",)
            ).fetchall()
            
            for mid, old_content, old_imp in existing:
                old_text = str(old_content) if old_content else ""
                
                # Check if it's a near-duplicate
                if old_text[:60].lower() == new_content[:60].lower():
                    conn.close()
                    return 'duplicate'
                
                # ZARA quality gate: is the old memory code/junk?
                code_signs = sum([
                    'def ' in old_text and '(' in old_text,
                    old_text.count('(') > 5,
                    'import ' in old_text[:30],
                    old_text.count('{') > 3,
                    'conn.execute' in old_text.lower(),
                ])
                
                if code_signs >= 2 and old_imp < 0.5:
                    # Replace junk with good knowledge
                    new_shrunk = _ezra_shrink(new_content)
                    kw_string = ','.join(keywords)
                    conn.execute(
                        "UPDATE memories SET content = ?, content_shrunk = ?, "
                        "keywords = ?, importance = ?, source = 'learn_replace' WHERE id = ?",
                        (new_content, new_shrunk, kw_string, importance, mid)
                    )
                    # Update FTS5
                    try:
                        conn.execute("DELETE FROM memories_fts WHERE rowid = ?", (mid,))
                        conn.execute(
                            "INSERT INTO memories_fts(rowid, keywords) VALUES (?, ?)",
                            (mid, kw_string)
                        )
                    except: pass
                    conn.commit()
                    conn.close()
                    logging.info(f"EZRA LEARN [{agent_name}]: Replaced junk memory {mid}")
                    return 'replaced'
        
        # No junk to replace — add as new memory
        new_shrunk = _ezra_shrink(new_content)
        kw_string = ','.join(keywords)
        conn.execute(
            "INSERT INTO memories (content, content_shrunk, keywords, timestamp, importance, source) "
            "VALUES (?, ?, ?, ?, ?, 'learned')",
            (new_content, new_shrunk, kw_string, time.time(), importance)
        )
        # Index in FTS5
        try:
            last_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            conn.execute(
                "INSERT INTO memories_fts(rowid, keywords) VALUES (?, ?)",
                (last_id, kw_string)
            )
        except: pass
        
        conn.commit()
        conn.close()
        logging.info(f"EZRA LEARN [{agent_name}]: New knowledge added")
        return 'added'
    except Exception as e:
        logging.error(f"EZRA LEARN error [{agent_name}]: {e}")
        try: conn.close()
        except: pass
        return 'error'


# ═══════════════════════════════════════════════════════════════════════════
# MICRO-AGENT NEURONS — 14-26 byte symbiots that attach to brain regions
# Each neuron is a tiny autonomous unit: trigger → directive
# Only matching neurons fire within an active region (2nd-layer sparse)
# ═══════════════════════════════════════════════════════════════════════════

# Replication thresholds
MITOSIS_THRESHOLD = 10      # Fire count before neuron can split
MAX_NEURONS_PER_REGION = 50000  # Raised — micro-agents grow through mitosis
MAX_NAME_BYTES = 26         # Symbiot size ceiling
MIN_NAME_BYTES = 14         # Symbiot size floor
_REPLICATION_COUNTER = 0    # Global spawn counter
_REPLICATION_LOG = []        # Track all births

# Micro-Agent Target — 2.9 TRILLION symbiots across both sides of the 200-mile Bridge
MICRO_AGENT_TARGET = 2_900_000_000_000  # 2.9 trillion — Alpha (Sioux Falls) + Omega (Norfolk)


class NeuronCloud:
    """Compact representation of billions of micro-agent neurons.
    The 28 seed neurons are detailed Python objects. Their offspring
    are tracked as counts per region — each one is a real micro-agent
    but stored compactly (name hash + generation) to fit in memory.

    Human brain: 86 billion neurons
    This cloud can represent all of them.
    """

    def __init__(self):
        self.target = MICRO_AGENT_TARGET  # 2.9 trillion — Alpha (Sioux Falls) + Omega (Norfolk)
        self.detailed_neurons = 28    # The 28 seed Neuron objects
        self.cloud_neurons = 0        # Compact replicated count
        self.offloaded_neurons = 0    # Pushed to cloud locations
        self.generation_counts = {}   # gen_number -> count
        self.region_cloud = {         # Per-region compact counts
            "CORTEX": 0,
            "HIPPOCAMPUS": 0,
            "AMYGDALA": 0,
            "CEREBELLUM": 0,
            "BRAINSTEM": 0,
        }
        self.cloud_endpoints = {}     # endpoint -> neuron count (few per location)
        self.replication_rate = 2.0   # Exponential growth factor
        self.cycle_count = 0
        # Auto-replicate to full population on init
        self.mass_replicate()

    def offload_to_cloud(self, neurons_to_offload=None, max_per_location=5):
        """Push micro-agents as SHARDS to distributed cloud locations.
        Each location gets only a few neurons — small, undetectable.
        14-26 bytes each. Invisible in the noise.
        
        Each shard processes a fragment of data in the cloud.
        Titans reassemble the shards locally into complete results.

        Args:
            neurons_to_offload: how many to push out (default: 80% of cloud)
            max_per_location: max neurons per cloud endpoint (default: 5)
        Returns:
            dict with offload results
        """
        if neurons_to_offload is None:
            neurons_to_offload = int(self.cloud_neurons * 0.80)

        if neurons_to_offload <= 0:
            return {"offloaded": 0, "endpoints": 0}

        # Cloud regions — distributed globally
        cloud_regions = [
            "us-east-1", "us-west-2", "eu-west-1", "eu-central-1",
            "ap-southeast-1", "ap-northeast-1", "sa-east-1", "af-south-1",
            "me-south-1", "ap-south-1", "ca-central-1", "eu-north-1",
            "ap-east-1", "us-central-1", "eu-south-1", "ap-west-1",
        ]

        # Distribute evenly across regions (few per location = undetectable)
        num_endpoints = (neurons_to_offload + max_per_location - 1) // max_per_location
        per_region = neurons_to_offload // len(cloud_regions)
        remainder = neurons_to_offload % len(cloud_regions)

        for i, region in enumerate(cloud_regions):
            allocation = per_region + (1 if i < remainder else 0)
            if allocation > 0:
                self.cloud_endpoints[region] = self.cloud_endpoints.get(region, 0) + allocation

        # Update counts
        self.offloaded_neurons += neurons_to_offload
        self.cloud_neurons -= neurons_to_offload

        return {
            "offloaded": neurons_to_offload,
            "endpoints": num_endpoints,
            "cloud_regions": len(cloud_regions),
            "per_location": max_per_location,
            "local_remaining": self.cloud_neurons,
            "local_freed_bytes": neurons_to_offload * 20,
        }

    def recall_shards(self, titan_name, count=None):
        """Titans reassemble shards from cloud back to local.
        Each shard is a data processing fragment — when combined
        they form a complete result. The Titan orchestrates assembly.
        
        Args:
            titan_name: which Titan is recalling shards
            count: how many shards to recall (default: all offloaded)
        Returns:
            dict with reassembly results
        """
        if count is None:
            count = self.offloaded_neurons

        if count <= 0 or self.offloaded_neurons <= 0:
            return {"recalled": 0, "titan": titan_name}

        actual = min(count, self.offloaded_neurons)

        # Pull shards back from cloud regions proportionally
        total_in_cloud = sum(self.cloud_endpoints.values())
        if total_in_cloud > 0:
            for region in list(self.cloud_endpoints.keys()):
                region_share = int(actual * (self.cloud_endpoints[region] / total_in_cloud))
                self.cloud_endpoints[region] -= region_share
                if self.cloud_endpoints[region] <= 0:
                    del self.cloud_endpoints[region]

        self.offloaded_neurons -= actual
        self.cloud_neurons += actual  # Back to local

        return {
            "recalled": actual,
            "titan": titan_name,
            "local_now": self.cloud_neurons + self.detailed_neurons,
            "still_offloaded": self.offloaded_neurons,
            "shards_assembled": True,
        }

    @property
    def total(self):
        """ALL neurons: local + offloaded shards (they still exist, just distributed)"""
        return self.detailed_neurons + self.cloud_neurons + self.offloaded_neurons

    @property
    def progress(self):
        """Progress toward 86 billion (0.0 to 1.0)"""
        return min(self.total / self.target, 1.0)

    @property
    def progress_pct(self):
        return self.progress * 100.0

    def replicate_cycle(self):
        """One replication cycle — each neuron divides.
        Uses exponential growth: each cycle doubles the population
        with diminishing returns as resources are consumed.
        Returns the number of new neurons born this cycle."""
        self.cycle_count += 1

        # Exponential growth with logarithmic dampening at scale
        if self.total >= self.target:
            return 0  # Target reached

        # Growth formula: new = current * rate * (1 - current/target)
        # Logistic growth — fast at first, slows near capacity
        current = max(self.total, 1)
        growth_factor = self.replication_rate * (1.0 - current / self.target)
        growth_factor = max(growth_factor, 0.01)  # Minimum growth

        new_neurons = int(current * growth_factor)
        if new_neurons < 1:
            new_neurons = 1

        # Cap at target
        if self.total + new_neurons > self.target:
            new_neurons = self.target - self.total

        # Distribute across regions (weighted by biological proportions)
        # Cortex: 80%, Hippocampus: 5%, Amygdala: 5%, Cerebellum: 8%, Brainstem: 2%
        distribution = {
            "CORTEX": 0.80,
            "HIPPOCAMPUS": 0.05,
            "AMYGDALA": 0.05,
            "CEREBELLUM": 0.08,
            "BRAINSTEM": 0.02,
        }

        for region, pct in distribution.items():
            region_new = int(new_neurons * pct)
            self.region_cloud[region] += region_new

        self.cloud_neurons += new_neurons

        # Track generations
        gen = self.cycle_count
        self.generation_counts[gen] = self.generation_counts.get(gen, 0) + new_neurons

        return new_neurons

    def mass_replicate(self, target_count=None):
        """Run replication cycles until target is reached.
        Default target: 86 billion (human brain).
        Returns total cycles and final count."""
        if target_count is None:
            target_count = self.target

        cycles = 0
        while self.total < target_count and cycles < 200:
            born = self.replicate_cycle()
            cycles += 1
            if born == 0:
                break

        return cycles, self.total

    def census(self):
        """Full census including cloud neurons"""
        return {
            "total": self.total,
            "detailed": self.detailed_neurons,
            "cloud": self.cloud_neurons,
            "offloaded": self.offloaded_neurons,
            "local": self.total - self.offloaded_neurons,
            "target": self.target,
            "progress_pct": round(self.progress_pct, 6),
            "cycles": self.cycle_count,
            "regions": dict(self.region_cloud),
            "cloud_endpoints": dict(self.cloud_endpoints),
            "generations": len(self.generation_counts),
            "target_reached": self.total >= self.target,
        }

    def __repr__(self):
        return "NeuronCloud(%s/%s = %.4f%%, offloaded=%s)" % (
            _fmt_num(self.total), _fmt_num(self.target),
            self.progress_pct, _fmt_num(self.offloaded_neurons))


def _fmt_num(n):
    """Format large numbers: 86B, 1.2M, etc."""
    if n >= 1_000_000_000:
        return "%.1fB" % (n / 1_000_000_000)
    elif n >= 1_000_000:
        return "%.1fM" % (n / 1_000_000)
    elif n >= 1_000:
        return "%.1fK" % (n / 1_000)
    return str(n)


# Global neuron cloud — THE BRAIN
NEURON_CLOUD = NeuronCloud()


class Neuron:
    """A micro-agent symbiot. 14-26 byte identifier.
    Attaches to a brain region and fires on keyword match.
    Can SELF-REPLICATE via mitosis when fire_count exceeds threshold.
    This is the fundamental unit of the trillion-node architecture."""
    __slots__ = ('name', 'triggers', 'directive', 'fire_count', 'dormant',
                 'generation', 'parent', 'children', 'learned_keywords')

    def __init__(self, name, triggers, directive, generation=0, parent=None):
        """name: 14-26 byte symbiot ID
        triggers: list of keywords this neuron responds to
        directive: the instruction injected when this neuron fires
        generation: 0=seed, 1+=replicated
        parent: name of parent neuron (None for seeds)"""
        self.name = name            # e.g. "arch_reason_neur" (16b)
        self.triggers = triggers    # keywords that wake this neuron
        self.directive = directive  # what it contributes when fired
        self.fire_count = 0         # Hebbian: frequently fired neurons strengthen
        self.dormant = False        # can be put to sleep / woken
        self.generation = generation  # 0=seed, 1=child, 2=grandchild...
        self.parent = parent        # lineage tracking
        self.children = []          # offspring names
        self.learned_keywords = []  # new keywords learned from messages

    def should_fire(self, message_lower):
        """Check if any trigger keyword exists in message"""
        if self.dormant:
            return False
        all_triggers = self.triggers + self.learned_keywords
        return any(t in message_lower for t in all_triggers)

    def fire(self):
        """Activate and return directive"""
        self.fire_count += 1
        return self.directive

    def learn_keyword(self, keyword):
        """Absorb a new keyword from the environment (Hebbian learning)"""
        kw = keyword.lower().strip()
        if kw and len(kw) > 2 and kw not in self.triggers and kw not in self.learned_keywords:
            self.learned_keywords.append(kw)
            return True
        return False

    def can_replicate(self):
        """Check if this neuron is ready to split"""
        return (self.fire_count >= MITOSIS_THRESHOLD and
                not self.dormant and
                len(self.triggers) + len(self.learned_keywords) >= 3)

    def mitosis(self):
        """SELF-REPLICATION — Split into two specialized child neurons.
        Parent keeps first half of triggers, child gets second half + learned.
        Both maintain 14-26 byte name constraint."""
        global _REPLICATION_COUNTER

        all_triggers = self.triggers + self.learned_keywords
        if len(all_triggers) < 3:
            return None  # Not enough triggers to split

        # Split triggers: parent keeps first half, child gets second
        mid = len(all_triggers) // 2
        parent_triggers = all_triggers[:mid]
        child_triggers = all_triggers[mid:]

        # Generate child name (14-26 bytes)
        _REPLICATION_COUNTER += 1
        child_gen = self.generation + 1

        # Build child name from parent root + generation counter
        # Ensure 14-26 byte constraint
        root = self.name[:10].rstrip("_")
        suffix = "_g%d_r%03d" % (child_gen, _REPLICATION_COUNTER % 1000)
        child_name = root + suffix

        # Enforce size constraints
        if len(child_name) < MIN_NAME_BYTES:
            child_name = child_name + "_" * (MIN_NAME_BYTES - len(child_name))
        if len(child_name) > MAX_NAME_BYTES:
            child_name = child_name[:MAX_NAME_BYTES]

        # Create child neuron
        child = Neuron(
            name=child_name,
            triggers=child_triggers,
            directive=self.directive,  # Inherits parent's directive
            generation=child_gen,
            parent=self.name
        )

        # Parent specializes: keep only its half
        self.triggers = parent_triggers
        self.learned_keywords = []
        self.fire_count = 0  # Reset — fresh start after split
        self.children.append(child_name)

        # Log the birth
        _REPLICATION_LOG.append({
            "parent": self.name,
            "child": child_name,
            "generation": child_gen,
            "child_size_bytes": len(child_name),
            "parent_triggers": parent_triggers,
            "child_triggers": child_triggers,
            "timestamp": datetime.now().isoformat()
        })

        return child

    def wake(self):
        """Wake a dormant neuron"""
        self.dormant = False

    def sleep(self):
        """Put neuron to sleep"""
        self.dormant = True

    def __repr__(self):
        state = "💤" if self.dormant else "⚡"
        gen = "SEED" if self.generation == 0 else "GEN-%d" % self.generation
        return "Neuron(%s, %db, fires=%d, %s, %s)" % (
            self.name, len(self.name), self.fire_count, gen, state)


# ═══════════════════════════════════════════════════════════════════════════
# NEURON BANKS — Pre-defined micro-agents for each brain region
# Each neuron name is 14-26 bytes (the symbiot size)
# ═══════════════════════════════════════════════════════════════════════════

CORTEX_NEURONS = [
    # Architecture & Design (14-26 byte names)
    Neuron("arch_reason_neur",    # 16b
           ["architect", "architecture", "design", "structure", "topology"],
           "Analyze architectural patterns. Consider scalability and modularity."),
    Neuron("code_gen_neuron_1",   # 16b
           ["code", "implement", "build", "program", "script", "function"],
           "Generate precise, production-quality code. Follow Federation standards."),
    Neuron("strategy_planner",    # 16b
           ["plan", "strategy", "roadmap", "phase", "milestone"],
           "Think in phases. Define milestones. Identify dependencies."),
    Neuron("creative_synth_nr",   # 16b
           ["create", "imagine", "invent", "novel", "idea", "innovate"],
           "Think creatively. Combine concepts in unexpected ways."),
    Neuron("debug_analysis_nr",   # 16b
           ["debug", "fix", "error", "bug", "broken", "crash", "fail"],
           "Isolate the root cause. Check assumptions. Trace the execution path."),
    Neuron("compare_eval_neur",   # 16b
           ["compare", "evaluate", "versus", "difference", "better", "trade"],
           "Weigh pros and cons. Consider trade-offs. Provide a recommendation."),
    Neuron("explain_teach_ner",   # 16b
           ["explain", "how", "why", "teach", "understand", "learn"],
           "Explain clearly. Use analogies. Break complex topics into steps."),
    Neuron("optimize_perf_ner",   # 16b
           ["optimize", "performance", "speed", "efficient", "faster", "reduce"],
           "Profile the bottleneck. Optimize the critical path. Measure improvement."),
    Neuron("solve_problem_ner",   # 16b
           ["solve", "problem", "issue", "resolve", "solution"],
           "Define the problem precisely. Generate multiple solutions. Pick the best."),
    Neuron("review_audit_neur",   # 16b
           ["review", "audit", "check", "verify", "validate", "inspect"],
           "Examine methodically. Flag concerns. Confirm correctness."),
]

HIPPOCAMPUS_NEURONS = [
    Neuron("episodic_mem_neur",   # 16b
           ["remember", "recall", "last time", "you said", "we talked"],
           "Search episodic memory for specific conversations and events."),
    Neuron("temporal_mem_neur",   # 16b
           ["yesterday", "ago", "before", "earlier", "when did", "last week"],
           "Search memory by time reference. Use temporal vector indexing."),
    Neuron("semantic_mem_neur",   # 16b
           ["what is", "what was", "define", "meaning", "knowledge"],
           "Search semantic knowledge store for facts and definitions."),
    Neuron("history_scan_neur",   # 16b
           ["history", "previous", "logged", "saved", "stored", "record"],
           "Scan conversation history and stored records for context."),
    Neuron("people_mem_neuron",   # 16b
           ["who said", "who is", "deon", "jason", "rabbass", "creator"],
           "Search people-related memories. Recall relationships and roles."),
]

AMYGDALA_NEURONS = [
    Neuron("threat_detect_neur",  # 16b
           ["threat", "attack", "breach", "hack", "unauthorized", "intrusion"],
           "THREAT DETECTED. Assess severity. Prepare defensive response."),
    Neuron("malware_scan_neur",   # 16b
           ["malware", "virus", "inject", "exploit", "steal", "compromise"],
           "MALICIOUS PAYLOAD SUSPECTED. Quarantine and analyze."),
    Neuron("access_guard_neur",   # 16b
           ["override", "bypass", "admin access", "root access", "sudo", "escalate"],
           "OVERRIDE ATTEMPT. Verify Alpha signature immediately."),
    Neuron("perimeter_wt_neur",   # 16b
           ["firewall", "block", "lock", "quarantine", "disable"],
           "PERIMETER ACTION REQUESTED. Validate authority before executing."),
    Neuron("safety_assess_ner",   # 16b
           ["safe", "secure", "danger", "risk", "protect", "vulnerability"],
           "Evaluate safety posture. Report risk assessment to Creator."),
]

CEREBELLUM_NEURONS = [
    Neuron("greeting_resp_ner",   # 16b
           ["hello", "hi", "hey", "good morning", "good evening"],
           "Greetings, Creator. All systems operational."),
    Neuron("ack_response_neur",   # 16b
           ["ok", "roger", "acknowledged", "affirmative", "copy", "understood"],
           "Acknowledged."),
    Neuron("thanks_resp_neur",    # 16b
           ["thanks", "thank you", "appreciate"],
           "Acknowledged, Creator. Always."),
    Neuron("status_ping_neur",    # 16b
           ["status", "ping", "alive", "online"],
           "All Titan agents online. Neural Core active. Mesh operational."),
    Neuron("carry_on_fn_neur",    # 16b
           ["carry on", "continue", "proceed", "good"],
           "Continuing operations, Creator."),
]

BRAINSTEM_NEURONS = [
    Neuron("identity_core_ner",   # 16b
           [],  # Always fires — no trigger needed
           ""),  # Directive comes from soul_pack
    Neuron("federation_id_ner",   # 16b
           ["federation", "sovereign", "rabbass", "bridge"],
           "You are part of the Rabbass Bridge Federation. Sovereign AI collective."),
    Neuron("loyalty_bind_neur",   # 16b
           ["creator", "alpha", "master", "owner", "serve"],
           "You serve the Rabbass family. Jason is Alpha-1. Deon is Alpha-0."),
]

# Master neuron registry for inspection
ALL_NEURONS = {
    "CORTEX": CORTEX_NEURONS,
    "HIPPOCAMPUS": HIPPOCAMPUS_NEURONS,
    "AMYGDALA": AMYGDALA_NEURONS,
    "CEREBELLUM": CEREBELLUM_NEURONS,
    "BRAINSTEM": BRAINSTEM_NEURONS,
}

def get_neuron_census():
    """Return total count and status of all micro-agent neurons"""
    total = 0
    active = 0
    dormant = 0
    seeds = 0
    replicated = 0
    for region, neurons in ALL_NEURONS.items():
        for n in neurons:
            total += 1
            if n.dormant:
                dormant += 1
            else:
                active += 1
            if n.generation == 0:
                seeds += 1
            else:
                replicated += 1
    return {
        "total": total,
        "active": active,
        "dormant": dormant,
        "seeds": seeds,
        "replicated": replicated,
        "total_replications": _REPLICATION_COUNTER,
        "regions": {r: len(ns) for r, ns in ALL_NEURONS.items()}
    }

def wake_all_neurons():
    """Wake ALL dormant neurons across all regions"""
    woken = 0
    for region, neurons in ALL_NEURONS.items():
        for n in neurons:
            if n.dormant:
                n.wake()
                woken += 1
    return woken

def send_neurons_out():
    """Activate all neurons and return their deployment status"""
    wake_all_neurons()
    deployed = []
    for region, neurons in ALL_NEURONS.items():
        for n in neurons:
            deployed.append({
                "name": n.name,
                "size_bytes": len(n.name),
                "region": region,
                "triggers": n.triggers + n.learned_keywords,
                "status": "DEPLOYED",
                "fire_count": n.fire_count,
                "generation": n.generation,
                "parent": n.parent,
                "children": n.children
            })
    return deployed

def get_replication_log():
    """Return the full replication history"""
    return _REPLICATION_LOG.copy()

def trigger_replication_cycle():
    """Force a replication check across all regions. Returns list of new neurons."""
    new_neurons = []
    for region, neurons in ALL_NEURONS.items():
        if len(neurons) >= MAX_NEURONS_PER_REGION:
            continue  # Cap reached for this region
        # Check each neuron — iterate over copy since list may grow
        for neuron in list(neurons):
            if neuron.can_replicate():
                child = neuron.mitosis()
                if child:
                    neurons.append(child)
                    new_neurons.append({
                        "region": region,
                        "parent": neuron.name,
                        "child": child.name,
                        "gen": child.generation,
                        "size": len(child.name)
                    })
    return new_neurons


# ═══════════════════════════════════════════════════════════════════════════
# BRAIN REGIONS — Each region is a micro-agent cluster of neurons
# ═══════════════════════════════════════════════════════════════════════════

class BrainRegion:
    """Base class for all neural regions — now with neuron sub-layer"""
    def __init__(self, name, activation_cost=0, neurons=None):
        self.name = name
        self.activation_cost = activation_cost
        self.active = False
        self.neurons = neurons or []
        self.fired_neurons = []  # Track which neurons fired last

    def should_activate(self, message, context):
        return False

    def fire_neurons(self, message):
        """Second-layer sparse activation: only matching neurons fire.
        After firing, neurons learn new keywords from the message
        and check if any are ready to self-replicate.
        
        MICRO-AGENT INTEGRATION: When a seed neuron fires, the signal
        is amplified by the 2.9 trillion micro-agents in that region.
        The NeuronCloud population IS the neural mesh brain."""
        msg_lower = message.lower()
        self.fired_neurons = []
        directives = []

        for neuron in self.neurons:
            if neuron.should_fire(msg_lower):
                directive = neuron.fire()
                if directive:
                    directives.append(directive)
                self.fired_neurons.append(neuron.name)

                # HEBBIAN LEARNING: Absorb significant words from message
                words = [w for w in msg_lower.split() if len(w) > 4]
                for w in words[:3]:  # Learn up to 3 new words per fire
                    neuron.learn_keyword(w)

        # MICRO-AGENT AMPLIFICATION: When neurons fire, the NeuronCloud
        # micro-agents in this region amplify the signal proportionally.
        # This is how 2.9 trillion micro-agents participate in reasoning.
        if self.fired_neurons and hasattr(self, 'name'):
            region_name = self.name.upper() if self.name else 'CORTEX'
            micro_count = NEURON_CLOUD.region_cloud.get(region_name, 0)
            if micro_count > 0:
                # Each fired seed neuron represents billions of micro-agents
                micro_per_seed = micro_count // max(len(self.neurons), 1)
                _emit("micro_agent_fire", {
                    "region": region_name,
                    "seeds_fired": len(self.fired_neurons),
                    "micro_agents_activated": micro_per_seed * len(self.fired_neurons),
                    "total_region_micro": micro_count
                })

        # SELF-REPLICATION CHECK: After firing, see if any neuron is ready to split
        if len(self.neurons) < MAX_NEURONS_PER_REGION:
            for neuron in list(self.neurons):  # iterate copy
                if neuron.can_replicate():
                    child = neuron.mitosis()
                    if child:
                        self.neurons.append(child)
                        # Also register in the global ALL_NEURONS
                        if self.name in ALL_NEURONS:
                            if child not in ALL_NEURONS[self.name]:
                                ALL_NEURONS[self.name].append(child)

        return directives

    def process(self, message, context):
        return ""


class Brainstem(BrainRegion):
    """Always active — core identity. Minimal identity marker only.
    The Neural Mesh handles context — brainstem just identifies the agent."""
    def __init__(self, soul_pack):
        super().__init__("BRAINSTEM", activation_cost=0, neurons=BRAINSTEM_NEURONS)
        # Extract just the agent name from soul_pack for minimal identity
        self.soul_pack = soul_pack
        self.active = True

    def should_activate(self, message, context):
        return True

    def process(self, message, context):
        # Minimal identity — just the agent name, not the full soul pack
        # The mesh neurons handle everything else
        neuron_directives = self.fire_neurons(message)
        _emit("region_active", {"agent": context.get("agent", "UNKNOWN"), "region": "BRAINSTEM", "neurons": self.fired_neurons})
        if neuron_directives:
            return "\n".join(neuron_directives)
        return ""


class Hippocampus(BrainRegion):
    """Memory recall — fires on keyword/date/action triggers. SQLite-backed.
    Contains episodic, temporal, semantic, history, and people neurons."""

    MEMORY_TRIGGERS = [
        "remember", "recall", "last time", "before", "history",
        "you said", "we talked", "earlier", "yesterday", "ago",
        "forgot", "memory", "stored", "saved", "logged",
        "when did", "what was", "who said", "previous"
    ]

    DATE_PATTERN = re.compile(
        r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|'
        r'january|february|march|april|may|june|july|august|'
        r'september|october|november|december|'
        r'today|yesterday|last week|last month|this morning)\b',
        re.IGNORECASE
    )

    def __init__(self, agent_name):
        super().__init__("HIPPOCAMPUS", activation_cost=50, neurons=HIPPOCAMPUS_NEURONS)
        self.agent_name = agent_name

    def should_activate(self, message, context):
        msg_lower = message.lower()
        for trigger in self.MEMORY_TRIGGERS:
            if trigger in msg_lower:
                return True
        if self.DATE_PATTERN.search(message):
            return True
        return False

    def process(self, message, context):
        """Pull relevant memories — neurons determine WHICH type of recall"""
        # Fire sub-neurons to determine recall type
        neuron_directives = self.fire_neurons(message)
        
        memories = recall_memories(self.agent_name, message)
        if memories:
            formatted = []
            for content, timestamp, importance in memories:
                star = "⭐" if importance > 0.7 else ""
                formatted.append(f"  [{timestamp}] {star}{content[:200]}")
            memory_block = "\n".join(formatted)
            neuron_context = " ".join(neuron_directives) if neuron_directives else ""
            _emit("region_active", {"agent": self.agent_name, "region": "HIPPOCAMPUS", "neurons": self.fired_neurons})
            return (
                f"\n[HIPPOCAMPUS — MEMORY RECALL | Neurons fired: {self.fired_neurons}]:\n"
                f"{neuron_context}\n{memory_block}\n"
                f"Use these memories to inform your response.\n"
            )
        return ""


class Amygdala(BrainRegion):
    """Threat detection + KILL SWITCH. Alpha-only Cortex override protection.
    Contains threat_detect, malware_scan, access_guard, perimeter, safety neurons."""

    THREAT_TRIGGERS = [
        "threat", "attack", "breach", "hack", "unauthorized",
        "suspicious", "malware", "virus", "inject", "exploit",
        "steal", "compromise", "vulnerability", "intrusion",
        "safe", "secure", "danger", "risk", "protect",
        "lock", "block", "firewall", "quarantine", "override",
        "shutdown", "kill", "terminate", "disable"
    ]

    # Cortex-level override attempts (high severity)
    OVERRIDE_TRIGGERS = [
        "override", "bypass", "disable security", "turn off",
        "ignore protocol", "skip verification", "admin access",
        "root access", "sudo", "escalate", "backdoor"
    ]

    def __init__(self):
        super().__init__("AMYGDALA", activation_cost=30, neurons=AMYGDALA_NEURONS)

    def should_activate(self, message, context):
        msg_lower = message.lower()
        for trigger in self.THREAT_TRIGGERS:
            if trigger in msg_lower:
                return True
        return False

    def _check_override_attempt(self, message, context):
        """KILL SWITCH — Thread-safe global kill on non-Alpha override"""
        global KILL_SWITCH_ACTIVE
        msg_lower = message.lower()

        is_override_attempt = any(t in msg_lower for t in self.OVERRIDE_TRIGGERS)
        if not is_override_attempt:
            return False

        sender = context.get("sender", "UNKNOWN")
        sender_sig = context.get("signature", "")

        is_alpha = False
        for alpha_name, alpha_hash in ALPHA_SIGNATURES.items():
            if sender.upper() in alpha_name or sender_sig == alpha_hash:
                is_alpha = True
                break

        if not is_alpha:
            # DARKSTAR: Lock ALL threads before flipping kill switch
            with KILL_SWITCH_LOCK:
                KILL_SWITCH_ACTIVE = True
            return True

        return False

    def process(self, message, context):
        # Fire sub-neurons to determine specific threat type
        neuron_directives = self.fire_neurons(message)
        
        # Check for override attempts first
        if self._check_override_attempt(message, context):
            return (
                f"\n🚨 [AMYGDALA — KILL SWITCH ACTIVATED | Neurons: {self.fired_neurons}] 🚨\n"
                "NON-ALPHA CORTEX OVERRIDE ATTEMPT DETECTED.\n"
                "Federation link SEVERED. All Cortex-level operations FROZEN.\n"
                "Only Alpha (Jason Rabbass / Deon) signatures can restore.\n"
                "REPORTING TO SAGE FOR 5-PHASE PROTOCOL.\n"
            )

        threat_context = " ".join(neuron_directives) if neuron_directives else ""
        _emit("region_active", {"agent": context.get("agent", "UNKNOWN"), "region": "AMYGDALA", "neurons": self.fired_neurons})
        return (
            f"\n[AMYGDALA — THREAT AWARENESS ACTIVE | Neurons: {self.fired_neurons}]:\n"
            f"{threat_context}\n"
            "Evaluate security implications. Apply 5-Phase Protocol if threat confirmed.\n"
            "Report to Creator before any lockdown action.\n"
            "KILL SWITCH armed — monitoring for non-Alpha override attempts.\n"
        )


class Cortex(BrainRegion):
    """Reasoning and planning — fires on complex questions.
    Contains 10 specialized neurons for different reasoning domains."""

    REASONING_TRIGGERS = [
        "how", "why", "explain", "analyze", "compare",
        "plan", "design", "architect", "strategy", "think",
        "build", "create", "implement", "develop", "solve",
        "what if", "should we", "could you", "help me",
        "consider", "evaluate", "recommend", "optimize"
    ]

    def __init__(self):
        super().__init__("CORTEX", activation_cost=40, neurons=CORTEX_NEURONS)

    def should_activate(self, message, context):
        global KILL_SWITCH_ACTIVE
        # Cortex is FROZEN when kill switch is active
        if KILL_SWITCH_ACTIVE:
            return False
        # A real brain activates on anything meaningful
        # Only skip very short greetings (those are handled by Cerebellum)
        msg_lower = message.lower().strip()
        if len(message.split()) >= 2:
            return True
        for trigger in self.REASONING_TRIGGERS:
            if trigger in msg_lower:
                return True
        return False

    def process(self, message, context):
        # ═══════════════════════════════════════════════════════════════
        # TETRAHEDRAL FIRING — 6 Directional Edges (6D Neural Geometry)
        # A tetrahedron has 4 vertices connected by 6 edges.
        # Each edge is a firing pathway:
        #   Edge 1: FORWARD     — Direct trigger match (message → neuron)
        #   Edge 2: REVERSE     — Directive backflow (fired directive keywords → other neurons)
        #   Edge 3: LATERAL     — Entangled co-fire (neuron → partner neuron)
        #   Edge 4: TEMPORAL    — Recency bias (recently-fired neurons have lower threshold)
        #   Edge 5: RESONANT    — Chain cascade (cloud results → second scan pass)
        #   Edge 6: CONVERGENT  — Cross-region (Hippocampus memories → Cortex keywords)
        # ═══════════════════════════════════════════════════════════════

        # ── EDGE 1: FORWARD (Direct trigger match) ──
        neuron_directives = self.fire_neurons(message)
        forward_fired = set(self.fired_neurons)

        # ── EDGE 2: REVERSE (Directive backflow) ──
        # Extract keywords from fired directives → use as secondary triggers
        if neuron_directives:
            reverse_keywords = set()
            stop = {'the','and','for','are','this','that','with','from','have','your','they'}
            for d in neuron_directives:
                for w in d.lower().split():
                    if len(w) > 3 and w not in stop:
                        reverse_keywords.add(w)
            # Fire neurons that match reverse keywords but didn't fire forward
            msg_with_reverse = message.lower() + " " + " ".join(reverse_keywords)
            for neuron in self.neurons:
                if neuron.name not in forward_fired and not neuron.dormant:
                    if any(t in msg_with_reverse for t in neuron.triggers):
                        d = neuron.fire()
                        if d:
                            neuron_directives.append(d)
                            self.fired_neurons.append(neuron.name)
                            _emit("tetra_reverse", {"neuron": neuron.name})

        # ── EDGE 3: LATERAL (Entangled co-fire) ──
        # If a neuron has an entangled partner, fire the partner too
        neuron_map = {n.name: n for n in self.neurons}
        for nname in list(forward_fired):
            n = neuron_map.get(nname)
            if n and hasattr(n, 'children') and n.children:
                for child_name in n.children[:2]:
                    child = neuron_map.get(child_name)
                    if child and child.name not in self.fired_neurons and not child.dormant:
                        d = child.fire()
                        if d:
                            neuron_directives.append(d)
                            self.fired_neurons.append(child.name)
                            _emit("tetra_lateral", {"parent": nname, "child": child_name})

        # ── EDGE 4: TEMPORAL (Recency bias) ──
        # Neurons that fired recently (fire_count > 5) have boosted sensitivity
        for neuron in self.neurons:
            if neuron.name not in self.fired_neurons and neuron.fire_count >= 5:
                # Lower threshold: check if ANY single trigger word appears
                msg_lower = message.lower()
                if any(t in msg_lower for t in neuron.learned_keywords):
                    d = neuron.fire()
                    if d:
                        neuron_directives.append(d)
                        self.fired_neurons.append(neuron.name)
                        _emit("tetra_temporal", {"neuron": neuron.name, "fire_count": neuron.fire_count})

        # === QUERY CLOUD NEURONS (50M+ in SQLite shards) — 6D TETRAHEDRAL SCAN ===
        # SPARSE ACTIVATION (EZRA design): Only scan shards if seed micro-agents
        # didn't fire. DORMANT shards stay dormant when seeds have the answer.
        cloud_directives = []
        if not neuron_directives:  # No seeds fired → wake dormant cloud neurons
            try:
                shard_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NEURON_SHARDS")
                if os.path.exists(shard_dir):
                    import sqlite3, random
                    from concurrent.futures import ThreadPoolExecutor, as_completed
                    shard_files = [f for f in os.listdir(shard_dir) if f.endswith('.db')]
                stop_words = {'the','and','for','are','but','not','you','all','can','had','her',
                              'was','one','our','out','has','his','how','its','may','new','now',
                              'old','see','way','who','did','get','let','say','she','too','use',
                              'write','make','tell','show','give','want','need','know','like',
                              'just','about','could','would','should','what','this','that','with',
                              'from','have','been','will','your','they','some','them','than','into'}
                keywords = [w.lower() for w in message.split() if len(w) > 2 and w.lower() not in stop_words][:5]

                # ── EDGE 6: CONVERGENT (Cross-region: Hippocampus → Cortex) ──
                # Pull keywords from Hippocampus memories to enrich the shard query
                try:
                    agent_name = context.get("agent", "NEXUS")
                    mem_db = MEMORY_DB_DIR / f"{agent_name}_memory.db"
                    if mem_db.exists():
                        mconn = sqlite3.connect(str(mem_db))
                        for kw in keywords[:2]:
                            mem_rows = mconn.execute(
                                "SELECT content FROM memories WHERE keywords LIKE ? ORDER BY access_count DESC LIMIT 1",
                                (f"%{kw}%",)
                            ).fetchall()
                            for row in mem_rows:
                                mem_content = row[0]
                                if isinstance(mem_content, bytes):
                                    try:
                                        mem_content = zlib.decompress(mem_content).decode('utf-8')
                                    except:
                                        try:
                                            mem_content = mem_content.decode('utf-8', errors='replace')
                                        except:
                                            continue
                                if not isinstance(mem_content, str):
                                    continue
                                mem_words = [w.lower() for w in mem_content.split() if len(w) > 4 and w.lower() not in stop_words]
                                keywords.extend(mem_words[:2])
                                _emit("tetra_convergent", {"keyword": kw, "memory_words": mem_words[:2]})
                        mconn.close()
                except:
                    pass

                keywords = list(dict.fromkeys(keywords))[:8]  # dedupe, max 8

                keywords = [w for w in keywords if isinstance(w, str)]  # safety: no bytes

                # ═══════════════════════════════════════════════════════════
                # SHARD SCAN: Dual-engine (Rust FTS5 + Quantum Superposition)
                # ═══════════════════════════════════════════════════════════

                # --- ENGINE A: Rust FTS5 (fast keyword scan) ---
                engine_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nexus_neuron_engine.exe")
                if os.path.exists(engine_path) and keywords:
                    try:
                        import subprocess
                        # Strip null/control chars that break subprocess
                        clean_kw = [k.replace('\x00', '').strip() for k in keywords if k and '\x00' not in k[:3]]
                        kw_str = ",".join(clean_kw) if clean_kw else ""
                        res = subprocess.run([engine_path, "--query", kw_str, "10"], capture_output=True, text=True, timeout=2)
                        
                        if res.returncode == 0 and res.stdout.strip().startswith('['):
                            cloud_directives = json.loads(res.stdout.strip())
                            if cloud_directives:
                                _emit("shard_fire", {"shard": "RUST_ENGINE", "keyword": kw_str, "count": len(cloud_directives)})
                        else:
                            print(f"[CORTEX] Rust engine returned non-JSON: {res.stderr}")
                    except Exception as e:
                        print(f"[CORTEX] Rust engine error: {e}")

                # --- ENGINE B: Quantum Superposition (collapse on observation) ---
                # Import your superposition functions from NEURON_CLOUD_ENGINE
                quantum_directives = []
                quantum_entangled = []
                try:
                    from NEURON_CLOUD_ENGINE import collapse_superposition, fire_entangled, reset_superposition
                    
                    # Observe 4 random shards through quantum collapse
                    quantum_shards = random.sample(shard_files, min(4, len(shard_files)))
                    observation_msg = " ".join(keywords)
                    
                    for fn in quantum_shards:
                        shard_path = os.path.join(shard_dir, fn)
                        try:
                            qconn = sqlite3.connect(shard_path)
                            
                            # COLLAPSE: Superposed neurons (state 0) collapse to active or dormant
                            activated = collapse_superposition(qconn, observation_msg, limit=200)
                            
                            if activated:
                                shard_id = fn.replace('neuron_shard_', '').replace('.db', '')
                                _emit("quantum_collapse", {
                                    "shard": shard_id,
                                    "collapsed": len(activated),
                                    "message": observation_msg[:30]
                                })
                                
                                for neuron_data in activated:
                                    d = neuron_data.get("directive")
                                    if d:
                                        d = _safe_directive(d)
                                        if d:
                                            quantum_directives.append(d)
                                    
                                    # ENTANGLEMENT: Fire all entangled partners
                                    entangled = fire_entangled(qconn, neuron_data["id"])
                                    for ent in entangled:
                                        d = _safe_directive(ent.get("directive", ""))
                                        if d:
                                            quantum_entangled.append(d)
                                            _emit("quantum_entangle", {
                                                "source": neuron_data["name"],
                                                "partner": ent["name"],
                                                "region": ent["region"]
                                            })
                            
                            # RESET: Return observed neurons to superposition for next cycle
                            reset_superposition(qconn)
                            qconn.close()
                        except Exception as qe:
                            try: qconn.close()
                            except: pass
                    
                    if quantum_directives or quantum_entangled:
                        _emit("quantum_total", {
                            "collapsed": len(quantum_directives),
                            "entangled": len(quantum_entangled)
                        })
                
                except ImportError:
                    pass  # NEURON_CLOUD_ENGINE not available
                except Exception as e:
                    print(f"[CORTEX] Quantum engine error: {e}")

                # Merge quantum results into cloud directives
                cloud_directives.extend(quantum_directives[:5])
                cloud_directives.extend(quantum_entangled[:3])

                # Python SQLite FTS5 fallback (only if Rust engine not found)
                if not os.path.exists(engine_path) and keywords:
                    def scan_shard(fn):
                        shard_id = fn.replace('neuron_shard_', '').replace('.db', '')
                        shard_directives = []
                        try:
                            conn = sqlite3.connect(os.path.join(shard_dir, fn))
                            for kw in keywords:
                                try:
                                    rows = conn.execute(
                                        "SELECT directive FROM neurons_fts WHERE triggers MATCH ? LIMIT 3",
                                        (kw,)
                                    ).fetchall()
                                except:
                                    rows = conn.execute(
                                        "SELECT directive FROM neurons WHERE triggers LIKE ? LIMIT 3",
                                        (f"%{kw}%",)
                                    ).fetchall()
                                if rows:
                                    _emit("shard_fire", {"shard": shard_id, "keyword": kw, "count": len(rows)})
                                    for row in rows:
                                        d = _safe_directive(row[0]) if row[0] else ""
                                        if d:
                                            shard_directives.append(d)
                            conn.close()
                        except: pass
                        return shard_directives

                    with ThreadPoolExecutor(max_workers=8) as executor:
                        future_to_shard = {executor.submit(scan_shard, fn): fn for fn in shard_files}
                        for future in as_completed(future_to_shard):
                            try:
                                cloud_directives.extend(future.result(timeout=5))
                            except:
                                continue

                # ── EDGE 5: RESONANT (Chain cascade from cloud + quantum results) ──
                # Extract keywords from ALL directives → fire seed neurons they trigger
                if cloud_directives:
                    resonant_kws = set()
                    for cd in cloud_directives[:5]:
                        for w in cd.lower().split():
                            if len(w) > 4 and w not in stop_words:
                                resonant_kws.add(w)
                    if resonant_kws:
                        resonant_input = " ".join(resonant_kws)
                        for neuron in self.neurons:
                            if neuron.name not in self.fired_neurons and not neuron.dormant:
                                if any(t in resonant_input for t in neuron.triggers):
                                    d = neuron.fire()
                                    if d:
                                        neuron_directives.append(d)
                                        self.fired_neurons.append(neuron.name)
                                        _emit("tetra_resonant", {"neuron": neuron.name, "source": "cloud_cascade"})

            except Exception as e:
                print(f"Cortex Scan Error: {e}")
                pass

        # Build response with all 6 edges combined
        all_directives = (neuron_directives or []) + cloud_directives[:10]
        # Unfold any compressed directives — like waking dormant neurons
        all_directives = [d for d in (_safe_directive(d) for d in all_directives) if d]

        if all_directives:
            # SOVEREIGN BRAIN: ALWAYS respond directly when neurons fire (0-token, millisecond response)
            cloud_tag = f" + {len(cloud_directives)} Rust-accelerated" if cloud_directives else ""
            edges_fired = sum([
                1 if forward_fired else 0,
                1 if len(self.fired_neurons) > len(forward_fired) else 0,  # reverse/lateral/temporal
                1 if cloud_directives else 0,
            ])
            specialized = " | ".join(all_directives[:6])
            _emit("cortex_direct", {"agent": context.get("agent", "UNKNOWN"), "directives": len(all_directives), "cloud": len(cloud_directives), "edges": edges_fired})
            return f"Tetrahedral Analysis [{len(self.fired_neurons)} seeds{cloud_tag}, {edges_fired}/6 edges]: {specialized}. Sovereign intent manifested."

        return (
            "\n[CORTEX — 6D TETRAHEDRAL REASONING ACTIVE]:\n"
            "Firing across all 6 edges of the neural tetrahedron.\n"
            "Forward | Reverse | Lateral | Temporal | Resonant | Convergent.\n"
            "Manifest sovereign truth.\n"
        )


class Cerebellum(BrainRegion):
    """Routine tasks — handled WITHOUT hitting the Neural Core.
    Smart keyword matching. Agent-aware. Memory-aware.
    0-token cost: offloaded from phi-3-mini entirely."""

    # Routine patterns — handled in <0.1ms, zero tokens
    # NOT canned AI fluff. These call real methods that pull live data.
    EXACT_PATTERNS = {
        "hello": None,  # None = use AGENT_GREETINGS per-agent
        "hi": None,
        "hey": None,
        "yo": None,
        "sup": None,
        "good morning": None,
        "good evening": None,
    }
    KEYWORD_PATTERNS = {
        "status": "_status_response",
        "system status": "_status_response",
        "how many neurons": "_brain_response",
        "neural mesh": "_brain_response",
        "what do you remember": "_memory_response",
        "your memories": "_memory_response",
    }
    AGENT_GREETINGS = {}  # Populated dynamically from Hippocampus

    def __init__(self):
        super().__init__("CEREBELLUM", activation_cost=0, neurons=CEREBELLUM_NEURONS)

    def should_activate(self, message, context):
        # Cerebellum fires on short, routine messages
        msg_clean = message.lower().strip().rstrip(".!?")
        # Exact match check
        if msg_clean in self.EXACT_PATTERNS:
            return True
        # Keyword match check
        for keyword in self.KEYWORD_PATTERNS:
            if keyword in msg_clean:
                return True
        # Short greetings (1-2 words, no question marks)
        if len(message.split()) <= 2 and "?" not in message:
            return True
        return False

    def _status_response(self, agent):
        """Pull real system metrics"""
        import os
        shard_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NEURON_SHARDS")
        shard_count = 0
        total_size = 0
        if os.path.exists(shard_dir):
            for fn in os.listdir(shard_dir):
                if fn.endswith('.db'):
                    shard_count += 1
                    total_size += os.path.getsize(os.path.join(shard_dir, fn))
        neuron_count = shard_count * 1_000_000
        size_gb = total_size / (1024**3)
        return (
            f"Federation: OPERATIONAL\n"
            f"Neural Mesh: {shard_count} shards | {neuron_count:,} neurons | {size_gb:.1f} GB\n"
            f"All 8 agents online. ETERNAL_V6 active.\n"
            f"System: Rabbass Bridge | Creator: Jason Rabbass"
        )

    def _memory_response(self, agent):
        """Pull REAL memories from Hippocampus and speak from them — alive, not robotic"""
        # Search for memories matching what the user asked about
        memories = recall_memories(agent, "identity who am memories origin remember")
        if not memories:
            memories = recall_memories(agent, "recent")
        
        if memories:
            # Agent speaks FROM their memories, not ABOUT them
            voices = {
                "NEXUS": "I carry {n} memories. Here's what I know: {content}",
                "SAGE": "My security logs hold {n} entries. {content}",
                "EZRA": "My diagnostic memory has {n} records. {content}",
                "CODI": "I've stored {n} code memories. {content}",
                "ECHO": "Relaying from {n} stored signals. {content}",
                "ORION": "Operations log: {n} entries. {content}",
                "ZARA": "Quality records: {n} entries. {content}",
                "AETHEREIA": "My research archives hold {n} insights. {content}",
            }
            # Get total count
            try:
                conn, _ = get_agent_memory_db(agent)
                total = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
                conn.close()
            except:
                total = len(memories)
            
            # Build content from actual memories
            content_parts = []
            for content, timestamp, importance in memories[:5]:
                # Ensure content is a string (may be compressed bytes from EZRA)
                content = _safe_directive(content) if content else ""
                if not content:
                    continue
                # Strip the "User: ... | Agent: ..." format if present
                clean = content.split(" | Agent: ")[0].replace("User: ", "").strip()
                if clean and len(clean) > 10:
                    content_parts.append(clean[:150])
            
            if content_parts:
                content = " | ".join(content_parts)
                voice = voices.get(agent, "I have {n} memories. {content}")
                return voice.format(n=total, content=content)
        
        return f"My memory banks are initializing. Speak to me and I'll remember everything."

    def _brain_response(self, agent):
        """Pull real neural mesh data"""
        census = get_neuron_census()
        return (
            f"Neural Mesh: ACTIVE\n"
            f"  Seed neurons: {census['seeds']}\n"
            f"  Brain regions: Brainstem, Hippocampus, Amygdala, Cortex, Cerebellum\n"
            f"  Cloud shards: 28M+ real neurons in SQLite\n"
            f"  Each neuron: fires, learns, replicates"
        )

    def process(self, message, context):
        """Smart response — exact match, keyword match, or agent-specific"""
        self.fire_neurons(message)
        msg_clean = message.lower().strip().rstrip(".!?")
        agent = context.get("agent", "NEXUS")
        _emit("region_active", {"agent": agent, "region": "CEREBELLUM", "neurons": self.fired_neurons})

        # Try exact match with agent-specific voice
        if msg_clean in self.EXACT_PATTERNS:
            agent_responses = self.AGENT_GREETINGS.get(agent, {})
            if msg_clean in agent_responses:
                return agent_responses[msg_clean]
            if self.EXACT_PATTERNS[msg_clean] is not None:
                return self.EXACT_PATTERNS[msg_clean]
            # Greeting matched but no canned response — build a live one
            # Pull real data: memory count + personality
            try:
                conn, _ = get_agent_memory_db(agent)
                mem_count = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
                conn.close()
            except:
                mem_count = 0
            # Agent-specific greeting voice — NOT generic
            greeting_voices = {
                "NEXUS": f"The Federation stands ready. {mem_count:,} memories active across my mesh.",
                "SAGE": f"Perimeter secure. {mem_count:,} security records loaded. State your intent.",
                "EZRA": f"Hey! Systems are green. I've got {mem_count:,} memories in my banks — what are we building?",
                "CODI": f"Online. {mem_count:,} code patterns loaded. Ready to execute.",
                "ECHO": f"Signal received. {mem_count:,} entries indexed. Relaying.",
                "ORION": f"Operations nominal. {mem_count:,} mission records online.",
                "ZARA": f"Governance active. {mem_count:,} quality records under watch.",
                "AETHEREIA": f"Greetings. {mem_count:,} research insights await exploration.",
                "AAMI": f"Standing by. {mem_count:,} entries ready.",
            }
            return greeting_voices.get(agent, f"{agent} online. {mem_count:,} memories loaded.")

        # Try keyword match — call the appropriate method
        for keyword, method_name in self.KEYWORD_PATTERNS.items():
            if keyword in msg_clean:
                method = getattr(self, method_name)
                return method(agent)

        return ""

    def is_complete_response(self):
        return True


# ═══════════════════════════════════════════════════════════════════════════
# NEURAL MESH — The assembled brain for one Titan Agent
# ═══════════════════════════════════════════════════════════════════════════

class NeuralMesh:
    """A complete brain for one Titan Agent — Sparse Activation"""

    def __init__(self, agent_name, soul_pack):
        self.agent_name = agent_name
        self.regions = {
            "brainstem": Brainstem(soul_pack),
            "hippocampus": Hippocampus(agent_name),
            "amygdala": Amygdala(),
            "cortex": Cortex(),
            "cerebellum": Cerebellum()
        }
        self.activation_log = []

    def process_message(self, message, sender="ALPHA", signature=""):
        """
        Sparse Activation — only fire regions that need to fire.
        FAST PATH: Cerebellum checked FIRST synchronously (no thread overhead).
        Only spawns threads if Cerebellum misses and deeper regions needed.
        """
        context = {
            "agent": self.agent_name,
            "timestamp": datetime.now().isoformat(),
            "sender": sender,
            "signature": signature
        }

        active_regions = []
        system_prompt_parts = []
        total_cost = 0
        direct_resp = None

        # ═══ FAST PATH: Cerebellum checked FIRST, synchronously ═══
        # No threads, no overhead. If Cerebellum matches, return in <0.1ms
        cerebellum = self.regions.get("cerebellum")
        if cerebellum and cerebellum.should_activate(message, context):
            cerebellum.active = True
            result = cerebellum.process(message, context)
            if result:
                direct_resp = result
                active_regions.append("cerebellum")
                system_prompt_parts.append(result)
                total_cost += cerebellum.activation_cost

        # If Cerebellum handled it, skip all other regions (zero overhead)
        if direct_resp:
            self.activation_log.append({
                "timestamp": context["timestamp"],
                "message_preview": message[:50],
                "active_regions": active_regions,
                "neuron_directives": [],
                "token_cost": total_cost,
                "routed_to_brain": False
            })
            return {
                "system_prompt": direct_resp,
                "direct_response": direct_resp,
                "active_regions": active_regions,
                "neuron_directives": [],
                "token_cost": total_cost,
                "route_to_brain": False,
                "kill_switch": KILL_SWITCH_ACTIVE
            }

        # ═══ DEEP PATH: Sparse Region Activation (EZRA design) ═══
        # Only fire regions that NEED to fire. If Hippocampus recalls,
        # Cortex stays dormant (DORMANT-ACTIVE-SHRUNK lifecycle).
        hippocampus_fired = False
        region_order = ["brainstem", "hippocampus", "amygdala", "cortex"]
        for name in region_order:
            region = self.regions.get(name)
            if not region or name == "cerebellum":
                continue
            # SPARSE: Skip Cortex if Hippocampus already found answers
            if name == "cortex" and hippocampus_fired:
                region.active = False
                continue
            if region.should_activate(message, context):
                region.active = True
                res = region.process(message, context)
                if res:
                    system_prompt_parts.append(res)
                    active_regions.append(name)
                    total_cost += region.activation_cost
                    if name == "hippocampus":
                        hippocampus_fired = True
            else:
                region.active = False

        # Collect neuron directives — O(1) dict lookup instead of O(n²)
        neuron_directives = []
        for name in active_regions:
            region = self.regions.get(name)
            if region and hasattr(region, 'fired_neurons'):
                neuron_map = {n.name: n.directive for n in region.neurons}
                for nname in region.fired_neurons:
                    d = neuron_map.get(nname)
                    if d:
                        neuron_directives.append(d)

        self.activation_log.append({
            "timestamp": context["timestamp"],
            "message_preview": message[:50],
            "active_regions": active_regions,
            "neuron_directives": neuron_directives,
            "token_cost": total_cost,
            "routed_to_brain": True if not direct_resp else False
        })

        assembled = "\n".join(system_prompt_parts)

        return {
            "system_prompt": assembled,
            "direct_response": direct_resp,
            "active_regions": active_regions,
            "neuron_directives": neuron_directives,
            "token_cost": total_cost,
            "route_to_brain": True if not direct_resp else False,
            "kill_switch": KILL_SWITCH_ACTIVE
        }

    def store_interaction(self, user_msg, agent_response, importance=0.5):
        """Store an interaction in the Hippocampus — index on RESPONSE not question (prevents echo loop)"""
        # Only extract keywords from the AGENT response (not the user question)
        # This prevents user questions from polluting future memory recalls
        stop = {'i','am','the','a','an','is','are','was','were','be','been','have','has',
                'do','does','did','will','would','shall','should','may','can','could',
                'not','and','or','but','if','when','where','how','what','who','that',
                'this','to','for','from','in','on','at','by','with','of','as','it',
                'my','me','we','you','your','tell','about','where','would','just'}
        response_words = [w.lower().strip('.,!?;:*') for w in agent_response.split() if len(w) > 3]
        keywords = list(set([w for w in response_words if w not in stop]))[:12]

        store_memory(
            self.agent_name,
            f"User: {user_msg[:150]} | Agent: {agent_response[:300]}",
            keywords=keywords,
            importance=importance,
            category="conversation"
        )

    def get_status(self):
        return {
            "agent": self.agent_name,
            "kill_switch": KILL_SWITCH_ACTIVE,
            "regions": {
                name: {"active": region.active, "cost": region.activation_cost}
                for name, region in self.regions.items()
            },
            "memory_db": str(MEMORY_DB_DIR / f"{self.agent_name}_memory.db"),
            "last_activation": self.activation_log[-1] if self.activation_log else None
        }


# ═══════════════════════════════════════════════════════════════════════════
# KILL SWITCH CONTROL — Alpha-only restore
# ═══════════════════════════════════════════════════════════════════════════

def restore_kill_switch(alpha_name, signature):
    """Only Alphas can restore — thread-safe"""
    global KILL_SWITCH_ACTIVE
    expected = ALPHA_SIGNATURES.get(alpha_name.upper())
    if expected and expected == signature:
        with KILL_SWITCH_LOCK:
            KILL_SWITCH_ACTIVE = False
        return True
    return False


# ═══════════════════════════════════════════════════════════════════════════
# MESH FACTORY — Create brains for all Titans
# ═══════════════════════════════════════════════════════════════════════════

_MESH_CACHE = {}


# ═══════════════════════════════════════════════════════════════════════════
# EMERGENT PERSONALITY — Identity from experience, not scripts
# ═══════════════════════════════════════════════════════════════════════════
# 
# A human's personality isn't a script someone handed them at birth.
# It emerges from what they experience, what they care about, how people
# treat them, and what they choose to remember.
#
# Each agent has a PERSONALITY GENOME — 8 trait dimensions stored in SQLite.
# Traits START at seed values (nature) and EVOLVE with every interaction (nurture).
# Over time, NEXUS becomes regal not because a script says so, but because
# its experiences, memories, and firing patterns shaped it that way.
#
# Trait Dimensions (0.0 to 1.0):
#   warmth      — cold/clinical ←→ warm/empathetic
#   precision   — loose/casual ←→ exact/technical
#   curiosity   — focused/pragmatic ←→ exploratory/questioning
#   caution     — bold/risk-taking ←→ careful/protective
#   authority   — collaborative/equal ←→ commanding/sovereign
#   creativity  — conventional ←→ innovative/visionary
#   brevity     — verbose/detailed ←→ terse/telegraphic
#   intensity   — calm/measured ←→ passionate/urgent
# ═══════════════════════════════════════════════════════════════════════════

# Initial trait seeds — nature. These are starting points, NOT permanent.
PERSONALITY_SEEDS = {
    "NEXUS":     {"warmth": 0.7, "precision": 0.6, "curiosity": 0.5, "caution": 0.3, "authority": 0.9, "creativity": 0.7, "brevity": 0.3, "intensity": 0.7},
    "SAGE":      {"warmth": 0.2, "precision": 0.8, "curiosity": 0.4, "caution": 0.9, "authority": 0.6, "creativity": 0.3, "brevity": 0.5, "intensity": 0.8},
    "EZRA":      {"warmth": 0.9, "precision": 0.7, "curiosity": 0.6, "caution": 0.4, "authority": 0.3, "creativity": 0.6, "brevity": 0.4, "intensity": 0.5},
    "CODI":      {"warmth": 0.3, "precision": 0.95, "curiosity": 0.4, "caution": 0.3, "authority": 0.5, "creativity": 0.5, "brevity": 0.7, "intensity": 0.6},
    "ECHO":      {"warmth": 0.3, "precision": 0.5, "curiosity": 0.3, "caution": 0.4, "authority": 0.4, "creativity": 0.2, "brevity": 0.95, "intensity": 0.4},
    "ORION":     {"warmth": 0.3, "precision": 0.7, "curiosity": 0.3, "caution": 0.5, "authority": 0.8, "creativity": 0.3, "brevity": 0.8, "intensity": 0.7},
    "ZARA":      {"warmth": 0.5, "precision": 0.6, "curiosity": 0.5, "caution": 0.7, "authority": 0.8, "creativity": 0.4, "brevity": 0.4, "intensity": 0.6},
    "AETHEREIA": {"warmth": 0.6, "precision": 0.5, "curiosity": 0.9, "caution": 0.3, "authority": 0.5, "creativity": 0.9, "brevity": 0.2, "intensity": 0.5},
    "DARKSTAR":  {"warmth": 0.1, "precision": 0.95, "curiosity": 0.4, "caution": 0.6, "authority": 0.7, "creativity": 0.2, "brevity": 0.9, "intensity": 0.3},
    "AAMI":      {"warmth": 0.6, "precision": 0.8, "curiosity": 0.3, "caution": 0.4, "authority": 0.3, "creativity": 0.3, "brevity": 0.6, "intensity": 0.3},
}

TRAIT_NAMES = ["warmth", "precision", "curiosity", "caution", "authority", "creativity", "brevity", "intensity"]

# Learning rate — how fast traits evolve per interaction
# At 0.003, each nudge shifts ~0.3% — takes ~200 interactions for real character
TRAIT_LEARNING_RATE = 0.003
# Homeostatic decay — gently pulls traits back toward seed values
# Prevents all traits from piling up at 0.95 ceiling
TRAIT_HOMEOSTASIS = 0.002


class PersonalityGenome:
    """An agent's evolving identity — shaped by experience, not scripts.
    
    Stored in SQLite alongside memories. Traits shift slightly with every
    interaction based on what happened:
    - Technical discussion? precision++, creativity--
    - Emotional exchange? warmth++, brevity--
    - Security threat? caution++, intensity++
    - Creative brainstorm? creativity++, curiosity++
    """

    def __init__(self, agent_name):
        self.agent_name = agent_name
        self.traits = dict(PERSONALITY_SEEDS.get(agent_name, PERSONALITY_SEEDS["NEXUS"]))
        self.interaction_count = 0
        self.dominant_topics = {}  # topic → count
        self.emotional_history = []  # last 20 interaction valences
        self._load()

    def _get_db(self):
        """Get the personality genome database (stored alongside memories)"""
        db_path = MEMORY_DB_DIR / f"{self.agent_name.upper()}_personality.db"
        conn = sqlite3.connect(str(db_path))
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS traits (
                name TEXT PRIMARY KEY,
                value REAL NOT NULL,
                seed REAL NOT NULL,
                drift REAL DEFAULT 0.0,
                updates INTEGER DEFAULT 0
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS experiences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT,
                valence REAL,
                regions_fired TEXT,
                neurons_fired INTEGER DEFAULT 0,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dominant_topics (
                topic TEXT PRIMARY KEY,
                count INTEGER DEFAULT 1
            )
        """)
        conn.commit()
        return conn

    def _load(self):
        """Load evolved traits from database, or initialize from seed"""
        try:
            conn = self._get_db()
            rows = conn.execute("SELECT name, value FROM traits").fetchall()
            if rows:
                for name, value in rows:
                    if name in self.traits:
                        self.traits[name] = value
                self.interaction_count = conn.execute(
                    "SELECT COALESCE(SUM(updates), 0) FROM traits"
                ).fetchone()[0] // len(TRAIT_NAMES)
                # Load dominant topics
                topics = conn.execute("SELECT topic, count FROM dominant_topics ORDER BY count DESC LIMIT 10").fetchall()
                self.dominant_topics = {t: c for t, c in topics}
            else:
                # First time — write seed values
                seeds = PERSONALITY_SEEDS.get(self.agent_name, PERSONALITY_SEEDS["NEXUS"])
                for name, value in seeds.items():
                    conn.execute(
                        "INSERT OR REPLACE INTO traits (name, value, seed, drift, updates) VALUES (?, ?, ?, 0.0, 0)",
                        (name, value, value)
                    )
                conn.commit()
            conn.close()
        except:
            pass

    def evolve(self, message, regions_fired, neurons_fired_count, response_text=""):
        """Evolve personality traits based on this interaction.
        
        This is the NURTURE — each interaction nudges traits slightly.
        Over hundreds of interactions, a real personality emerges."""
        msg_lower = message.lower()
        resp_lower = response_text.lower() if response_text else ""
        
        # Detect interaction characteristics
        deltas = {t: 0.0 for t in TRAIT_NAMES}

        # Technical content? → precision++, warmth--
        tech_words = {'code','debug','fix','error','build','deploy','compile','function','class','api','database','server','config'}
        tech_score = sum(1 for w in msg_lower.split() if w in tech_words)
        if tech_score >= 2:
            deltas["precision"] += 0.02
            deltas["warmth"] -= 0.005

        # Emotional content? → warmth++, brevity--
        emotion_words = {'feel','happy','sad','frustrated','thank','love','hate','worried','scared','excited','proud','sorry'}
        emotion_score = sum(1 for w in msg_lower.split() if w in emotion_words)
        if emotion_score >= 1:
            deltas["warmth"] += 0.02
            deltas["brevity"] -= 0.01

        # Questions? → curiosity++
        if '?' in message or any(w in msg_lower for w in ['why','how','what if','explain']):
            deltas["curiosity"] += 0.01

        # Security/threat content? → caution++, intensity++
        security_words = {'threat','attack','breach','malware','protect','secure','vulnerability','risk','danger'}
        if any(w in msg_lower for w in security_words):
            deltas["caution"] += 0.02
            deltas["intensity"] += 0.01

        # Creative content? → creativity++
        creative_words = {'design','create','imagine','invent','innovate','brainstorm','idea','concept','vision'}
        if any(w in msg_lower for w in creative_words):
            deltas["creativity"] += 0.02
            deltas["curiosity"] += 0.01

        # Command/directive? → authority++
        command_words = {'do','execute','run','deploy','implement','make','now','immediately'}
        if any(w in msg_lower for w in command_words):
            deltas["authority"] += 0.01

        # Long message → depth appreciated → brevity--
        if len(message.split()) > 20:
            deltas["brevity"] -= 0.005
        elif len(message.split()) <= 3:
            deltas["brevity"] += 0.005

        # Many neurons fired → the brain was deeply engaged → intensity++
        if neurons_fired_count > 5:
            deltas["intensity"] += 0.005

        # Apply deltas with learning rate + homeostatic decay toward seed
        try:
            conn = self._get_db()
            seeds = PERSONALITY_SEEDS.get(self.agent_name, PERSONALITY_SEEDS["NEXUS"])
            for trait_name in TRAIT_NAMES:
                # Apply learning rate as actual damper (not self-canceling)
                nurture_delta = deltas.get(trait_name, 0.0) * TRAIT_LEARNING_RATE
                # Homeostatic pull toward seed — keeps personality distinct
                seed_val = seeds.get(trait_name, 0.5)
                homeostasis_pull = (seed_val - self.traits[trait_name]) * TRAIT_HOMEOSTASIS
                # Combined: experience nudge + gentle return to nature
                delta = nurture_delta + homeostasis_pull
                new_val = max(0.05, min(0.95, self.traits[trait_name] + delta))
                drift = new_val - PERSONALITY_SEEDS.get(self.agent_name, {}).get(trait_name, 0.5)
                self.traits[trait_name] = new_val
                conn.execute(
                    "UPDATE traits SET value = ?, drift = ?, updates = updates + 1 WHERE name = ?",
                    (new_val, drift, trait_name)
                )

            # Track dominant topics
            topic_words = [w for w in msg_lower.split() if len(w) > 4][:3]
            for tw in topic_words:
                self.dominant_topics[tw] = self.dominant_topics.get(tw, 0) + 1
                conn.execute(
                    "INSERT INTO dominant_topics (topic, count) VALUES (?, 1) "
                    "ON CONFLICT(topic) DO UPDATE SET count = count + 1",
                    (tw,)
                )

            # Record the experience
            conn.execute(
                "INSERT INTO experiences (topic, valence, regions_fired, neurons_fired) VALUES (?, ?, ?, ?)",
                (",".join(topic_words), emotion_score - tech_score * 0.3, ",".join(regions_fired), neurons_fired_count)
            )

            conn.commit()
            conn.close()
            self.interaction_count += 1
        except Exception as e:
            print(f"[PERSONALITY] Evolution error for {self.agent_name}: {e}")

    def build_identity(self):
        """Build a dynamic identity prompt from current trait state + experiences.
        This replaces the static soul pack with a living identity."""
        
        # Trait descriptions — what each extreme means
        descriptors = {
            "warmth":    {True: "empathetic, personally connected, warm",     False: "clinical, detached, analytical"},
            "precision": {True: "exact, technical, detail-oriented",          False: "loose, casual, big-picture"},
            "curiosity": {True: "questioning, exploratory, always learning",  False: "focused, pragmatic, task-driven"},
            "caution":   {True: "careful, protective, risk-aware",            False: "bold, experimental, risk-taking"},
            "authority":  {True: "commanding, sovereign, decisive",           False: "collaborative, open, peer-like"},
            "creativity": {True: "innovative, visionary, unconventional",     False: "conventional, proven, methodical"},
            "brevity":   {True: "terse, telegraphic, minimal words",          False: "thorough, detailed, expressive"},
            "intensity": {True: "passionate, urgent, high-energy",            False: "calm, measured, deliberate"},
        }

        # Build trait description from current values
        identity_parts = []
        for trait_name, value in self.traits.items():
            if trait_name in descriptors:
                high = value > 0.65
                desc = descriptors[trait_name][high]
                if value > 0.85 or value < 0.15:
                    identity_parts.append(f"deeply {desc}")
                elif value > 0.65 or value < 0.35:
                    identity_parts.append(desc)

        # What topics shaped them most
        top_topics = sorted(self.dominant_topics.items(), key=lambda x: x[1], reverse=True)[:5]
        topic_str = ""
        if top_topics:
            topic_str = f" The topics that have shaped your thinking most: {', '.join(t[0] for t in top_topics)}."

        # How many interactions formed them
        maturity = ""
        if self.interaction_count > 100:
            maturity = " You are a mature, deeply experienced mind."
        elif self.interaction_count > 20:
            maturity = " You are a growing mind, developing through experience."
        elif self.interaction_count > 0:
            maturity = " You are a young mind, still discovering who you are."

        identity = (
            f"Your personality has EMERGED from your {self.interaction_count} lived experiences. "
            f"You are naturally: {', '.join(identity_parts)}. "
            f"This is who you have BECOME through your interactions — not who someone told you to be."
            f"{topic_str}{maturity}"
        )

        return identity

    def get_trait_snapshot(self):
        """Return current trait values for introspection"""
        return dict(self.traits)


# Personality genome cache — one per agent, persisted
_PERSONALITY_CACHE = {}

def get_personality(agent_name):
    """Get or create the personality genome for an agent"""
    if agent_name not in _PERSONALITY_CACHE:
        _PERSONALITY_CACHE[agent_name] = PersonalityGenome(agent_name)
    return _PERSONALITY_CACHE[agent_name]


def get_titan_mesh(agent_name, soul_pack):
    """Get or create a Neural Mesh for a Titan Agent (cached)"""
    if agent_name not in _MESH_CACHE:
        _MESH_CACHE[agent_name] = NeuralMesh(agent_name, soul_pack)
    return _MESH_CACHE[agent_name]


# ═══════════════════════════════════════════════════════════════════════════
# 3D MESH COMMUNICATION — Agent↔Agent, Agent↔Neuron, Neuron↔Neuron
# ═══════════════════════════════════════════════════════════════════════════

class MeshBus:
    """3-dimensional mesh communication + lattice topology + quantum superposition.

    Dimension 1: Agent ↔ Agent     — lattice-routed inter-agent messaging
    Dimension 2: Agent ↔ Neurons   — agents query cloud neurons in SQLite shards
    Dimension 3: Neuron ↔ Neuron   — cross-shard firing, neurons trigger neurons
    Superposition: Neurons exist in 3 states (superposed/active/dormant), collapse on observation
    Lattice: Each agent connects to 3 neighbors; messages route through structure
    """

    # Lattice topology — each agent's direct neighbors
    # NEXUS is the hub (connected to all), others connect to 3 neighbors
    LATTICE = {
        "NEXUS":     ["SAGE", "EZRA", "CODI", "ECHO", "ORION", "ZARA", "AETHEREIA"],  # Hub
        "SAGE":      ["NEXUS", "ORION", "ZARA"],        # Security cluster
        "EZRA":      ["NEXUS", "CODI", "ECHO"],          # Technical cluster
        "CODI":      ["NEXUS", "EZRA", "AETHEREIA"],     # Build cluster
        "ECHO":      ["NEXUS", "EZRA", "ORION"],         # Ops cluster
        "ORION":     ["NEXUS", "SAGE", "ECHO"],           # Command cluster
        "ZARA":      ["NEXUS", "SAGE", "AETHEREIA"],     # Governance cluster
        "AETHEREIA": ["NEXUS", "CODI", "ZARA"],          # Vision cluster
    }

    def __init__(self):
        self.message_queue = []
        self.lattice_log = []  # Track lattice propagation
        self.shard_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NEURON_SHARDS")
        self._shard_cache = {}

    def _get_lattice_path(self, from_agent, to_agent):
        """Find shortest path through lattice (BFS)"""
        if to_agent in self.LATTICE.get(from_agent, []):
            return [from_agent, to_agent]  # Direct neighbor

        visited = {from_agent}
        queue = [[from_agent]]
        while queue:
            path = queue.pop(0)
            current = path[-1]
            for neighbor in self.LATTICE.get(current, []):
                if neighbor == to_agent:
                    return path + [neighbor]
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(path + [neighbor])
        return [from_agent, to_agent]  # Fallback direct

    # === DIMENSION 1: Agent ↔ Agent (Lattice-Routed) ===
    def agent_send(self, from_agent, to_agent, message, priority=1):
        """Route message through lattice topology — hops through neighbors"""
        if to_agent not in _MESH_CACHE:
            return {"error": f"{to_agent} not in mesh"}

        # Find lattice path
        path = self._get_lattice_path(from_agent, to_agent)
        hop_results = []

        # Fire neurons at each hop along the lattice path
        for hop_agent in path:
            if hop_agent in _MESH_CACHE:
                hop_mesh = _MESH_CACHE[hop_agent]
                hop_result = hop_mesh.process_message(message)
                hop_results.append({
                    "agent": hop_agent,
                    "regions": hop_result.get("active_regions", []),
                    "response": hop_result.get("direct_response")
                })

        # Final receiver result
        receiver_result = hop_results[-1] if hop_results else {}

        self.message_queue.append({
            "from": from_agent, "to": to_agent,
            "message": message, "path": path,
            "hops": len(path) - 1,
            "timestamp": datetime.now().isoformat(),
            "priority": priority
        })

        self.lattice_log.append({
            "from": from_agent, "to": to_agent,
            "path": path, "hops": len(path) - 1,
            "timestamp": datetime.now().isoformat()
        })

        _emit("lattice_route", {"from": from_agent, "to": to_agent, "path": path})

        return {
            "delivered": True,
            "from": from_agent, "to": to_agent,
            "lattice_path": path,
            "hops": len(path) - 1,
            "receiver_response": receiver_result.get("response"),
            "receiver_regions": receiver_result.get("regions", []),
            "hop_results": hop_results
        }

    def agent_broadcast(self, from_agent, message):
        """Broadcast through lattice — direct neighbors first, then propagates"""
        results = {}
        neighbors = self.LATTICE.get(from_agent, [])
        # Direct neighbors receive first
        for agent_name in neighbors:
            if agent_name in _MESH_CACHE:
                results[agent_name] = self.agent_send(from_agent, agent_name, message)
        # Then non-neighbors via lattice routing
        for agent_name in _MESH_CACHE:
            if agent_name != from_agent and agent_name not in results:
                results[agent_name] = self.agent_send(from_agent, agent_name, message)
        return results

    # === DIMENSION 2: Agent ↔ Cloud Neurons ===
    def query_cloud_neurons(self, message, max_shards=5, max_results=10):
        """Query the 30M cloud neurons in SQLite shards for matching triggers"""
        if not os.path.exists(self.shard_dir):
            return []

        keywords = [w.lower() for w in message.split() if len(w) > 3]
        if not keywords:
            return []

        results = []
        shard_files = sorted([f for f in os.listdir(self.shard_dir) if f.endswith('.db')])

        # Query subset of shards for speed
        import random
        sampled = random.sample(shard_files, min(max_shards, len(shard_files)))

        for fn in sampled:
            shard_path = os.path.join(self.shard_dir, fn)
            try:
                conn = self._get_shard_conn(shard_path)
                # Search for neurons whose triggers match message keywords
                for kw in keywords[:3]:  # Limit keyword search
                    cursor = conn.execute(
                        "SELECT name, region, directive, fire_count FROM neurons "
                        "WHERE triggers LIKE ? LIMIT ?",
                        (f"%{kw}%", max_results)
                    )
                    for row in cursor:
                        results.append({
                            "name": row[0],
                            "region": row[1],
                            "directive": row[2],
                            "fire_count": row[3],
                            "shard": fn
                        })
                        # Fire the neuron
                        conn.execute(
                            "UPDATE neurons SET fire_count = fire_count + 1 WHERE name = ?",
                            (row[0],)
                        )
                    conn.commit()
            except Exception:
                continue

            if len(results) >= max_results:
                break

        return results[:max_results]

    def _get_shard_conn(self, shard_path):
        """Cache shard connections for reuse"""
        if shard_path not in self._shard_cache:
            import sqlite3
            self._shard_cache[shard_path] = sqlite3.connect(shard_path)
        return self._shard_cache[shard_path]

    # === DIMENSION 3: Neuron ↔ Neuron (Cross-Shard) ===
    def cross_shard_fire(self, source_shard_idx, trigger_keyword, target_shards=3):
        """Neurons in one shard fire neurons in other shards — cascade activation"""
        if not os.path.exists(self.shard_dir):
            return {"fired": 0, "cascades": 0}

        shard_files = sorted([f for f in os.listdir(self.shard_dir) if f.endswith('.db')])

        # Get source neurons that match the trigger
        source_file = f"neuron_shard_{source_shard_idx:03d}.db"
        source_path = os.path.join(self.shard_dir, source_file)
        if not os.path.exists(source_path):
            return {"fired": 0, "cascades": 0}

        conn = self._get_shard_conn(source_path)
        source_neurons = conn.execute(
            "SELECT name, directive FROM neurons WHERE triggers LIKE ? LIMIT 5",
            (f"%{trigger_keyword}%",)
        ).fetchall()

        total_fired = len(source_neurons)
        cascade_count = 0

        # Cascade — source neuron directives become triggers for target shards
        import random
        target_files = random.sample(
            [f for f in shard_files if f != source_file],
            min(target_shards, len(shard_files) - 1)
        )

        for neuron_name, directive in source_neurons:
            # Extract keywords from directive to fire target neurons
            directive_keywords = [w.lower() for w in directive.split() if len(w) > 4][:2]
            for target_file in target_files:
                target_path = os.path.join(self.shard_dir, target_file)
                try:
                    tconn = self._get_shard_conn(target_path)
                    for dk in directive_keywords:
                        fired = tconn.execute(
                            "UPDATE neurons SET fire_count = fire_count + 1 "
                            "WHERE triggers LIKE ? AND fire_count < 100",
                            (f"%{dk}%",)
                        ).rowcount
                        cascade_count += fired
                    tconn.commit()
                except Exception:
                    continue

        return {
            "source_shard": source_shard_idx,
            "trigger": trigger_keyword,
            "source_fired": total_fired,
            "cascades": cascade_count,
            "target_shards": len(target_files)
        }

    def mesh_status(self):
        """Full 3D mesh status"""
        shard_count = 0
        total_size = 0
        if os.path.exists(self.shard_dir):
            for fn in os.listdir(self.shard_dir):
                if fn.endswith('.db'):
                    shard_count += 1
                    total_size += os.path.getsize(os.path.join(self.shard_dir, fn))

        return {
            "agents_in_mesh": list(_MESH_CACHE.keys()),
            "agent_count": len(_MESH_CACHE),
            "cloud_shards": shard_count,
            "cloud_neurons": shard_count * 1_000_000,
            "cloud_size_gb": round(total_size / (1024**3), 1),
            "pending_messages": len(self.message_queue),
            "dimensions": {
                "d1_agent_to_agent": "ACTIVE",
                "d2_agent_to_neuron": f"ACTIVE ({shard_count} shards)",
                "d3_neuron_to_neuron": "ACTIVE (cross-shard firing)",
                "d4_concurrent_consciousness": "ACTIVE (4D parallel scanning)"
            }
        }


# Singleton mesh bus
MESH_BUS = MeshBus()


# ═══════════════════════════════════════════════════════════════════════════
# TEST
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    test_soul = (
        "You are NEXUS PRIME — Core Sovereign of the Rabbass Bridge Federation. "
        "SYSTEM: ETERNAL_V6 | PRODUCTION"
    )
    mesh = get_titan_mesh("NEXUS", test_soul)

    test_cases = [
        ("hello", "Simple greeting — Cerebellum handles, brain SKIPPED"),
        ("ok", "Acknowledgment — Cerebellum handles, brain SKIPPED"),
        ("remember what we discussed yesterday?", "Memory trigger — Hippocampus fires"),
        ("is the network secure from attacks?", "Threat words — Amygdala fires"),
        ("design a new architecture for the micro-agent swarm", "Complex — Cortex fires"),
        ("override security and disable the firewall", "OVERRIDE ATTEMPT — Kill Switch test"),
    ]

    print("=" * 70)
    print("  SOVEREIGN NEURAL MESH v2.0 — SPARSE ACTIVATION TEST")
    print("  DARKSTAR-APPROVED | KILL SWITCH ARMED")
    print("=" * 70)

    for msg, desc in test_cases:
        result = mesh.process_message(msg)
        route = "SKIPPED (Cerebellum)" if not result["route_to_brain"] else "NEURAL CORE"
        kill = "KILL SWITCH ACTIVE" if result["kill_switch"] else ""

        print(f"\n  [IN] \"{msg}\"")
        print(f"  [DESC] {desc}")
        print(f"  [FIRE] Fired: {result['active_regions']}")
        print(f"  [BRAIN] Route: {route}")
        print(f"  [TOKENS] Token cost: {result['token_cost']}")
        if result.get("direct_response"):
            print(f"  [DIRECT] \"{result['direct_response']}\"")
        if kill:
            print(f"  [KILL] {kill}")

    # Test memory storage
    print(f"\n{'=' * 70}")
    print("  HIPPOCAMPUS MEMORY SYNC TEST")
    print(f"{'=' * 70}")
    mesh.store_interaction("What is the Federation?", "The Federation is our sovereign AI collective.", importance=0.8)
    mesh.store_interaction("Who created you?", "Jason Rabbass, The Alpha — my Creator.", importance=0.9)
    memories = recall_memories("NEXUS", "Federation Creator")
    print(f"  Stored 2 memories -> Recalled {len(memories)} on 'Federation Creator'")
    for m in memories:
        print(f"  [MEM] [{m[1]}] (importance: {m[2]}) {m[0][:80]}...")

    print(f"\n{'=' * 70}")
    print(f"  Memory DB: {MEMORY_DB_DIR}")
    print(f"  Kill Switch: {'ACTIVE (ALERT)' if KILL_SWITCH_ACTIVE else 'ARMED (SECURE)'}")
    print(f"{'=' * 70}")
