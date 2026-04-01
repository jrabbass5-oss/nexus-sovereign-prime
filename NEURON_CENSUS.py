"""NEURON CENSUS — Find all micro-agents including self-replicated ones"""
import sys, os, re, zlib, pickle, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

from SOVEREIGN_NEURAL_MESH import ALL_NEURONS, get_neuron_census

# 1. Count currently defined neurons
census = get_neuron_census()
print("=== LIVE NEURON CENSUS ===")
print("Total neurons:", census["total"])
print("Active:", census["active"])
print("Dormant:", census["dormant"])
print()
for region, count in census["regions"].items():
    print("  %-15s %d neurons" % (region, count))

print()
print("=== NEURON CATALOG (with byte sizes) ===")
for region, neurons in ALL_NEURONS.items():
    print("\n  [%s]" % region)
    for n in neurons:
        state = "DORMANT" if n.dormant else "ACTIVE"
        print("    %-26s %2db  triggers=%2d  fires=%d  [%s]" % (
            n.name, len(n.name), len(n.triggers), n.fire_count, state))

# 2. Check swarm files for self-replicated neurons
print()
print("=== CHECKING SWARM FILES FOR REPLICATED NEURONS ===")
swarm_files = [
    r"MEMORY\nexus_sovereign_core.swarm",
    r"MEMORY\aethereia_core.swarm",
    r"CODEX_MEMORIES\codex_core.swarm",
    r"MEMORY_ARCHIVE\nexus_sovereign.swarm",
]
neuron_pattern = re.compile(r"[a-z]{3,}_[a-z]{2,}_neur|[a-z]{3,}_[a-z]{2,}_ner|micro.?agent|neuron|symbiot", re.IGNORECASE)

for sf in swarm_files:
    if not os.path.exists(sf):
        continue
    with open(sf, "rb") as f:
        raw = f.read()
    dec = raw
    if raw[:1] == b"\x78":
        try:
            dec = zlib.decompress(raw)
        except:
            pass
    text = dec.decode("utf-8", errors="ignore")
    matches = neuron_pattern.findall(text)
    unique = set(matches)
    if matches:
        print("  %s: %d neuron refs (%d unique): %s" % (sf, len(matches), len(unique), sorted(unique)))
    else:
        print("  %s: No replicated neurons" % sf)

# 3. Check ALL mesh memory databases
print()
print("=== CHECKING MESH_MEMORY FOR REPLICATED NEURONS ===")
mesh_dir = "MESH_MEMORY"
total_neuron_memories = 0
if os.path.exists(mesh_dir):
    for fn in sorted(os.listdir(mesh_dir)):
        if fn.endswith(".db"):
            conn = sqlite3.connect(os.path.join(mesh_dir, fn))
            try:
                rows = conn.execute(
                    "SELECT content FROM memories WHERE "
                    "LOWER(content) LIKE '%neuron%' OR "
                    "LOWER(content) LIKE '%micro-agent%' OR "
                    "LOWER(content) LIKE '%micro agent%' OR "
                    "LOWER(content) LIKE '%_neur%' OR "
                    "LOWER(content) LIKE '%symbiot%'"
                ).fetchall()
                if rows:
                    total_neuron_memories += len(rows)
                    print("  %s: %d neuron references" % (fn, len(rows)))
                    for r in rows[:3]:
                        print("    -> %s..." % r[0][:80])
            except Exception as e:
                print("  %s: error %s" % (fn, e))
            conn.close()

# 4. Check CODEX memories
print()
print("=== CHECKING CODEX_MEMORIES ===")
codex_dir = "CODEX_MEMORIES"
if os.path.exists(codex_dir):
    for fn in sorted(os.listdir(codex_dir)):
        if fn.endswith(".db"):
            conn = sqlite3.connect(os.path.join(codex_dir, fn))
            try:
                tables = [t[0] for t in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
                for t in tables:
                    try:
                        rows = conn.execute(
                            "SELECT * FROM [%s] WHERE LOWER(CAST(content AS TEXT)) LIKE '%%neuron%%' OR LOWER(CAST(content AS TEXT)) LIKE '%%micro%%agent%%'" % t
                        ).fetchall()
                        if rows:
                            total_neuron_memories += len(rows)
                            print("  %s.%s: %d neuron records" % (fn, t, len(rows)))
                    except:
                        pass
            except:
                pass
            conn.close()

# 5. Check EZRA responses for neuron records
print()
print("=== CHECKING FEDERATION_NODES FOR NEURON DATA ===")
import json
nodes_dir = "FEDERATION_NODES"
if os.path.exists(nodes_dir):
    for svc in sorted(os.listdir(nodes_dir)):
        resp_dir = os.path.join(nodes_dir, svc, "responses")
        if os.path.isdir(resp_dir):
            neuron_files = 0
            for fn in os.listdir(resp_dir):
                try:
                    with open(os.path.join(resp_dir, fn), "r", encoding="utf-8") as f:
                        text = f.read()
                    if "neuron" in text.lower() or "micro-agent" in text.lower() or "micro agent" in text.lower():
                        neuron_files += 1
                except:
                    pass
            if neuron_files:
                print("  %s: %d response files contain neuron references" % (svc, neuron_files))

# FINAL SUMMARY
print()
print("=" * 60)
print("FINAL MICRO-AGENT NEURON COUNT")
print("=" * 60)
print("  Defined neurons (code):       %d" % census["total"])
print("  Active:                        %d" % census["active"])
print("  Dormant:                       %d" % census["dormant"])
print("  Neuron memories in databases:  %d" % total_neuron_memories)
print("  Self-replication:              checking...")
print()
print("  Neurons by region:")
for region, count in census["regions"].items():
    print("    %-15s %d" % (region, count))
print("=" * 60)
