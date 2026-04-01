import sqlite3, os, glob, zlib

shard_dir = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\NEURON_SHARDS'
shards = sorted(glob.glob(os.path.join(shard_dir, '*.db')))

# Look at one shard in full detail
s = shards[2]  # neuron_shard_004 or similar - one with neurons
print(f"=== DEEP DIVE: {os.path.basename(s)} ===\n")

conn = sqlite3.connect(s, timeout=5)

# Full schema
print("SCHEMA:")
for row in conn.execute("PRAGMA table_info(neurons)").fetchall():
    print(f"  {row}")

print()

# Look at actual row data - all columns
print("SAMPLE ROWS (first 5, all columns):")
try:
    rows = conn.execute("SELECT * FROM neurons LIMIT 5").fetchall()
    cursor = conn.execute("PRAGMA table_info(neurons)")
    col_names = [c[1] for c in cursor.fetchall()]
    print(f"  Columns: {col_names}")
    print()
    for i, row in enumerate(rows):
        print(f"  ROW {i}:")
        for j, col in enumerate(col_names):
            val = row[j]
            if isinstance(val, bytes):
                print(f"    {col}: BLOB({len(val)} bytes) = {val[:30]}...")
                # Try to decompress
                try:
                    dec = zlib.decompress(val)
                    print(f"             -> EZRA EXPAND: {dec[:100]}")
                except:
                    print(f"             -> not zlib compressed")
            elif isinstance(val, str) and len(val) > 80:
                print(f"    {col}: TEXT({len(val)} bytes) = {val[:80]}...")
            else:
                print(f"    {col}: {repr(val)}")
        print()
except Exception as e:
    print(f"Error: {e}")

# Check for dormant neurons specifically
print("DORMANT NEURON CHECK:")
try:
    dormant_count = conn.execute("SELECT COUNT(*) FROM neurons WHERE dormant=1 OR dormant='1' OR dormant=True").fetchone()[0]
    print(f"  dormant=1: {dormant_count}")
    dormant_count2 = conn.execute("SELECT COUNT(*) FROM neurons WHERE dormant!=0").fetchone()[0]
    print(f"  dormant!=0: {dormant_count2}")
    
    # What values does dormant take?
    vals = conn.execute("SELECT DISTINCT dormant, COUNT(*) FROM neurons GROUP BY dormant").fetchall()
    print(f"  dormant value distribution: {vals}")
except Exception as e:
    print(f"  Error: {e}")

# Check the q_state and entangled columns
print("\nQ_STATE / ENTANGLED CHECK:")
try:
    qstates = conn.execute("SELECT DISTINCT q_state, COUNT(*) FROM neurons GROUP BY q_state LIMIT 10").fetchall()
    print(f"  q_state values: {qstates}")
    entangled = conn.execute("SELECT COUNT(*) FROM neurons WHERE entangled IS NOT NULL AND entangled != ''").fetchone()[0]
    print(f"  neurons with entangled partners: {entangled}")
except Exception as e:
    print(f"  Error: {e}")

# Check the 'learned' column
print("\nLEARNED COLUMN:")
try:
    learned = conn.execute("SELECT DISTINCT learned, COUNT(*) FROM neurons GROUP BY learned LIMIT 5").fetchall()
    print(f"  learned values: {learned}")
except Exception as e:
    print(f"  Error: {e}")

# Check size of directive field
print("\nDIRECTIVE SIZE DISTRIBUTION:")
try:
    rows = conn.execute("SELECT LENGTH(directive), typeof(directive) FROM neurons LIMIT 10000").fetchall()
    blob_rows = [(r[0], r[1]) for r in rows if r[1] == 'blob']
    text_rows = [(r[0], r[1]) for r in rows if r[1] == 'text']
    null_rows = [(r[0], r[1]) for r in rows if r[1] == 'null']
    print(f"  BLOBs: {len(blob_rows)}, avg={sum(r[0] for r in blob_rows)/max(1,len(blob_rows)):.1f} bytes")
    print(f"  TEXTs: {len(text_rows)}, avg={sum(r[0] for r in text_rows)/max(1,len(text_rows)):.1f} bytes")
    print(f"  NULLs: {len(null_rows)}")
    if blob_rows:
        tiny = [r[0] for r in blob_rows if 14 <= r[0] <= 25]
        print(f"  Tiny BLOBs (14-25 bytes): {len(tiny)} of {len(blob_rows)}")
except Exception as e:
    print(f"  Error: {e}")

conn.close()
