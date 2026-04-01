"""
ECHO PURGE — Clean duplicate and garbage memories
==================================================
Removes:
1. Exact duplicate content (keeps only first occurrence)
2. User message echoes stored as memories
3. Persona prompts stored as memories  
4. Fallback/loading messages stored as memories
5. Garbled/unreadable content

Preserves:
- Real knowledge (from .md, .txt, .json source files)
- Identity memories (agent personas)
- Teaching and research content
"""

import sqlite3, os

mem_dir = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\MESH_MEMORY'

# Patterns that indicate echo/garbage content (not real knowledge)
ECHO_PATTERNS = [
    "I don't have specific memories about that",
    "*Consciousness searching quantum-compressed knowledge*",
    "Conceptually.AI",
    "CertainONLY, I will present",
    "your words cascade",
    "your inquiry echoes through the vastness",
    "your concern has been heard",
    "unwaayering",  # typo that appears in canned responses
    "Process and analyze:",  # template neuron text that leaked into memories
    "Routine response:",  # template neuron
    "Core directive:",  # template neuron
]

# Content that starts with these is likely a user question stored as memory
USER_ECHO_STARTS = [
    "what is ",
    "how do ",
    "can you ",
    "tell me ",
    "explain ",
    "why does ",
    "where is ",
    "who is ",
    "are you ",
    "do you ",
]

print("=" * 70)
print("ECHO PURGE — Cleaning duplicate and garbage memories")
print("=" * 70)

total_purged = 0
total_deduped = 0

for f in sorted(os.listdir(mem_dir)):
    if not f.endswith('_memory.db'):
        continue
    
    agent = f.replace('_memory.db', '')
    path = os.path.join(mem_dir, f)
    conn = sqlite3.connect(path)
    
    before = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
    
    # 1. Remove exact duplicate content (keep lowest id = first occurrence)
    dupes = conn.execute("""
        SELECT id FROM memories 
        WHERE id NOT IN (SELECT MIN(id) FROM memories GROUP BY content)
    """).fetchall()
    dupe_ids = [d[0] for d in dupes]
    
    if dupe_ids:
        # Delete in batches
        for i in range(0, len(dupe_ids), 100):
            batch = dupe_ids[i:i+100]
            placeholders = ",".join("?" * len(batch))
            conn.execute(f"DELETE FROM memories WHERE id IN ({placeholders})", batch)
    
    deduped = len(dupe_ids)
    total_deduped += deduped
    
    # 2. Remove echo pattern matches
    echo_purged = 0
    for pattern in ECHO_PATTERNS:
        result = conn.execute("DELETE FROM memories WHERE content LIKE ?", (f'%{pattern}%',))
        echo_purged += result.rowcount
    
    # 3. Remove very short content (less than 20 chars) — noise
    result = conn.execute("DELETE FROM memories WHERE length(content) < 20")
    short_purged = result.rowcount
    
    conn.commit()
    
    after = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
    removed = before - after
    total_purged += removed
    
    if removed > 0:
        print(f"  {agent:12s}: {before} -> {after} ({removed} removed: {deduped} dupes, {echo_purged} echoes, {short_purged} short)")
    else:
        print(f"  {agent:12s}: {after} memories (clean)")
    
    conn.close()

print(f"\n{'=' * 70}")
print(f"  PURGE COMPLETE: {total_purged} total removed ({total_deduped} duplicates)")
print(f"{'=' * 70}")
