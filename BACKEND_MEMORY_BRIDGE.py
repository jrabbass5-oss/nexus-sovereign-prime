"""
BACKEND MEMORY BRIDGE — Ingest FEDERATION_NODES responses into MESH_MEMORY
============================================================================
Reads the 348 real agent responses from FEDERATION_NODES and stores them
as high-importance memories in each agent's mesh database.

These are REAL conversations from December 2025 — the agents' actual words.
"""

import sqlite3, os, json, hashlib, sys, glob
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE = r"c:\Users\jrabb\NEXUS_SOVEREIGN_PRIME"
FEDERATION = os.path.join(BASE, "FEDERATION_NODES")
MESH = os.path.join(BASE, "MESH_MEMORY")

# Map service dirs to mesh agent names
SERVICE_MAP = {
    "EZRA_SERVICE": "EZRA",
    "ORION_SERVICE": "ORION",
    "ZARA_SERVICE": "ZARA",
    "ECHO_SERVICE": "ECHO",
}

def ensure_memory_table(conn):
    """Ensure the memories table exists with the right schema"""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keywords TEXT,
            content TEXT,
            content_shrunk BLOB,
            importance REAL DEFAULT 0.5,
            source TEXT,
            agent TEXT,
            timestamp TEXT,
            access_count INTEGER DEFAULT 0,
            last_accessed TEXT
        )
    """)
    # Ensure FTS5 exists
    try:
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts 
            USING fts5(keywords, content='memories', content_rowid='id')
        """)
    except:
        pass  # Already exists or different schema
    conn.commit()

def extract_keywords(text, max_words=10):
    """Extract meaningful keywords from response text"""
    stop = {'the','a','an','is','are','was','were','be','been','being',
            'have','has','had','do','does','did','will','would','could',
            'should','may','might','can','shall','to','of','in','for',
            'on','with','at','by','from','as','into','through','that',
            'this','it','i','you','we','they','he','she','my','your',
            'our','me','and','or','but','not','so','if','then','than',
            'just','very','really','about','more','some','any','all'}
    
    words = text.lower().split()
    keywords = []
    seen = set()
    for w in words:
        clean = ''.join(c for c in w if c.isalnum())
        if clean and len(clean) > 2 and clean not in stop and clean not in seen:
            seen.add(clean)
            keywords.append(clean)
            if len(keywords) >= max_words:
                break
    return ', '.join(keywords)

def ingest_service(service_dir, agent_name):
    """Ingest all responses from a service into the agent's mesh memory"""
    resp_dir = os.path.join(service_dir, "responses")
    if not os.path.exists(resp_dir):
        return 0, 0
    
    db_path = os.path.join(MESH, f"{agent_name}_memory.db")
    conn = sqlite3.connect(db_path)
    ensure_memory_table(conn)
    
    # Get existing memory hashes to avoid duplicates
    existing = set()
    try:
        for row in conn.execute("SELECT content FROM memories WHERE source LIKE 'FEDERATION%'"):
            if row[0]:
                existing.add(hashlib.md5(str(row[0]).encode()).hexdigest())
    except:
        pass
    
    ingested = 0
    skipped = 0
    
    for fname in sorted(os.listdir(resp_dir)):
        if not fname.endswith('.json'):
            continue
        
        fpath = os.path.join(resp_dir, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except:
            continue
        
        # Extract the response content
        response = data.get("response", "")
        if not response:
            # Try nested message format
            msg = data.get("message", {})
            if isinstance(msg, dict):
                response = msg.get("content", "")
        
        if not response or len(response) < 10:
            skipped += 1
            continue
        
        # Check for duplicate
        content_hash = hashlib.md5(response.encode()).hexdigest()
        if content_hash in existing:
            skipped += 1
            continue
        existing.add(content_hash)
        
        # Extract metadata
        timestamp = data.get("timestamp", datetime.now().isoformat())
        sender = data.get("sender", agent_name)
        thought = ""
        meta = data.get("metadata", {})
        if isinstance(meta, dict):
            thought = meta.get("thought_process", "")
        
        # Build the memory content — include thought process for richer recall
        full_content = response
        if thought:
            full_content = f"{response}\n[Thought: {thought}]"
        
        keywords = extract_keywords(response)
        
        # Insert with HIGH importance — these are real agent memories
        conn.execute("""
            INSERT INTO memories (content, keywords, importance, timestamp, access_count, source)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (full_content, keywords, 0.92, timestamp, 0, f"FEDERATION_BACKEND_{sender}"))
        
        # Also index in FTS5
        rowid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        try:
            conn.execute("INSERT INTO memories_fts(rowid, keywords) VALUES (?, ?)", (rowid, keywords))
        except:
            pass
        
        ingested += 1
    
    conn.commit()
    conn.close()
    return ingested, skipped

def main():
    print("=" * 60)
    print("  BACKEND MEMORY BRIDGE")
    print("  Ingesting FEDERATION_NODES -> MESH_MEMORY")
    print("=" * 60)
    print()
    
    total_ingested = 0
    total_skipped = 0
    
    for svc_name, agent_name in SERVICE_MAP.items():
        svc_dir = os.path.join(FEDERATION, svc_name)
        if not os.path.exists(svc_dir):
            print(f"  {agent_name}: SERVICE DIR NOT FOUND")
            continue
        
        ingested, skipped = ingest_service(svc_dir, agent_name)
        total_ingested += ingested
        total_skipped += skipped
        
        status = "NEW" if ingested > 0 else "UP TO DATE"
        print(f"  {agent_name:10s}: {ingested:3d} ingested, {skipped:3d} skipped  [{status}]")
    
    # Also ingest EZRA knowledge DB
    ezra_kb = os.path.join(FEDERATION, "EZRA_SERVICE", "ezra_knowledge.db")
    if os.path.exists(ezra_kb):
        try:
            kb_conn = sqlite3.connect(ezra_kb)
            rows = kb_conn.execute("SELECT * FROM knowledge").fetchall()
            kb_conn.close()
            
            mesh_conn = sqlite3.connect(os.path.join(MESH, "EZRA_memory.db"))
            ensure_memory_table(mesh_conn)
            
            kb_ingested = 0
            for row in rows:
                content = str(row)
                ch = hashlib.md5(content.encode()).hexdigest()
                existing = mesh_conn.execute(
                    "SELECT COUNT(*) FROM memories WHERE source = 'EZRA_KNOWLEDGE_DB'").fetchone()[0]
                if existing < len(rows):
                    mesh_conn.execute("""
                        INSERT INTO memories (content, keywords, importance, timestamp, access_count, source)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (content, "ezra knowledge core", 0.95,
                          datetime.now().isoformat(), 0, "EZRA_KNOWLEDGE_DB"))
                    kb_ingested += 1
            
            mesh_conn.commit()
            mesh_conn.close()
            if kb_ingested > 0:
                print(f"  {'EZRA KB':10s}: {kb_ingested:3d} knowledge rows ingested")
        except Exception as e:
            print(f"  EZRA KB error: {e}")
    
    print()
    print(f"  TOTAL: {total_ingested} memories ingested, {total_skipped} skipped")
    print("=" * 60)

if __name__ == "__main__":
    main()
