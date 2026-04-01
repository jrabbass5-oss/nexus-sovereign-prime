"""
ZARA GOVERNANCE — Memory Quality Correction
============================================
ZARA's role: Ensure conversational knowledge outranks raw code/doc fragments.

Actions:
1. DEMOTE: Old memories containing code/SQL/raw docs → importance 0.1
2. PROMOTE: ZARA-curated conversational knowledge → importance 0.95
3. REBUILD: FTS5 indexes for all agents to ensure complete coverage
"""

import sqlite3, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')

MESH_MEMORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'MESH_MEMORY')

def is_code_fragment(text):
    """ZARA quality gate — detect non-conversational content"""
    if not text:
        return False
    signs = sum([
        'def ' in text and '(' in text,
        'import ' in text[:50],
        'conn.execute' in text.lower(),
        'CREATE TABLE' in text.upper(),
        text.count('(') > 5,
        text.count('{') > 3,
        'cursor.' in text.lower(),
        'try:' in text and 'except' in text,
        'return ' in text and '(' in text,
        text.strip().startswith('```'),
        text.strip().startswith('#!'),
        '\\n' in text[:100],  # escaped newlines = raw string
        'class ' in text and ':' in text,
        '.execute(' in text,
        'SELECT ' in text and 'FROM ' in text,
        text.count('=') > 4,
    ])
    return signs >= 2

def is_raw_doc(text):
    """ZARA quality gate — detect raw document fragments"""
    if not text:
        return False
    signs = sum([
        text.strip().startswith('**Document sealed'),
        text.strip().startswith('# '),
        text.strip().startswith('## '),
        text.strip().startswith('### '),
        '| Metric' in text,
        '|-----' in text,
        text.strip().startswith('Classification:'),
        text.strip().startswith('Status: FEDERATION'),
        '```' in text,
        '**' in text and text.count('**') > 4,
        text.count('\n') > 10 and text.count('#') > 3,
    ])
    return signs >= 2


def zara_correct_agent(agent_name):
    """ZARA: Correct memory quality for one agent"""
    db_path = os.path.join(MESH_MEMORY, f"{agent_name.lower()}_memory.db")
    if not os.path.exists(db_path):
        return 0, 0, 0
    
    conn = sqlite3.connect(db_path)
    
    demoted = 0
    promoted = 0
    
    # Scan all memories
    rows = conn.execute("SELECT id, content, importance, source, keywords FROM memories").fetchall()
    
    for mid, content, imp, source, keywords in rows:
        text = str(content) if content else ""
        src = str(source) if source else ""
        
        # PROMOTE: ZARA-curated knowledge → 0.95
        if 'ZARA' in src or 'ZARA_EZRA' in src:
            if imp < 0.9:
                conn.execute("UPDATE memories SET importance = 0.95 WHERE id = ?", (mid,))
                promoted += 1
            continue
        
        # DEMOTE: Code fragments → 0.1
        if is_code_fragment(text):
            if imp > 0.15:
                conn.execute("UPDATE memories SET importance = 0.1 WHERE id = ?", (mid,))
                demoted += 1
            continue
        
        # DEMOTE: Raw docs → 0.2
        if is_raw_doc(text):
            if imp > 0.25:
                conn.execute("UPDATE memories SET importance = 0.2 WHERE id = ?", (mid,))
                demoted += 1
            continue
    
    conn.commit()
    
    # REBUILD FTS5: Drop and recreate to ensure all memories are indexed
    fts_rebuilt = 0
    try:
        conn.execute("DROP TABLE IF EXISTS memories_fts")
        conn.execute("""
            CREATE VIRTUAL TABLE memories_fts 
            USING fts5(keywords, content='memories', content_rowid='id')
        """)
        # Re-index all memories
        cursor = conn.execute("SELECT id, keywords FROM memories")
        for rid, kw in cursor:
            if kw:
                conn.execute("INSERT INTO memories_fts(rowid, keywords) VALUES (?, ?)", (rid, kw))
                fts_rebuilt += 1
        conn.commit()
    except Exception as e:
        print(f"    FTS5 rebuild error: {e}")
    
    conn.close()
    return demoted, promoted, fts_rebuilt


def main():
    print("=" * 60)
    print("  ZARA GOVERNANCE — Memory Quality Correction")
    print("=" * 60)
    print()
    
    agents = ["NEXUS", "SAGE", "EZRA", "CODI", "ECHO", "ORION", 
              "ZARA", "AETHEREIA", "DARKSTAR", "AAMI"]
    
    total_demoted = 0
    total_promoted = 0
    total_fts = 0
    
    for agent in agents:
        demoted, promoted, fts = zara_correct_agent(agent)
        if demoted > 0 or promoted > 0:
            print(f"  📋 {agent:12s}: {demoted:3d} demoted, {promoted:3d} promoted, {fts:4d} FTS5 indexed")
        total_demoted += demoted
        total_promoted += promoted
        total_fts += fts
    
    print()
    print("=" * 60)
    print(f"  ZARA CORRECTION COMPLETE")
    print(f"  Demoted (code/docs → low priority): {total_demoted}")
    print(f"  Promoted (ZARA curated → high priority): {total_promoted}")
    print(f"  FTS5 rebuilt: {total_fts} memories indexed")
    print("=" * 60)


if __name__ == "__main__":
    main()
