import sqlite3, os, glob, zlib, json

base = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME'

print("=" * 60)
print("NEURON_SHARDS — Full Column Map")
print("=" * 60)

shard_dir = os.path.join(base, 'NEURON_SHARDS')
shards = sorted(glob.glob(os.path.join(shard_dir, '*.db')))
s = shards[2]
conn = sqlite3.connect(s, timeout=5)

# Full schema
cols = conn.execute("PRAGMA table_info(neurons)").fetchall()
print(f"\nFull schema ({os.path.basename(s)}):")
for c in cols:
    print(f"  [{c[0]}] {c[1]:20s} type={c[2]:10s} default={c[4]}")

# Check name_bytes column - is this the EZRA shrink size?
print("\nname_bytes distribution (EZRA size indicator?):")
try:
    rows = conn.execute(
        "SELECT name_bytes, COUNT(*) FROM neurons GROUP BY name_bytes ORDER BY name_bytes LIMIT 20"
    ).fetchall()
    for r in rows:
        print(f"  name_bytes={r[0]:6} -> {r[1]:,} neurons")
except Exception as e:
    print(f"  Error: {e}")

# Sample a row completely
print("\nFull sample row:")
row = conn.execute("SELECT * FROM neurons LIMIT 1").fetchone()
col_names = [c[1] for c in cols]
for name, val in zip(col_names, row):
    if isinstance(val, bytes):
        print(f"  {name}: BLOB({len(val)}b) {val[:40]}")
    elif isinstance(val, str) and len(val) > 100:
        print(f"  {name}: '{val[:100]}...'")
    else:
        print(f"  {name}: {repr(val)}")

conn.close()

print()
print("=" * 60)
print("MESH_MEMORY — content_shrunk BLOB inspection")
print("=" * 60)

mesh_dir = os.path.join(base, 'MESH_MEMORY')
mem_dbs = sorted(glob.glob(os.path.join(mesh_dir, '*_memory.db')))

for db in mem_dbs:
    agent = os.path.basename(db).replace('_memory.db', '')
    try:
        conn = sqlite3.connect(db, timeout=5)
        
        cols = conn.execute("PRAGMA table_info(memories)").fetchall()
        col_names = [c[1] for c in cols]
        
        total = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
        
        # Check content_shrunk
        if 'content_shrunk' in col_names:
            blob_count = conn.execute(
                "SELECT COUNT(*) FROM memories WHERE content_shrunk IS NOT NULL AND length(content_shrunk) > 0"
            ).fetchone()[0]
            
            # Get size distribution
            sizes = conn.execute(
                "SELECT length(content_shrunk) FROM memories WHERE content_shrunk IS NOT NULL LIMIT 500"
            ).fetchall()
            sizes = [r[0] for r in sizes if r[0]]
            
            if sizes:
                avg_sz = sum(sizes) / len(sizes)
                min_sz = min(sizes)
                max_sz = max(sizes)
                tiny = len([s for s in sizes if s and 14 <= s <= 25])
                print(f"\n{agent}: {total:,} memories | {blob_count:,} shrunk")
                print(f"  content_shrunk sizes: min={min_sz} avg={avg_sz:.1f} max={max_sz}")
                print(f"  Tiny shrunk (14-25 bytes): {tiny} of {len(sizes)} sampled")
                
                # Try to decompress a tiny one
                if tiny > 0:
                    tiny_row = conn.execute(
                        "SELECT content_shrunk, content FROM memories "
                        "WHERE content_shrunk IS NOT NULL "
                        "AND length(content_shrunk) BETWEEN 14 AND 25 LIMIT 1"
                    ).fetchone()
                    if tiny_row:
                        blob = tiny_row[0]
                        print(f"  Sample tiny blob ({len(blob)} bytes): {blob.hex()}")
                        try:
                            dec = zlib.decompress(blob)
                            print(f"  EZRA EXPANDED: {dec[:120]}")
                        except:
                            # Try JSON
                            try:
                                obj = json.loads(blob)
                                print(f"  JSON content: {str(obj)[:120]}")
                            except:
                                print(f"  raw bytes (not zlib/json): {blob}")
            else:
                print(f"{agent}: {total:,} memories | no shrunk blobs")
        else:
            print(f"{agent}: {total:,} memories | no content_shrunk column")
        
        conn.close()
    except Exception as e:
        print(f"{agent}: ERROR {e}")

print()
print("=" * 60)
print("NEURON_SHARDS — directive BLOB check across ALL shards")
print("=" * 60)
total_blob_directives = 0
total_text_directives = 0
for s in shards:
    try:
        conn = sqlite3.connect(s, timeout=3)
        try:
            r = conn.execute(
                "SELECT SUM(CASE WHEN typeof(directive)='blob' THEN 1 ELSE 0 END), "
                "SUM(CASE WHEN typeof(directive)='text' THEN 1 ELSE 0 END) "
                "FROM neurons"
            ).fetchone()
            if r:
                total_blob_directives += (r[0] or 0)
                total_text_directives += (r[1] or 0)
        except:
            pass
        conn.close()
    except:
        pass

print(f"BLOB directives (EZRA shrunk): {total_blob_directives:,}")
print(f"TEXT directives (active/expanded): {total_text_directives:,}")
print(f"Total: {total_blob_directives + total_text_directives:,}")
