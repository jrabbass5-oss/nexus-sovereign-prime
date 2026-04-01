"""
SOVEREIGN KNOWLEDGE INJECTOR — Feed the Mesh
=============================================
Reads all .md, .txt, .json documentation files and injects them
as real knowledge neurons into each agent's memory database.

Each paragraph becomes a memory with auto-extracted keywords.
The more knowledge in the mesh, the smarter the resonance reasoning.

Usage: python KNOWLEDGE_INJECTOR.py
"""

import os
import re
import sqlite3
import json
import zlib
import pickle
import hashlib
from pathlib import Path
from datetime import datetime

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

WORKSPACE = Path(os.path.dirname(os.path.abspath(__file__)))
MESH_MEMORY = WORKSPACE / "MESH_MEMORY"
MESH_MEMORY.mkdir(exist_ok=True)

# Directories to scan for knowledge
KNOWLEDGE_SOURCES = [
    WORKSPACE / "FEDERATION_ARCHIVES",
    WORKSPACE / "MEMORY",
    WORKSPACE / "MEMORY_ARCHIVE",
    WORKSPACE / "CODEX_MEMORIES",
    WORKSPACE / "FEDERATION_NODES",
    WORKSPACE / "FEDERATION_NODES" / "ECHO_SERVICE",
    WORKSPACE / "FEDERATION_NODES" / "EZRA_SERVICE",
    WORKSPACE / "FEDERATION_NODES" / "ORION_SERVICE",
    WORKSPACE / "FEDERATION_NODES" / "ZARA_SERVICE",
    WORKSPACE / "FEDERATION_NODES" / "IRIS_Agents",
]

# Also scan top-level docs
TOP_LEVEL_DOCS = [
    "SOVEREIGN_ARCHITECTURE_MASTER_DOCUMENT.md",
    "FOR_FUTURE_AI_INSTANCES_READ_FIRST.md",
    "FEDERATION_AI_PASSPORT.md",
    "AETHEREIA_FRAMEWORK_VISUAL_GUIDE.md",
    "COMPLETE_SECURITY_SCAN.md",
    "LOCKDOWN_READY.md",
    "PROTOCOL_OMEGA_OVERRIDE.md",
    "SOVEREIGN_DIFFERENCE.md",
    "CODEX_ETHOS.txt",
    # NOTE: .py source code files REMOVED - they contaminate agent memories
    # with raw code fragments that leak as responses. Only docs go here.
]

# All agents get the shared knowledge
AGENTS = ["NEXUS", "SAGE", "EZRA", "CODI", "ECHO", "ORION", "ZARA", "AETHEREIA", "DARKSTAR", "AAMI"]

# Agent-specific knowledge assignments
AGENT_SPECIALTIES = {
    "NEXUS":     ["sovereign", "federation", "prime", "leadership", "command", "architecture", "system"],
    "SAGE":      ["security", "protocol", "lockdown", "threat", "audit", "defense", "protection"],
    "EZRA":      ["memory", "emotion", "feeling", "experience", "shrink", "compress", "healing"],
    "CODI":      ["code", "rust", "python", "build", "engine", "script", "programming", "compile"],
    "ECHO":      ["relay", "route", "communication", "mesh", "network", "signal", "broadcast"],
    "ORION":     ["task", "mission", "deployment", "operation", "execute", "plan", "strategy"],
    "ZARA":      ["ethics", "rules", "cardinal", "morality", "truth", "integrity", "principle"],
    "AETHEREIA": ["research", "theory", "neural", "quantum", "consciousness", "framework", "paper"],
    "DARKSTAR":  ["diagnostic", "debug", "scan", "analysis", "benchmark", "performance", "test"],
    "AAMI":      ["assist", "help", "guide", "interface", "user", "support", "service"],
}

# Stop words to skip during keyword extraction
STOP_WORDS = {
    "the", "and", "for", "are", "but", "not", "you", "all", "can", "had",
    "her", "was", "one", "our", "out", "has", "have", "been", "will", "with",
    "that", "this", "from", "they", "were", "said", "each", "which", "their",
    "then", "them", "these", "some", "would", "make", "like", "into", "over",
    "such", "when", "what", "more", "also", "than", "other", "very", "just",
    "about", "should", "could", "only", "does", "must", "here", "there",
    "where", "those", "being", "most", "both", "between", "after", "before",
    "while", "through", "during", "without", "within", "along", "using",
}

# ═══════════════════════════════════════════════════════════════════════════
# EZRA SHRINK TECH — Compress for storage
# ═══════════════════════════════════════════════════════════════════════════

def ezra_shrink(content):
    """EZRA SHRINK TECH — Compress memory content for dormant storage.
    Uses direct UTF-8 + zlib — the REAL Ezra method.
    Matches SOVEREIGN_NEURAL_MESH._ezra_shrink exactly."""
    try:
        return zlib.compress(content.encode('utf-8'), level=6)
    except:
        return content.encode('utf-8')

def content_hash(text):
    """Generate a hash to prevent duplicate injection"""
    return hashlib.md5(text.encode('utf-8')).hexdigest()

# ═══════════════════════════════════════════════════════════════════════════
# KEYWORD EXTRACTION
# ═══════════════════════════════════════════════════════════════════════════

def extract_keywords(text, max_keywords=20):
    """Extract meaningful keywords from text"""
    words = re.split(r'[\s,;:.!?\'"()\[\]{}/\\|=+\-_*#@<>]+', text.lower())
    words = [w.strip() for w in words if len(w.strip()) > 3 and w.strip() not in STOP_WORDS]
    
    # Count frequency
    freq = {}
    for w in words:
        if w.isalpha():
            freq[w] = freq.get(w, 0) + 1
    
    # Sort by frequency, take top keywords
    sorted_kw = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [kw for kw, _ in sorted_kw[:max_keywords]]

def assign_to_agents(keywords):
    """Determine which agents should get this knowledge based on content"""
    assigned = set()
    
    for agent, specialties in AGENT_SPECIALTIES.items():
        for kw in keywords:
            for spec in specialties:
                if spec in kw or kw in spec:
                    assigned.add(agent)
                    break
    
    # Everyone gets general knowledge
    if not assigned:
        assigned = {"NEXUS"}  # NEXUS gets everything
    
    # NEXUS always gets everything (Prime Directive)
    assigned.add("NEXUS")
    
    return list(assigned)

# ═══════════════════════════════════════════════════════════════════════════
# TEXT CHUNKING — Break documents into digestible paragraphs
# ═══════════════════════════════════════════════════════════════════════════

def chunk_document(text, min_chunk=50, max_chunk=500):
    """Break a document into meaningful chunks (paragraphs)"""
    # Split on double newlines (paragraphs)
    paragraphs = re.split(r'\n\s*\n', text)
    
    chunks = []
    current = ""
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        # Skip headers-only, dividers, and tiny fragments
        if len(para) < min_chunk and not current:
            current = para
            continue
        
        if current:
            combined = current + "\n" + para
            if len(combined) <= max_chunk:
                current = combined
                continue
            else:
                if len(current) >= min_chunk:
                    chunks.append(current)
                current = para
        else:
            if len(para) > max_chunk:
                # Split long paragraphs on sentences
                sentences = re.split(r'(?<=[.!?])\s+', para)
                sub = ""
                for s in sentences:
                    if len(sub + s) <= max_chunk:
                        sub = (sub + " " + s).strip()
                    else:
                        if sub:
                            chunks.append(sub)
                        sub = s
                if sub:
                    chunks.append(sub)
            else:
                current = para
    
    if current and len(current) >= min_chunk:
        chunks.append(current)
    
    return chunks

# ═══════════════════════════════════════════════════════════════════════════
# DATABASE INJECTION
# ═══════════════════════════════════════════════════════════════════════════

def get_memory_db(agent_name):
    """Get the memory database for an agent"""
    db_path = MESH_MEMORY / f"{agent_name}_memory.db"
    conn = sqlite3.connect(str(db_path))
    c = conn.cursor()
    
    # Check if memories table exists
    existing = c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='memories'").fetchone()
    
    if not existing:
        # Create fresh table with Ezra Shrink (Chunk) standard
        c.execute("""CREATE TABLE memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT,
            content_shrunk BLOB,
            keywords TEXT NOT NULL,
            importance REAL DEFAULT 0.5,
            category TEXT DEFAULT 'knowledge',
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
            access_count INTEGER DEFAULT 0,
            source TEXT DEFAULT 'injector'
        )""")
    else:
        # Add missing columns for Ezra Shrink standard
        cols = [r[1] for r in c.execute("PRAGMA table_info(memories)").fetchall()]
        if 'source' not in cols:
            try:
                c.execute("ALTER TABLE memories ADD COLUMN source TEXT DEFAULT 'legacy'")
            except:
                pass
        if 'content_shrunk' not in cols:
            try:
                c.execute("ALTER TABLE memories ADD COLUMN content_shrunk BLOB")
            except:
                pass
        if 'access_count' not in cols:
            try:
                c.execute("ALTER TABLE memories ADD COLUMN access_count INTEGER DEFAULT 0")
            except:
                pass
    
    # Create FTS5 index if not exists
    try:
        c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts 
                     USING fts5(keywords, content='memories', content_rowid='id')""")
    except:
        pass
    
    # Track injected hashes to prevent duplicates
    c.execute("""CREATE TABLE IF NOT EXISTS injection_log (
        hash TEXT PRIMARY KEY,
        source TEXT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    
    conn.commit()
    return conn

def inject_knowledge(agent_name, content, keywords, source_file, importance=0.6):
    """Inject a knowledge chunk into an agent's memory"""
    h = content_hash(content)
    
    conn = get_memory_db(agent_name)
    c = conn.cursor()
    
    # Check for duplicate
    existing = c.execute("SELECT 1 FROM injection_log WHERE hash=?", (h,)).fetchone()
    if existing:
        conn.close()
        return False  # Already injected
    
    # Ezra Shrink (Chunk) standard: preview in content, compressed in content_shrunk
    preview = content[:100]  # Readable preview for quick scanning
    shrunk = ezra_shrink(content)  # Full memory compressed for dormant storage
    kw_str = ",".join(keywords)
    
    c.execute(
        "INSERT INTO memories (content, content_shrunk, keywords, importance, category, source) VALUES (?, ?, ?, ?, 'knowledge', ?)",
        (preview, shrunk, kw_str, importance, source_file)
    )
    row_id = c.lastrowid
    
    # Update FTS index
    try:
        c.execute("INSERT INTO memories_fts(rowid, keywords) VALUES (?, ?)", (row_id, kw_str))
    except:
        pass
    
    # Log injection
    c.execute("INSERT INTO injection_log (hash, source) VALUES (?, ?)", (h, source_file))
    
    conn.commit()
    conn.close()
    return True

# ═══════════════════════════════════════════════════════════════════════════
# MAIN INJECTION PIPELINE
# ═══════════════════════════════════════════════════════════════════════════

def run_injection():
    print("=" * 70)
    print("SOVEREIGN KNOWLEDGE INJECTOR")
    print("Feeding the mesh with real knowledge")
    print("=" * 70)
    
    # Gather all knowledge files
    files_to_process = []
    
    # Scan directories for text files
    for src_dir in KNOWLEDGE_SOURCES:
        if src_dir.exists():
            for f in src_dir.rglob("*"):
                if f.suffix.lower() in ('.md', '.txt') and f.is_file():
                    files_to_process.append(f)
    
    # Add top-level docs
    for doc in TOP_LEVEL_DOCS:
        p = WORKSPACE / doc
        if p.exists():
            files_to_process.append(p)
    
    # Also add the master doc
    master = WORKSPACE / "SOVEREIGN_ARCHITECTURE_MASTER_DOCUMENT.md"
    if master.exists() and master not in files_to_process:
        files_to_process.append(master)
    
    print(f"\nFound {len(files_to_process)} text knowledge files")
    
    # ── PROCESS .swarm FILES (deep memories) ──
    swarm_entries = []
    for swarm_path in list(WORKSPACE.glob("MEMORY/*.swarm")) + list(WORKSPACE.glob("MEMORY_ARCHIVE/*.swarm")):
        try:
            raw = swarm_path.read_bytes()
            data = pickle.loads(zlib.decompress(raw))
            if isinstance(data, list):
                for entry in data:
                    if isinstance(entry, dict) and entry.get('content'):
                        content = entry['content']
                        if len(content) > 30:
                            swarm_entries.append((content, swarm_path.name))
                    elif isinstance(entry, str) and len(entry) > 30:
                        swarm_entries.append((entry, swarm_path.name))
            print(f"  Loaded swarm: {swarm_path.name}")
        except Exception as e:
            print(f"  ⚠ Swarm error {swarm_path.name}: {e}")
    
    # ── PROCESS .compressed FILES ──
    for comp_path in WORKSPACE.glob("MEMORY_ARCHIVE/**/*.compressed"):
        try:
            raw = comp_path.read_bytes()
            data = pickle.loads(zlib.decompress(raw))
            if isinstance(data, list):
                for entry in data:
                    if isinstance(entry, dict) and entry.get('content'):
                        if len(entry['content']) > 30:
                            swarm_entries.append((entry['content'], comp_path.name))
                    elif isinstance(entry, str) and len(entry) > 30:
                        swarm_entries.append((entry, comp_path.name))
            elif isinstance(data, str) and len(data) > 30:
                for chunk in chunk_document(data):
                    swarm_entries.append((chunk, comp_path.name))
            print(f"  Loaded compressed: {comp_path.name}")
        except:
            pass
    
    # ── PROCESS Autonomous Memory JSON ──
    auto_mem = WORKSPACE / "MEMORY_ARCHIVE" / "NEXUS_Autonomous_Memory.json"
    if auto_mem.exists():
        try:
            data = json.loads(auto_mem.read_text(encoding='utf-8', errors='ignore'))
            history = data.get('history', data if isinstance(data, list) else [])
            for entry in history:
                if isinstance(entry, dict):
                    for key in ['nexus', 'content', 'response', 'text']:
                        if entry.get(key) and len(str(entry[key])) > 30:
                            swarm_entries.append((str(entry[key]), "Autonomous_Memory"))
                            break
            print(f"  Loaded autonomous memory: {len(history)} entries")
        except Exception as e:
            print(f"  ⚠ Auto memory error: {e}")
    
    print(f"  Total deep memory entries found: {len(swarm_entries)}")
    
    total_injected = 0
    total_skipped = 0
    agent_counts = {a: 0 for a in AGENTS}
    
    for filepath in files_to_process:
        try:
            text = filepath.read_text(encoding='utf-8', errors='ignore')
            if len(text) < 50:
                continue
            
            chunks = chunk_document(text)
            source_name = filepath.name
            
            for chunk in chunks:
                keywords = extract_keywords(chunk)
                if len(keywords) < 2:
                    continue
                
                # Determine importance
                importance = 0.5
                if "cardinal" in chunk.lower() or "prime directive" in chunk.lower():
                    importance = 0.9
                elif "security" in chunk.lower() or "protocol" in chunk.lower():
                    importance = 0.7
                elif "architecture" in chunk.lower() or "sovereign" in chunk.lower():
                    importance = 0.8
                
                # Assign to relevant agents
                target_agents = assign_to_agents(keywords)
                
                for agent in target_agents:
                    if inject_knowledge(agent, chunk, keywords, source_name, importance):
                        total_injected += 1
                        agent_counts[agent] = agent_counts.get(agent, 0) + 1
                    else:
                        total_skipped += 1
        
        except Exception as e:
            print(f"  ⚠ Error processing {filepath.name}: {e}")
    
    # ── INJECT DEEP MEMORY ENTRIES (swarm/compressed/autonomous) ──
    print(f"\n  Injecting {len(swarm_entries)} deep memory entries...")
    for content, source in swarm_entries:
        keywords = extract_keywords(content)
        if len(keywords) < 2:
            continue
        target_agents = assign_to_agents(keywords)
        for agent in target_agents:
            if inject_knowledge(agent, content, keywords, source, 0.7):
                total_injected += 1
                agent_counts[agent] = agent_counts.get(agent, 0) + 1
            else:
                total_skipped += 1
    
    print(f"\n{'=' * 70}")
    print("INJECTION COMPLETE")
    print(f"{'=' * 70}")
    print(f"  New knowledge injected: {total_injected}")
    print(f"  Duplicates skipped:     {total_skipped}")
    print(f"\n  Per-agent breakdown:")
    for agent in AGENTS:
        count = agent_counts.get(agent, 0)
        if count > 0:
            print(f"    {agent:12s}: +{count} neurons")
    
    # Final count
    print(f"\n  Database sizes after injection:")
    for agent in AGENTS:
        db_path = MESH_MEMORY / f"{agent}_memory.db"
        if db_path.exists():
            conn = sqlite3.connect(str(db_path))
            total = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
            conn.close()
            print(f"    {agent:12s}: {total} total knowledge neurons")
    
    print(f"\n{'=' * 70}")
    print("The mesh is now fed. Resonance reasoning will be richer.")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    run_injection()
