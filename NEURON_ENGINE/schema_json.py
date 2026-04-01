import sqlite3, sys, json
conn = sqlite3.connect(r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\NEURON_SHARDS\neuron_shard_000.db')

result = {}

# Column info
cols = conn.execute("PRAGMA table_info(neurons)").fetchall()
result['neuron_columns'] = [r[1] for r in cols]

# FTS columns  
try:
    fts_info = conn.execute("SELECT sql FROM sqlite_master WHERE name='neurons_fts'").fetchone()
    result['fts_sql'] = fts_info[0] if fts_info else 'NONE'
except:
    result['fts_sql'] = 'ERROR'

# Sample neuron - just get key fields
row = conn.execute("SELECT id, name, region, triggers, directive, fire_count FROM neurons LIMIT 1").fetchone()
result['sample'] = {
    'id': row[0], 'name': row[1][:40], 'region': row[2],
    'triggers': row[3][:60], 'directive': (row[4] or '')[:60], 'fire_count': row[5]
}

# Count
result['total_neurons'] = conn.execute("SELECT COUNT(*) FROM neurons").fetchone()[0]

# FTS match test
try:
    r = conn.execute("SELECT COUNT(*) FROM neurons_fts WHERE neurons_fts MATCH 'design'").fetchone()
    result['fts_match_design'] = r[0]
except Exception as e:
    result['fts_match_design'] = str(e)

with open(r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\NEURON_ENGINE\schema.json', 'w') as f:
    json.dump(result, f, indent=2)

print("DONE")
