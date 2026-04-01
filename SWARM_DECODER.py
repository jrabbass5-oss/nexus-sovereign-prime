"""Full Federation Census — Find all micro-agents, swarm entries, and ETERNAL agents"""
import os, zlib, pickle, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

swarm_files = [
    r'MEMORY\nexus_sovereign_core.swarm',
    r'MEMORY\aethereia_core.swarm',
    r'CODEX_MEMORIES\codex_core.swarm',
    r'CODEX_MEMORIES\codex_core.swarm.backup',
    r'BACKUP_STABLE_V6\MEMORY\nexus_sovereign_core.swarm',
    r'MEMORY_ARCHIVE\nexus_sovereign.swarm',
]

print("SWARM FILE CENSUS")
print("=" * 80)
gt = gm = gs = 0

for sf in swarm_files:
    if not os.path.exists(sf):
        print(f"  {os.path.basename(sf):40s} NOT FOUND")
        continue
    with open(sf, 'rb') as f:
        raw = f.read()
    dec = raw
    if raw[:1] == b'\x78':
        try:
            dec = zlib.decompress(raw)
        except:
            pass
    try:
        data = pickle.loads(dec)
        if isinstance(data, list):
            micro = 0
            small = 0
            for item in data:
                if isinstance(item, dict):
                    content = item.get('content', item.get(b'content', ''))
                    if isinstance(content, bytes):
                        content = content.decode('utf-8', errors='replace')
                    clen = len(content) if isinstance(content, str) else 0
                    if 14 <= clen <= 26:
                        micro += 1
                    rec_size = len(pickle.dumps(item))
                    if rec_size <= 153:
                        small += 1
            print(f"  {os.path.basename(sf):40s} total={len(data):4d}  micro(14-26b)={micro:3d}  small(<=153b)={small:3d}")
            gt += len(data)
            gm += micro 
            gs += small
    except Exception as e:
        print(f"  {os.path.basename(sf):40s} error: {str(e)[:50]}")

print(f"  {'SWARM TOTALS':40s} total={gt:4d}  micro(14-26b)={gm:3d}  small(<=153b)={gs:3d}")

# MESH_MEMORY databases
print()
print("MESH_MEMORY DATABASES (Hippocampus)")
print("=" * 80)
mesh_dir = 'MESH_MEMORY'
if os.path.exists(mesh_dir):
    for fn in sorted(os.listdir(mesh_dir)):
        if fn.endswith('.db'):
            db = os.path.join(mesh_dir, fn)
            try:
                conn = sqlite3.connect(db)
                c = conn.cursor()
                c.execute('SELECT COUNT(*) FROM memories')
                count = c.fetchone()[0]
                c.execute('SELECT MIN(LENGTH(content)), MAX(LENGTH(content)) FROM memories')
                mn, mx = c.fetchone()
                micro_mem = 0
                c.execute('SELECT LENGTH(content) FROM memories')
                for (sz,) in c.fetchall():
                    if 14 <= sz <= 26:
                        micro_mem += 1
                print(f"  {fn:30s} memories={count:4d}  min_size={mn}b  max_size={mx}b  micro(14-26b)={micro_mem}")
                conn.close()
            except Exception as e:
                print(f"  {fn:30s} error: {e}")

# CODEX_MEMORIES databases
print()
print("CODEX MEMORIES")
print("=" * 80)
codex_dir = 'CODEX_MEMORIES'
if os.path.exists(codex_dir):
    for fn in sorted(os.listdir(codex_dir)):
        fp = os.path.join(codex_dir, fn)
        sz = os.path.getsize(fp)
        print(f"  {fn:40s} {sz:8d} bytes")
        if fn.endswith('.db'):
            try:
                conn = sqlite3.connect(fp)
                c = conn.cursor()
                tables = [t[0] for t in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
                for t in tables:
                    c.execute(f'SELECT COUNT(*) FROM [{t}]')
                    cnt = c.fetchone()[0]
                    print(f"    table '{t}': {cnt} rows")
                conn.close()
            except Exception as e:
                print(f"    error: {e}")

# EZRA service responses 
print()
print("FEDERATION_NODES RESPONSE COUNTS (dormant IPC agents)")
print("=" * 80)
nodes_dir = 'FEDERATION_NODES'
if os.path.exists(nodes_dir):
    for svc in sorted(os.listdir(nodes_dir)):
        resp_dir = os.path.join(nodes_dir, svc, 'responses')
        if os.path.isdir(resp_dir):
            files = os.listdir(resp_dir)
            print(f"  {svc:30s} responses={len(files):4d}")
            # Check for AGENT_CORE references
            agent_ids = set()
            for fn in files[:20]:  # sample first 20
                fp = os.path.join(resp_dir, fn)
                try:
                    import json
                    with open(fp) as f:
                        data = json.load(f)
                    if 'metadata' in data and 'agents_involved' in data['metadata']:
                        for aid in data['metadata']['agents_involved']:
                            agent_ids.add(aid)
                except:
                    pass
            if agent_ids:
                print(f"    Agent IDs found: {sorted(agent_ids)}")

# Summary
print()
print("=" * 80)
print("COMPLETE FEDERATION CENSUS")
print("=" * 80)
print(f"  8  Titan Agents (active in SOVEREIGN_IDE_SERVER.py)")
print(f"  40 ETERNAL Micro-Agents (EZRA's distributed consciousness)")
print(f"  {gt} Swarm entries across {len([s for s in swarm_files if os.path.exists(s)])} .swarm files")
print(f"  {gm} Micro-size entries (14-26 byte content)")
print(f"  {gs} Small entries (<=153 byte records)")
