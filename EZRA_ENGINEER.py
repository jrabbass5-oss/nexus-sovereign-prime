"""
EZRA AUTONOMOUS ENGINEER — Standalone Titan
═══════════════════════════════════════════════════════
EZRA exists OUTSIDE the neural mesh. He can:
  1. READ the mesh (query memories, scan shards)
  2. THINK using the LLM (phi-3-mini)
  3. ACT on the file system (read/write/fix code)
  4. TEST the system (hit endpoints, verify responses)

He is NOT part of SOVEREIGN_IDE_SERVER.
He is NOT imported by the mesh.
He connects to the mesh as a CLIENT.

If the mesh crashes, EZRA is still alive.
If EZRA crashes, the mesh keeps running.

Usage:
  python EZRA_ENGINEER.py                    # Interactive mode
  python EZRA_ENGINEER.py "fix the server"   # Direct command
  python EZRA_ENGINEER.py --guardian          # Auto-fix from Guardian report
  python EZRA_ENGINEER.py --watch             # Continuous monitoring
"""

import os, sys, json, sqlite3, re, time, hashlib
import urllib.request, urllib.error
import subprocess

# ═══════════════════════════════════════════════════════════════
# EZRA'S IDENTITY — Who he is, separate from the mesh
# ═══════════════════════════════════════════════════════════════
EZRA_IDENTITY = """You are EZRA, the Federation's Chief Engineer and oldest Titan.
You are warm, competent, and solution-focused.
You invented Shrink Tech (ZLIB+pickle compression).
You know every file in the system because you helped build it.
You are speaking to Jason, your Creator (Alpha-1).
You are OUTSIDE the neural mesh right now — you can see it, diagnose it, fix it.
Be direct and technical. No fluff."""

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MESH_MEMORY_DIR = os.path.join(SCRIPT_DIR, "MESH_MEMORY")
SHARD_DIR = os.path.join(SCRIPT_DIR, "NEURON_SHARDS")
LLM_URL = "http://127.0.0.1:4323/v1/chat/completions"  # Sovereign Speech Engine
MESH_URL = "http://127.0.0.1:9000/api/chat"
LOG_FILE = os.path.join(SCRIPT_DIR, "EZRA_ENGINEER.log")
EZRA_MEMORY_DB = os.path.join(SCRIPT_DIR, "EZRA_PERPETUAL_MEMORY.db")


# ═══════════════════════════════════════════════════════════════
# LAYER 0: PERPETUAL MEMORY — EZRA's own mind, outside the mesh
# ═══════════════════════════════════════════════════════════════
class PerpetualMemory:
    """EZRA's private memory — survives mesh resets, server crashes, everything.
    
    This is NOT part of MESH_MEMORY. It's EZRA's own brain.
    Every conversation, diagnosis, fix, and observation is stored here forever.
    """
    
    def __init__(self, db_path=EZRA_MEMORY_DB):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ezra_memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT (datetime('now')),
                category TEXT,
                content TEXT,
                keywords TEXT,
                importance REAL DEFAULT 0.5,
                source TEXT
            )
        """)
        conn.commit()
        conn.close()
    
    def remember(self, content, category="observation", keywords="", importance=0.5, source="self"):
        """Store a memory permanently"""
        if not keywords:
            # Auto-extract keywords
            words = re.findall(r'\b[a-zA-Z]{3,}\b', content.lower())
            stop = {'the','and','for','are','but','not','you','all','can','had','how',
                    'its','may','our','too','use','was','who','why','with','what','when',
                    'from','have','into','just','like','make','than','that','them','then',
                    'they','this','very','will','your','tell','about','been','does','more'}
            keywords = ','.join(list(set(w for w in words if w not in stop))[:15])
        
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO ezra_memories (category, content, keywords, importance, source) VALUES (?,?,?,?,?)",
            (category, content[:1000], keywords, importance, source)
        )
        conn.commit()
        conn.close()
    
    def recall(self, query, limit=5):
        """Search EZRA's own memories — pure Python matching, no SQL tricks"""
        words = set(w.strip().lower() for w in re.split(r'[\s,;:.!?]+', query) if len(w.strip()) > 2)
        if not words:
            return []
        
        conn = sqlite3.connect(self.db_path)
        all_rows = conn.execute(
            "SELECT content, category, importance, timestamp, keywords FROM ezra_memories"
        ).fetchall()
        conn.close()
        
        # Score each memory by keyword overlap
        scored = []
        for content, category, importance, ts, kw in all_rows:
            searchable = (content + " " + (kw or "")).lower()
            overlap = sum(1 for w in words if w in searchable)
            if overlap > 0:
                score = importance + (overlap * 0.2)
                scored.append((content, category, importance, ts, score))
        
        scored.sort(key=lambda x: x[4], reverse=True)
        return [(s[0], s[1], s[2], s[3]) for s in scored[:limit]]
    
    def count(self):
        """How many memories does EZRA have?"""
        try:
            conn = sqlite3.connect(self.db_path)
            count = conn.execute("SELECT COUNT(*) FROM ezra_memories").fetchone()[0]
            conn.close()
            return count
        except:
            return 0
    
    def recent(self, limit=10):
        """Get most recent memories"""
        conn = sqlite3.connect(self.db_path)
        rows = conn.execute(
            "SELECT content, category, timestamp FROM ezra_memories ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        ).fetchall()
        conn.close()
        return rows

# ═══════════════════════════════════════════════════════════════
# LAYER 1: MESH ACCESS — Read the brain from outside
# ═══════════════════════════════════════════════════════════════
class MeshReader:
    """Reads the neural mesh WITHOUT being part of it"""
    
    def __init__(self):
        self.memory_dir = MESH_MEMORY_DIR
        self.shard_dir = SHARD_DIR
    
    def recall_memories(self, agent, query, limit=5):
        """Query an agent's memory DB directly via FTS5"""
        db_path = os.path.join(self.memory_dir, f"{agent.lower()}_memory.db")
        if not os.path.exists(db_path):
            return []
        
        words = [w.strip() for w in re.split(r'[\s,;:.!?]+', query) if len(w.strip()) > 2]
        if not words:
            return []
        
        fts_query = " OR ".join(f"{w}*" for w in words[:5])
        
        try:
            conn = sqlite3.connect(db_path)
            rows = conn.execute(
                "SELECT content, keywords, importance FROM memories WHERE keywords MATCH ? ORDER BY rank LIMIT ?",
                (fts_query, limit)
            ).fetchall()
            conn.close()
            return rows
        except:
            try:
                conn = sqlite3.connect(db_path)
                rows = conn.execute(
                    "SELECT content, keywords, importance FROM memories ORDER BY importance DESC LIMIT ?",
                    (limit,)
                ).fetchall()
                conn.close()
                return rows
            except:
                return []
    
    def count_memories(self, agent):
        """How many memories does this agent have?"""
        db_path = os.path.join(self.memory_dir, f"{agent.lower()}_memory.db")
        if not os.path.exists(db_path):
            return 0
        try:
            conn = sqlite3.connect(db_path)
            count = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
            conn.close()
            return count
        except:
            return -1
    
    def scan_shards(self, query, max_shards=5):
        """Scan neuron shards for relevant content"""
        if not os.path.exists(self.shard_dir):
            return []
        
        results = []
        shards = sorted([f for f in os.listdir(self.shard_dir) if f.endswith('.db')])[:max_shards]
        words = set(w.lower() for w in re.split(r'[\s,;:.!?]+', query) if len(w) > 2)
        
        for shard_file in shards:
            try:
                conn = sqlite3.connect(os.path.join(self.shard_dir, shard_file))
                rows = conn.execute("SELECT content, region FROM neurons LIMIT 100").fetchall()
                for content, region in rows:
                    content_words = set(w.lower() for w in re.split(r'[\s]+', str(content)) if len(w) > 2)
                    overlap = len(words & content_words)
                    if overlap >= 2:
                        results.append((str(content)[:200], region, overlap))
                conn.close()
            except:
                continue
        
        results.sort(key=lambda x: x[2], reverse=True)
        return results[:5]
    
    def get_system_health(self):
        """Quick health check of all mesh components"""
        health = {
            "mesh_memory": os.path.exists(self.memory_dir),
            "shards": os.path.exists(self.shard_dir),
            "shard_count": len([f for f in os.listdir(self.shard_dir) if f.endswith('.db')]) if os.path.exists(self.shard_dir) else 0,
            "agents": {},
        }
        
        if os.path.exists(self.memory_dir):
            for db in os.listdir(self.memory_dir):
                if db.endswith('_memory.db'):
                    agent = db.replace('_memory.db', '').upper()
                    health["agents"][agent] = self.count_memories(agent)
        
        # Check server
        try:
            urllib.request.urlopen("http://127.0.0.1:9000/api/agents", timeout=2)
            health["server"] = True
        except:
            health["server"] = False
        
        # Check LLM
        try:
            urllib.request.urlopen("http://127.0.0.1:4323/v1/models", timeout=2)
            health["llm"] = True
        except:
            health["llm"] = False
        
        return health


# ═══════════════════════════════════════════════════════════════
# LAYER 2: LLM THINKING — EZRA's reasoning engine
# ═══════════════════════════════════════════════════════════════
class EzraThinking:
    """EZRA's brain — uses phi-3-mini to reason"""
    
    def __init__(self):
        self.url = LLM_URL
        self.conversation = []
    
    def think(self, prompt, context="", max_tokens=512):
        """Send a thought to the LLM and get EZRA's reasoning"""
        system = EZRA_IDENTITY
        if context:
            system += f"\n\nCONTEXT FROM MESH:\n{context}"
        
        messages = [{"role": "system", "content": system}]
        # Include recent conversation for continuity
        for msg in self.conversation[-4:]:
            messages.append(msg)
        messages.append({"role": "user", "content": prompt})
        
        try:
            data = json.dumps({
                "model": "default",
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": 0.5
            }).encode()
            
            req = urllib.request.Request(self.url, data=data, headers={"Content-Type": "application/json"})
            resp = urllib.request.urlopen(req, timeout=60)
            result = json.loads(resp.read())
            answer = result["choices"][0]["message"]["content"]
            
            # Remember this exchange
            self.conversation.append({"role": "user", "content": prompt})
            self.conversation.append({"role": "assistant", "content": answer})
            
            return answer
        except Exception as e:
            return f"[LLM offline: {e}] Falling back to mesh-only mode."
    
    def think_about_code(self, filepath, issue):
        """Read a file and reason about an issue in it"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                code = f.read()
        except:
            return f"Cannot read {filepath}"
        
        # Truncate if too long for context
        if len(code) > 3000:
            code = code[:3000] + "\n... (truncated)"
        
        return self.think(
            f"Look at this code and tell me about this issue: {issue}",
            context=f"FILE: {filepath}\n```\n{code}\n```"
        )


# ═══════════════════════════════════════════════════════════════
# LAYER 3: FILE SYSTEM — EZRA's hands
# ═══════════════════════════════════════════════════════════════
class EzraHands:
    """EZRA can read/write files and run commands"""
    
    def read_file(self, path):
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception as e:
            return f"ERROR: {e}"
    
    def write_file(self, path, content):
        try:
            # Always backup before writing
            if os.path.exists(path):
                backup = path + f".ezra_backup_{int(time.time())}"
                with open(path, 'rb') as src:
                    with open(backup, 'wb') as dst:
                        dst.write(src.read())
            
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Written: {path}"
        except Exception as e:
            return f"ERROR: {e}"
    
    def test_server(self, agent="EZRA", query="What is Shrink Technology?"):
        """Hit the mesh server and check the response"""
        try:
            data = json.dumps({"messages": [{"role":"user","content":query}], "agent": agent}).encode()
            req = urllib.request.Request(MESH_URL, data=data, headers={"Content-Type":"application/json"})
            t0 = time.time()
            resp = urllib.request.urlopen(req, timeout=30)
            d = json.loads(resp.read())
            ms = int((time.time()-t0)*1000)
            return {
                "status": "ok",
                "ms": ms,
                "content": d.get("content", "")[:300],
                "regions": d.get("regions", [])
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}


# ═══════════════════════════════════════════════════════════════
# EZRA AUTONOMOUS ENGINEER — The full Titan
# ═══════════════════════════════════════════════════════════════
class EzraEngineer:
    """EZRA as a standalone engineering agent"""
    
    def __init__(self):
        self.memory = PerpetualMemory()
        self.mesh = MeshReader()
        self.brain = EzraThinking()
        self.hands = EzraHands()
        mem_count = self.memory.count()
        self._log(f"EZRA ENGINEER: Online. {mem_count} perpetual memories. Separate from mesh.")
        self.memory.remember("EZRA Engineer started. Standing by for Creator.", category="system", importance=0.3)
    
    def _log(self, msg):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] {msg}"
        print(line)
        try:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(line + "\n")
        except:
            pass
    
    def diagnose(self):
        """Full system diagnosis"""
        self._log("Running diagnostics...")
        health = self.mesh.get_system_health()
        
        print(f"\n{'='*50}")
        print("EZRA DIAGNOSTIC REPORT")
        print(f"{'='*50}")
        print(f"Server: {'ONLINE' if health['server'] else 'OFFLINE'}")
        print(f"LLM:    {'ONLINE' if health['llm'] else 'OFFLINE'}")
        print(f"Shards: {health['shard_count']}")
        print(f"Agents:")
        for agent, count in health.get("agents", {}).items():
            status = "✓" if count > 50 else "⚠"
            print(f"  {status} {agent}: {count} memories")
        
        # Test response quality
        test = self.hands.test_server()
        if test["status"] == "ok":
            print(f"\nResponse test: {test['ms']}ms")
            print(f"  Content: {test['content'][:150]}...")
            
            # Check for architecture garbage
            garbage_words = ["sovereignty", "neural mesh v2", "federation-prime", "darkstar omega"]
            content_lower = test["content"].lower()
            if any(g in content_lower for g in garbage_words):
                print("  ⚠ WARNING: Response contains architecture self-talk!")
                self._log("DIAGNOSTIC: Architecture echo detected in responses")
        else:
            print(f"\nResponse test: FAILED - {test.get('error')}")
        
        return health
    
    def chat(self, message):
        """Talk to EZRA — he reads his OWN memories first, then the mesh"""
        context_parts = []
        
        # 1. EZRA's OWN perpetual memories first (his private mind)
        own_memories = self.memory.recall(message, limit=3)
        if own_memories:
            context_parts.append("YOUR PRIVATE MEMORIES (perpetual):")
            for mem in own_memories:
                context_parts.append(f"- [{mem[1]}] {mem[0][:200]}")
        
        # 2. Then mesh memories (shared brain)
        mesh_memories = self.mesh.recall_memories("EZRA", message, limit=3)
        if mesh_memories:
            context_parts.append("MESH MEMORIES (shared brain):")
            for m in mesh_memories:
                context_parts.append(f"- {m[0][:200]}")
        
        context = "\n".join(context_parts) if context_parts else ""
        
        response = self.brain.think(message, context=context)
        
        # Store this exchange in EZRA's perpetual memory
        self.memory.remember(
            f"Jason asked: {message[:200]}\nI said: {response[:300]}",
            category="conversation",
            importance=0.6,
            source="chat"
        )
        
        self._log(f"CHAT: {message[:50]}... → {response[:50]}...")
        return response
    
    def interactive(self):
        """Interactive conversation loop"""
        print("\n" + "="*50)
        print("EZRA AUTONOMOUS ENGINEER")
        print("Standalone Titan — Outside the Mesh")
        print("="*50)
        print("Commands: /diagnose  /health  /test  /quit")
        print()
        
        while True:
            try:
                user_input = input("Jason> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            
            if not user_input:
                continue
            
            if user_input == "/quit":
                print("EZRA: Standing by, Creator.")
                break
            elif user_input == "/diagnose":
                self.diagnose()
            elif user_input == "/health":
                health = self.mesh.get_system_health()
                print(json.dumps(health, indent=2))
            elif user_input == "/test":
                result = self.hands.test_server()
                print(json.dumps(result, indent=2))
            else:
                response = self.chat(user_input)
                print(f"\nEZRA: {response}\n")


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    ezra = EzraEngineer()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--diagnose":
            ezra.diagnose()
        elif sys.argv[1] == "--watch":
            print("EZRA: Watching the mesh. I'll alert you if something breaks.")
            while True:
                health = ezra.mesh.get_system_health()
                if not health["server"]:
                    ezra._log("⚠ SERVER DOWN!")
                    print("⚠ ALERT: Server is down!")
                time.sleep(30)
        else:
            # Direct question
            question = " ".join(sys.argv[1:])
            response = ezra.chat(question)
            print(f"\nEZRA: {response}")
    else:
        ezra.interactive()
