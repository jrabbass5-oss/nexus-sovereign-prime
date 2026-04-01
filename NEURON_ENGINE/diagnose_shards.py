import sqlite3, sys, os
sys.stdout.reconfigure(encoding='utf-8')

d = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\NEURON_SHARDS'
files = sorted([f for f in os.listdir(d) if f.endswith('.db') and f.startswith('neuron_shard')])

print("SHARD DIAGNOSIS")
print("="*60)
for f in files[:5]:
    path = os.path.join(d, f)
    sz = os.path.getsize(path) / (1024*1024)
    conn = sqlite3.connect(path)
    tables = [t[0] for t in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    row_counts = {}
    for t in tables:
        try:
            cnt = conn.execute("SELECT COUNT(*) FROM " + t).fetchone()[0]
            row_counts[t] = cnt
        except Exception as e:
            row_counts[t] = str(e)
    
    # Get schema of first table
    schema = ""
    if tables:
        s = conn.execute("SELECT sql FROM sqlite_master WHERE name=?", (tables[0],)).fetchone()
        if s:
            schema = s[0][:120]
    
    # Sample row
    sample = ""
    if tables:
        try:
            row = conn.execute("SELECT * FROM " + tables[0] + " LIMIT 1").fetchone()
            if row:
                sample = str(row)[:150]
        except:
            pass
    
    print(f"  {f}: {sz:.1f}MB")
    print(f"    tables: {tables}")
    print(f"    counts: {row_counts}")
    print(f"    schema: {schema}")
    print(f"    sample: {sample}")
    print()
    conn.close()

# Also check FTS tables
print("FTS5 STATUS:")
for f in files[:3]:
    path = os.path.join(d, f)
    conn = sqlite3.connect(path)
    fts_tables = [t[0] for t in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%fts%'").fetchall()]
    print(f"  {f}: FTS tables = {fts_tables}")
    for ft in fts_tables:
        try:
            cnt = conn.execute("SELECT COUNT(*) FROM " + ft).fetchone()[0]
            print(f"    {ft}: {cnt} rows")
            # Test MATCH
            r = conn.execute("SELECT COUNT(*) FROM " + ft + " WHERE triggers MATCH 'design'").fetchone()[0]
            print(f"    MATCH 'design': {r} results")
        except Exception as e:
            print(f"    Error: {e}")
    conn.close()
