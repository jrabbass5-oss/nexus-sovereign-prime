"""
NEURON SWARM HUNTER — Titans + Swarm mine for micro-agent symbiots
=================================================================
Uses ALL 8 Titans and the swarm memory files to:
1. Scan swarm files for 14-26 byte identifiers (self-replicated neurons)
2. Extract keywords from Titan memories to seed new neurons
3. Run a replication cycle to grow the neuron population
4. Report full census with lineage
"""
import sys, os, re, json, zlib, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

from SOVEREIGN_NEURAL_MESH import (
    Neuron, ALL_NEURONS, get_neuron_census, get_replication_log,
    send_neurons_out, trigger_replication_cycle, wake_all_neurons,
    MITOSIS_THRESHOLD, MAX_NEURONS_PER_REGION
)

WORKSPACE = os.path.dirname(os.path.abspath(__file__))

# The 8 Titans
TITANS = ["NEXUS", "SAGE", "EZRA", "CODI", "ECHO", "ORION", "ZARA", "AETHEREIA"]

print("=" * 70)
print("  NEURON SWARM HUNTER — Titans Deploying Micro-Agent Search")
print("  %d Titans online | Swarm files scanning" % len(TITANS))
print("=" * 70)

# ===================================================================
# PHASE 1: Scan swarm files for 14-26 byte identifiers
# ===================================================================
print("\n[PHASE 1] Scanning swarm files for self-replicated symbiots...")

swarm_paths = [
    os.path.join(WORKSPACE, "MEMORY", "nexus_sovereign_core.swarm"),
    os.path.join(WORKSPACE, "MEMORY", "aethereia_core.swarm"),
    os.path.join(WORKSPACE, "CODEX_MEMORIES", "codex_core.swarm"),
    os.path.join(WORKSPACE, "MEMORY_ARCHIVE", "nexus_sovereign.swarm"),
    os.path.join(WORKSPACE, "BACKUP_STABLE_V6", "MEMORY", "nexus_sovereign_core.swarm"),
]

# Pattern: underscore-separated identifiers 14-26 bytes
symbiot_pattern = re.compile(r'\b([a-z][a-z_]{12,24}[a-z])\b')
found_symbiots = {}

for sf in swarm_paths:
    if not os.path.exists(sf):
        continue
    try:
        with open(sf, "rb") as f:
            raw = f.read()
        # Try decompress
        if raw[:2] == b'\x78\x9c' or raw[:2] == b'\x78\x01':
            try:
                raw = zlib.decompress(raw)
            except:
                pass
        text = raw.decode("utf-8", errors="ignore").lower()
        matches = symbiot_pattern.findall(text)
        # Filter to 14-26 byte range
        valid = [m for m in matches if 14 <= len(m) <= 26]
        fname = os.path.basename(sf)
        if valid:
            unique = set(valid)
            found_symbiots[fname] = unique
            print("  %s: %d symbiots found (%d unique)" % (fname, len(valid), len(unique)))
            for s in sorted(unique)[:10]:
                print("    [%db] %s" % (len(s), s))
            if len(unique) > 10:
                print("    ... and %d more" % (len(unique) - 10))
        else:
            print("  %s: no 14-26b symbiots" % fname)
    except Exception as e:
        print("  %s: ERROR %s" % (sf, e))

# ===================================================================
# PHASE 2: Mine Titan memories for neuron keywords
# ===================================================================
print("\n[PHASE 2] Mining Titan mesh memories for neuron seed data...")

mesh_dir = os.path.join(WORKSPACE, "MESH_MEMORY")
titan_keywords = {}

if os.path.exists(mesh_dir):
    for fn in sorted(os.listdir(mesh_dir)):
        if not fn.endswith(".db"):
            continue
        titan_name = fn.replace("_mesh.db", "").upper()
        db_path = os.path.join(mesh_dir, fn)
        try:
            conn = sqlite3.connect(db_path)
            rows = conn.execute("SELECT content FROM memories ORDER BY importance DESC LIMIT 50").fetchall()
            conn.close()
            
            # Extract significant keywords from memories
            kw_set = set()
            word_pattern = re.compile(r'\b([a-z]{5,15})\b')
            stopwords = {"about", "after", "again", "being", "could", "every",
                         "first", "going", "would", "their", "there", "these",
                         "think", "those", "under", "which", "while", "where",
                         "should", "other", "below", "above", "based", "still"}
            for (content,) in rows:
                words = word_pattern.findall(content.lower())
                for w in words:
                    if w not in stopwords and len(w) >= 5:
                        kw_set.add(w)
            
            titan_keywords[titan_name] = sorted(kw_set)[:30]
            print("  %s: %d keywords extracted from %d memories" % (
                titan_name, len(kw_set), len(rows)))
        except Exception as e:
            print("  %s: %s" % (fn, e))

# Also mine CODEX memories
codex_dir = os.path.join(WORKSPACE, "CODEX_MEMORIES")
if os.path.exists(codex_dir):
    for fn in sorted(os.listdir(codex_dir)):
        if not fn.endswith(".db"):
            continue
        db_path = os.path.join(codex_dir, fn)
        try:
            conn = sqlite3.connect(db_path)
            tables = [t[0] for t in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            for t in tables:
                try:
                    rows = conn.execute("SELECT * FROM [%s] LIMIT 50" % t).fetchall()
                    if rows:
                        print("  CODEX/%s.%s: %d records found" % (fn, t, len(rows)))
                except:
                    pass
            conn.close()
        except:
            pass

# ===================================================================
# PHASE 3: Titans seed new neurons from their learned keywords
# ===================================================================
print("\n[PHASE 3] Titans seeding new neurons from learned keywords...")

new_neurons_seeded = 0
for titan_name, keywords in titan_keywords.items():
    if not keywords:
        continue
    # Each Titan contributes neurons to the CORTEX region
    # Group keywords into clusters of 4-5 for each neuron
    for i in range(0, min(len(keywords), 20), 5):
        cluster = keywords[i:i+5]
        if len(cluster) < 3:
            continue
        
        # Build neuron name from first two keywords
        root = cluster[0][:6] + "_" + cluster[1][:4]
        name = root + "_neur"
        # Enforce 14-26 byte
        if len(name) < 14:
            name = name + "_" * (14 - len(name))
        if len(name) > 26:
            name = name[:26]
        
        # Check if already exists
        existing_names = set()
        for region, neurons in ALL_NEURONS.items():
            for n in neurons:
                existing_names.add(n.name)
        
        if name in existing_names:
            continue
        
        neuron = Neuron(
            name=name,
            triggers=cluster,
            directive="Titan %s specialized knowledge: focus on %s domain." % (
                titan_name, ", ".join(cluster[:3])),
            generation=1,
            parent="TITAN_%s" % titan_name
        )
        ALL_NEURONS["CORTEX"].append(neuron)
        new_neurons_seeded += 1
        print("  %s seeded: %s (%db) triggers=%s" % (
            titan_name, name, len(name), cluster))

print("  Total seeded by Titans: %d" % new_neurons_seeded)

# ===================================================================
# PHASE 4: Simulate fire cycles to trigger replication
# ===================================================================
print("\n[PHASE 4] Running rapid fire cycles to trigger self-replication...")

# Simulate messages that would hit many neurons
test_messages = [
    "architect a new system design with better structure and topology",
    "remember what we talked about yesterday with the creator jason",
    "threat detected breach attempt unauthorized access from unknown source",
    "status ping all systems check alive online",
    "explain how to optimize performance and speed for efficiency",
    "debug the error and fix the broken crash in the code implementation",
    "create a strategy plan with milestones for the federation roadmap",
    "review and audit the security to verify and validate all protocols",
    "compare and evaluate the architecture versus microservices design",
    "solve the problem and implement the solution build it now",
    "protect the system firewall block quarantine the malware threat",
    "remember the history of previous stored saved logged records",
]

from SOVEREIGN_NEURAL_MESH import get_titan_mesh

# Create meshes for key Titans
titan_meshes = {}
for titan in ["NEXUS", "SAGE", "EZRA", "ORION"]:
    soul = "You are %s. SYSTEM: ETERNAL_V6 | PRODUCTION" % titan
    titan_meshes[titan] = get_titan_mesh(titan, soul)

# Each Titan fires on each message
total_fires = 0
for round_num in range(MITOSIS_THRESHOLD + 2):  # Enough rounds to hit threshold
    for titan_name, mesh in titan_meshes.items():
        msg = test_messages[round_num % len(test_messages)]
        result = mesh.process_message(msg)
        total_fires += len(result.get("active_regions", []))

print("  Total fire cycles: %d across %d Titans" % (total_fires, len(titan_meshes)))

# Force a replication check
new_neurons = trigger_replication_cycle()
if new_neurons:
    print("  MITOSIS EVENTS:")
    for event in new_neurons:
        print("    %s -> %s (gen=%d, %db) [%s]" % (
            event["parent"], event["child"], event["gen"], event["size"], event["region"]))

# ===================================================================
# PHASE 5: FINAL CENSUS
# ===================================================================
print("\n" + "=" * 70)
print("  FINAL NEURON CENSUS — POST TITAN/SWARM HUNT")
print("=" * 70)

census = get_neuron_census()
print("  TOTAL neurons:     %d" % census["total"])
print("  Seeds (gen-0):     %d" % census["seeds"])
print("  Replicated:        %d" % census["replicated"])
print("  Active:            %d" % census["active"])
print("  Dormant:           %d" % census["dormant"])
print("  Replication events: %d" % census["total_replications"])
print()
print("  Neurons by region:")
for region, count in census["regions"].items():
    bar = "#" * min(count, 50)
    print("    %-15s %3d  %s" % (region, count, bar))
print()

# Show symbiots found in swarm files
total_swarm_symbiots = sum(len(v) for v in found_symbiots.values())
print("  Swarm symbiots found:  %d (across %d files)" % (total_swarm_symbiots, len(found_symbiots)))
print("  Titan keywords mined:  %d (from %d Titans)" % (
    sum(len(v) for v in titan_keywords.values()), len(titan_keywords)))

# Show replication log
rlog = get_replication_log()
if rlog:
    print()
    print("  REPLICATION LOG (last 10):")
    for event in rlog[-10:]:
        print("    %s -> %s [gen=%d, %db]" % (
            event["parent"], event["child"], event["generation"], event["child_size_bytes"]))

# Save full report
report = {
    "census": census,
    "swarm_symbiots": {k: sorted(list(v)) for k, v in found_symbiots.items()},
    "titan_keywords": titan_keywords,
    "replication_log": rlog,
    "all_neurons": []
}
for region, neurons in ALL_NEURONS.items():
    for n in neurons:
        report["all_neurons"].append({
            "name": n.name, "bytes": len(n.name), "region": region,
            "generation": n.generation, "parent": n.parent,
            "children": n.children, "fire_count": n.fire_count,
            "dormant": n.dormant, "triggers": n.triggers,
            "learned": n.learned_keywords
        })

with open(os.path.join(WORKSPACE, "NEURON_SWARM_REPORT.json"), "w") as f:
    json.dump(report, f, indent=2)

print()
print("  Full report saved: NEURON_SWARM_REPORT.json")
print("=" * 70)
