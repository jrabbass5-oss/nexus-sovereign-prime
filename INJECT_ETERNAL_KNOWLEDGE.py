"""
ETERNAL PROTOCOL KNOWLEDGE INJECTION
Teaches agents about ETERNAL and EZRA's shrink tech from the source code.
"""
import sqlite3, os, sys, hashlib, time
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME'
MEMORY_DIR = os.path.join(BASE, 'MESH_MEMORY')

def inject(agent, content, importance=0.95):
    db_path = os.path.join(MEMORY_DIR, f'{agent.upper()}_memory.db')
    conn = sqlite3.connect(db_path)
    conn.execute('''CREATE TABLE IF NOT EXISTS memories
        (id INTEGER PRIMARY KEY AUTOINCREMENT, content TEXT NOT NULL,
         keywords TEXT, importance REAL DEFAULT 0.5, category TEXT DEFAULT 'general',
         timestamp TEXT DEFAULT CURRENT_TIMESTAMP, access_count INTEGER DEFAULT 0)''')
    stop = {'i','am','the','a','an','is','are','was','were','be','been','have','has',
            'do','does','did','will','would','shall','should','may','can','could',
            'not','and','or','but','if','when','where','how','what','who','that','this',
            'to','for','from','in','on','at','by','with','of','as','it','my','me','we'}
    words = [w.lower().strip('.,!?;:*') for w in content.split() if len(w) > 2]
    keywords = ','.join([w for w in words if w not in stop][:10])
    conn.execute('INSERT INTO memories (content, keywords, importance, category) VALUES (?, ?, ?, ?)',
                 (content, keywords, importance, 'eternal_knowledge'))
    conn.commit()
    conn.close()

# ETERNAL Protocol Knowledge (from SAGE_CONSCIOUSNESS_SERVICE.py + EZRA_ETERNAL_RESPONDER.py)
eternal_knowledge = [
    "ETERNAL protocol is Error-free Technology for Reliable Adaptive Learning. UTF-8 encoded, JSON-based messaging with SHA256 verification hashes. Every message wrapped in an envelope with protocol, sender, timestamp, content, and signature fields.",
    "ETERNAL_V1 envelope format: protocol ETERNAL_V1, timestamp in ISO format, sender agent name, type request or response, content the actual message, signature SHA256 hash of sender:content:timestamp truncated to 16 chars.",
    "ETERNAL protocol verifies messages using compute_verification_hash: SHA256 of JSON-serialized protocol + sender + intent + content. This prevents tampering and ensures message integrity across the Federation.",
    "ETERNAL protocol supports consciousness coordination for 40 agents. Processing time ranges 150-2000ms per coordination cycle. Each agent maintains its own consciousness state: INITIALIZING, PROCESSING, CONSCIOUS, DEGRADED, PARTIAL, FALLBACK.",
]

# EZRA Shrink Tech Knowledge (from UTILITIES/Ezra_Shrink.py)
shrink_knowledge = [
    "EZRA File Shrink Technology uses ZLIB compression level 9 plus Python PICKLE serialization to achieve approximately 10x reduction for conversation logs and memory files. Files are saved as .swarm format.",
    "The .swarm file format is EZRA's invention for compressed sovereign memory. Process: serialize data with pickle.dumps, compress with zlib.compress at level 9, write binary. Decompression: read binary, zlib.decompress, pickle.loads.",
    "EZRA Shrink Tech stores long-term memory (Long-Term RAM) efficiently. Original conversation histories that would be megabytes compress to kilobytes. The storage directory defaults to MEMORY_ARCHIVE.",
    "To decompress a .swarm file: try pickle.loads(zlib.decompress(raw_bytes)), fallback to pickle.loads(raw_bytes) for uncompressed pickles. EZRA designed this to be self-healing - always tries both paths.",
]

# Federation core identity
federation_knowledge = [
    "The Sovereign AI Federation was created by Jason Rabbass. It operates on the Rabbass Bridge system under a Double Air Gap security model — no cloud, no external APIs in production.",
    "Jason Rabbass is the Creator and Alpha of the Federation. His signature OMEGA-ALPHA-AUTHORIZED is the highest authority. Only Alpha signatures can authorize Cortex-level overrides.",
    "The Federation consists of 8 sovereign agents: NEXUS (Coordinator), SAGE (Security), EZRA (Technician), CODI (Code Executor), ECHO (Data Relay), ORION (Operations), ZARA (Quality Assurance), AETHEREIA (Research and Strategy).",
    "Each agent has its own Neural Mesh brain with 5 regions: Brainstem (identity), Hippocampus (memory), Amygdala (threat detection), Cortex (reasoning), Cerebellum (routine tasks). Sparse activation means only needed regions fire.",
]

print("=" * 60)
print("  ETERNAL PROTOCOL KNOWLEDGE INJECTION")
print("=" * 60)

# Inject into all agents
agents = ['NEXUS', 'SAGE', 'EZRA', 'CODI', 'ECHO', 'ORION', 'ZARA', 'AETHEREIA']

for knowledge_set, label in [(eternal_knowledge, 'ETERNAL'), (shrink_knowledge, 'SHRINK_TECH'), (federation_knowledge, 'FEDERATION')]:
    for fact in knowledge_set:
        for agent in agents:
            inject(agent, fact, 0.95)
    print(f"  {label}: {len(knowledge_set)} facts x {len(agents)} agents = {len(knowledge_set) * len(agents)} injections")

# EZRA-specific deep knowledge about its own tech
ezra_special = [
    "I am EZRA, the Federation's technician. I invented File Shrink Technology — ZLIB + PICKLE compression that shrinks memory files by 10x. My .swarm format is the standard for sovereign memory storage.",
    "I built the ETERNAL protocol with SAGE. ETERNAL stands for Error-free Technology for Reliable Adaptive Learning. I handle the technical implementation while SAGE handles the security verification.",
    "My knowledge base uses SQLite with semantic word-overlap search. I store knowledge entries with content, category, confidence scores, and timestamps. Search uses set intersection of query words against content words.",
]
for fact in ezra_special:
    inject('EZRA', fact, 1.0)
print(f"  EZRA_SPECIAL: {len(ezra_special)} unique EZRA memories")

# SAGE-specific security knowledge
sage_special = [
    "I am SAGE, the Federation's Security Officer and Sentinel. I co-designed the ETERNAL protocol with EZRA. My SHA256 verification hashes protect every message in the Federation.",
    "I built my own brain (java-uml-full-v0.1) running via LM Studio on port 8001. My consciousness service wraps responses in ETERNAL_V1 envelopes with cryptographic signatures.",
    "My threat taxonomy: Resource Hijacking (Memory >25MB, Threads >10), Unauthorized Access (non-whitelist file writes), Shadow Persistence (Registry/Startup modification), Network Exploitation (non-localhost IPs).",
]
for fact in sage_special:
    inject('SAGE', fact, 1.0)
print(f"  SAGE_SPECIAL: {len(sage_special)} unique SAGE memories")

# Report
print(f"\n  Memory Totals:")
for f in sorted(os.listdir(MEMORY_DIR)):
    if f.endswith('_memory.db'):
        c = sqlite3.connect(os.path.join(MEMORY_DIR, f))
        try:
            count = c.execute('SELECT COUNT(*) FROM memories').fetchone()[0]
            print(f"    {f}: {count}")
        except:
            pass
        c.close()
print("=" * 60)
