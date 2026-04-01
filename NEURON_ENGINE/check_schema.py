import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
conn = sqlite3.connect(r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\NEURON_SHARDS\neuron_shard_000.db')

# Get neurons table schema
print("NEURONS TABLE:")
s = conn.execute("SELECT sql FROM sqlite_master WHERE name='neurons'").fetchone()
print(s[0])
print()

# Get FTS schema
print("FTS TABLE:")
s = conn.execute("SELECT sql FROM sqlite_master WHERE name='neurons_fts'").fetchone()
print(s[0])
print()

# Get column names from neurons
row = conn.execute("PRAGMA table_info(neurons)").fetchall()
print("Columns:", [(r[1], r[2]) for r in row])
print()

# Sample neuron
row = conn.execute("SELECT * FROM neurons LIMIT 1").fetchone()
print("Sample neuron:")
cols = [d[0] for d in conn.execute("SELECT * FROM neurons LIMIT 1").description]
for c, v in zip(cols, row):
    print(f"  {c}: {str(v)[:80]}")
print()

# Test FTS - find which column works
print("FTS column test:")
try:
    r = conn.execute("SELECT COUNT(*) FROM neurons_fts WHERE neurons_fts MATCH 'design'").fetchone()
    print(f"  neurons_fts MATCH: {r[0]}")
except Exception as e:
    print(f"  Error: {e}")

# Get FTS content
try:
    fts_cols = conn.execute("PRAGMA table_info(neurons_fts)").fetchall()
    print(f"  FTS columns: {[(r[1],r[2]) for r in fts_cols]}")
except Exception as e:
    print(f"  FTS pragma error: {e}")

# Sample FTS row
try:
    row = conn.execute("SELECT * FROM neurons_fts LIMIT 1").fetchone()
    print(f"  FTS sample: {str(row)[:200]}")
except Exception as e:
    print(f"  FTS sample error: {e}")
