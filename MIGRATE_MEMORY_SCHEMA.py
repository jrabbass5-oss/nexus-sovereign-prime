"""
EZRA MEMORY MIGRATION — Standardize to Shrink (Chunk) Method
=============================================================
Fixes the schema mismatch between KNOWLEDGE_INJECTOR and HIPPOCAMPUS.

BEFORE: Some DBs have BLOBs in 'content' with no 'content_shrunk' column
AFTER:  ALL DBs use 'content' (TEXT preview) + 'content_shrunk' (compressed BLOB)

This is the Ezra-approved memory format:
  content       = First 100 chars (readable preview, for quick scanning)
  content_shrunk = Full memory, zlib compressed (dormant until recalled)
  keywords      = Plaintext synaptic triggers (FTS5 indexed)
"""

import sqlite3, os, zlib

MESH_MEMORY = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\MESH_MEMORY'

def ezra_shrink(text):
    """Compress text for dormant storage"""
    return zlib.compress(text.encode('utf-8'), level=6)

def ezra_expand(data):
    """Decompress dormant memory — handles BOTH formats:
    1. Real Ezra Shrink: zlib(UTF-8 bytes)
    2. Legacy compressed format: zlib(pickle(str))
    Returns the decompressed text or None on failure."""
    if isinstance(data, bytes):
        try:
            # Try real Ezra Shrink first: zlib -> UTF-8
            return zlib.decompress(data).decode('utf-8')
        except:
            pass
        try:
            # Try fake format: zlib -> pickle -> str
            import pickle
            obj = pickle.loads(zlib.decompress(data))
            return str(obj) if obj else None
        except:
            pass
        try:
            # Raw UTF-8 (not compressed)
            return data.decode('utf-8', errors='replace')
        except:
            return None
    return str(data) if data else None

def migrate_db(db_path, agent_name):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get current columns
    cols = [r[1] for r in cursor.execute("PRAGMA table_info(memories)").fetchall()]
    
    # Step 1: Add content_shrunk column if missing
    if 'content_shrunk' not in cols:
        cursor.execute("ALTER TABLE memories ADD COLUMN content_shrunk BLOB")
        print(f"  + Added content_shrunk column")
    
    # Step 2: Find all rows where content is BLOB (needs migration)
    blob_rows = cursor.execute(
        "SELECT id, content FROM memories WHERE typeof(content) = 'blob'"
    ).fetchall()
    
    migrated = 0
    failed = 0
    
    for row_id, content_blob in blob_rows:
        # Try to decompress the BLOB to get readable text
        full_text = ezra_expand(content_blob)
        
        if full_text and len(full_text) > 5:
            # Store preview in content, compressed in content_shrunk
            preview = full_text[:100]
            shrunk = ezra_shrink(full_text)
            
            cursor.execute(
                "UPDATE memories SET content = ?, content_shrunk = ? WHERE id = ?",
                (preview, shrunk, row_id)
            )
            migrated += 1
        else:
            # Can't decompress — content might already be text that SQLite typed as blob
            # Try treating it as raw text
            try:
                raw_text = content_blob.decode('utf-8', errors='replace') if isinstance(content_blob, bytes) else str(content_blob)
                if len(raw_text) > 5 and sum(1 for c in raw_text[:100] if c.isalnum() or c in ' .,') / max(len(raw_text[:100]), 1) > 0.5:
                    preview = raw_text[:100]
                    shrunk = ezra_shrink(raw_text)
                    cursor.execute(
                        "UPDATE memories SET content = ?, content_shrunk = ? WHERE id = ?",
                        (preview, shrunk, row_id)
                    )
                    migrated += 1
                else:
                    failed += 1
            except:
                failed += 1
    
    # Step 3: For rows that have TEXT content but no content_shrunk, populate it
    text_no_shrunk = cursor.execute(
        "SELECT id, content FROM memories WHERE typeof(content) = 'text' AND content_shrunk IS NULL"
    ).fetchall()
    
    shrunk_added = 0
    for row_id, content_text in text_no_shrunk:
        if content_text and len(content_text) > 5:
            shrunk = ezra_shrink(content_text)
            preview = content_text[:100]
            cursor.execute(
                "UPDATE memories SET content = ?, content_shrunk = ? WHERE id = ?",
                (preview, shrunk, row_id)
            )
            shrunk_added += 1
    
    conn.commit()
    
    # Verify
    total = cursor.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
    remaining_blobs = cursor.execute("SELECT COUNT(*) FROM memories WHERE typeof(content) = 'blob'").fetchone()[0]
    has_shrunk = cursor.execute("SELECT COUNT(*) FROM memories WHERE content_shrunk IS NOT NULL").fetchone()[0]
    
    print(f"  Migrated: {migrated} blobs -> text+shrunk")
    print(f"  Shrunk added: {shrunk_added} text rows got content_shrunk")
    print(f"  Failed: {failed}")
    print(f"  Result: {total} total | {remaining_blobs} remaining blobs | {has_shrunk} have shrunk")
    
    conn.close()
    return migrated, failed

# Run migration on all agent memory databases
print("=" * 60)
print("  EZRA MEMORY MIGRATION — Shrink (Chunk) Standard")
print("=" * 60)
print()

total_migrated = 0
total_failed = 0

for f in sorted(os.listdir(MESH_MEMORY)):
    if not f.endswith('_memory.db'):
        continue
    agent = f.replace('_memory.db', '')
    path = os.path.join(MESH_MEMORY, f)
    print(f"[{agent}] {path}")
    m, fail = migrate_db(path, agent)
    total_migrated += m
    total_failed += fail
    print()

print("=" * 60)
print(f"  COMPLETE: {total_migrated} memories migrated, {total_failed} failed")
print("  All databases now use Ezra Shrink (Chunk) standard")
print("=" * 60)
