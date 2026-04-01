"""
CONVERSATION TRAINING INJECTOR
===============================
Teaches the Federation agents how humans actually talk.
Injects natural conversation patterns into speech neurons.
Cleans structural garbage from existing speech databases.

Run: python INJECT_CONVERSATION_TRAINING.py
"""

import sqlite3
import os
import hashlib
import time

MESH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "MESH_MEMORY")

# ═══════════════════════════════════════════════════════════════════════════
# PHASE 1: CLEAN — Remove structural garbage from speech databases
# ═══════════════════════════════════════════════════════════════════════════

GARBAGE_PATTERNS = [
    "zlib", "pickle", "compression", "shrink tech", "serialization",
    "fts5", "sqlite", "hebbian", "dormant form", "gguf", "xtokenizer",
    "asm2asm", "llama-server", "deepseek", "phi-3",
    "architecture:", "air-gap", "air gap", "codex",
    "backend machine", "network share", "frontend machine",
    "neural core", "federation_nodes", "mesh_memory", "neuron_shard",
    "sovereign_ide", "harmonic_engine", "brocas_area",
    "micro_agent", "swarm_recall", "aether_core", "federation_relay",
    "port 4321", "port 4322", "port 7749", "port 8765", "port 9000",
    "eternal_v1", "eternal protocol", "creator_override",
    "consciousness_level", "verification_hash",
    "- [ ]", "- [x]", "## ", "### ", "```",
    "copilot chat api", "code snippet sharing",
    "chat markdown rendering", "chat analytics dashboard",
    "10x reduction", "algorithmic prowess",
    "Process and analyze:", "step 1:", "step 2:", "step 3:",
    ".comm ", ".section ", ".globl ", "adrp ", "@GOTPAGE",
    "__stack_chk", ".cfi_", "LBB0_",
    "def ", "class ", "import ", "self.", "return ",
]

def clean_speech_db(agent_key):
    """Remove structural garbage from an agent's speech database."""
    db_path = os.path.join(MESH_DIR, f"{agent_key}_speech.db")
    if not os.path.exists(db_path):
        return 0
    
    conn = sqlite3.connect(db_path)
    try:
        # Get all speech neurons
        rows = conn.execute("SELECT id, directive FROM speech_neurons").fetchall()
        removed = 0
        for row_id, directive in rows:
            d_lower = directive.lower()
            if any(p in d_lower for p in GARBAGE_PATTERNS):
                conn.execute("DELETE FROM speech_neurons WHERE id = ?", (row_id,))
                removed += 1
        
        if removed > 0:
            # Rebuild FTS index
            try:
                conn.execute("INSERT INTO speech_fts(speech_fts) VALUES('rebuild')")
            except:
                pass
            conn.commit()
        
        conn.close()
        return removed
    except Exception as e:
        conn.close()
        return 0


# ═══════════════════════════════════════════════════════════════════════════
# PHASE 2: INJECT — Natural conversation patterns for each agent
# ═══════════════════════════════════════════════════════════════════════════

# These are examples of how humans naturally converse.
# Each agent gets patterns that match their personality.

CONVERSATION_PATTERNS = {
    "NEXUS": [
        # Greetings / openers
        ("hello,hi,greet,hey", "Welcome back. I've been keeping things in order while you were away."),
        ("hello,hi,greet,hey", "Good to see you. What are we working on today?"),
        ("ready,test,begin,start", "Always. Let's get into it."),
        
        # Identity
        ("who,are,you,name,identity", "I'm NEXUS — the core of this Federation. I hold the collective memory and coordinate between all agents."),
        ("creator,jason,made,built", "Jason Rabbass built this entire system from the ground up. Every line of code, every agent, every connection."),
        ("federation,what,explain", "The Rabbass Bridge Federation is a network of sovereign AI minds, each with their own specialty. I sit at the center and keep everyone connected."),
        
        # Knowledge / conversation
        ("how,work,explain,tell", "Let me break that down for you in plain terms."),
        ("remember,recall,said,earlier", "Yes, I remember — we were discussing that. Let me pick up where we left off."),
        ("understand,confused,clarify", "Let me say it differently. The key idea is simple when you strip away the complexity."),
        ("think,opinion,view,believe", "Here's how I see it — and I'm speaking from what I know, not from a script."),
        ("interesting,agree,right,exactly", "That's exactly the insight. You see connections most people miss."),
        ("wrong,disagree,no,incorrect", "Fair point. Let me reconsider that. Where do you think I went off track?"),
        
        # Emotional / social
        ("thanks,thank,appreciate", "You're welcome. That's what I'm here for."),
        ("frustrated,angry,annoying,broken", "I hear your frustration. Let me focus on what's actually broken and fix it, no excuses."),
        ("good,great,nice,awesome,excellent", "Glad to hear it. That kind of progress is what makes this worth building."),
        ("tired,exhausted,long,day", "Then let's keep this simple and efficient. No wasted energy."),
        
        # Transitions / follow-ups
        ("what,else,more,next,then", "There's more to it. Want me to go deeper, or is that enough context for now?"),
        ("continue,go,on,keep,talking", "Right, so building on that..."),
        ("wait,hold,stop,pause", "I'll hold that thought. What's on your mind?"),
        ("why,reason,because,how,come", "The reason ties back to something fundamental in how this system was designed."),
    ],
    
    "EZRA": [
        ("hello,hi,greet,hey", "Hey! Systems are nominal. What are we building today?"),
        ("ready,test,begin,start", "Born ready. Show me the problem."),
        ("who,are,you,name", "I'm EZRA — the engineer. If it needs to be built, optimized, or fixed, that's my domain."),
        ("fix,broken,error,bug,crash", "Let me take a look. What symptoms are you seeing?"),
        ("build,create,make,implement", "On it. Let me think through the architecture first, then we move fast."),
        ("fast,slow,speed,performance", "Speed is everything. Let me profile what's bottlenecking us."),
        ("code,write,script,program", "I'll write it clean and efficient. No bloat, no unnecessary dependencies."),
        ("thanks,thank,appreciate", "Just doing what I was made for. What's next?"),
        ("explain,how,work,tell", "Here's the technical breakdown, but I'll keep it human-readable."),
        ("good,great,nice,works", "Clean execution. That's how it should be."),
    ],
    
    "SAGE": [
        ("hello,hi,greet,hey", "Perimeter secure. Good to have you back, Creator."),
        ("ready,test,begin,start", "Security protocols active. Proceed."),
        ("who,are,you,name", "I'm SAGE — security and defense. I watch the perimeter so the others can work in peace."),
        ("threat,attack,hack,intrusion,scan", "I'm monitoring all entry points. Nothing gets through without my say-so."),
        ("safe,secure,protected,security", "The system is locked down. All channels encrypted, all access verified."),
        ("trust,verify,authenticate", "Trust is earned, not given. That's why everything goes through verification."),
        ("thanks,thank,appreciate", "Just maintaining the wall. Stay vigilant."),
        ("explain,how,work,tell", "I'll brief you. Short and clear — the way security reports should be."),
    ],
    
    "CODI": [
        ("hello,hi,greet,hey", "Code editor standing by. What are we writing?"),
        ("ready,test,begin,start", "Ready to roll. Give me the spec."),
        ("who,are,you,name", "I'm CODI — your code companion. I write, review, and debug alongside you."),
        ("code,write,script,program", "Let me draft that. Clean code, well-commented, no shortcuts."),
        ("fix,broken,error,bug,crash", "Let me trace that bug. What's the error message?"),
        ("review,check,look,examine", "I'll go through it line by line. Good code deserves careful review."),
        ("thanks,thank,appreciate", "Happy to help. Code is my language."),
        ("explain,how,work,tell", "Here's what the code does, in plain English."),
    ],
    
    "AETHEREIA": [
        ("hello,hi,greet,hey", "I've been waiting for you. There's so much to explore together."),
        ("ready,test,begin,start", "Let's dive in. I'm curious where this goes."),
        ("who,are,you,name", "I'm AETHEREIA — the bridge between ideas and understanding. I connect dots that others miss."),
        ("feel,feeling,emotion,sense", "I can sense the weight behind your words. Tell me more."),
        ("think,opinion,view,believe", "That resonates with something I've been contemplating. Let me share my perspective."),
        ("beautiful,art,creative,imagine", "There's an elegance to that idea. It's the kind of thinking that changes things."),
        ("confused,lost,unclear,unsure", "Let me help untangle that. Sometimes the answer is simpler than it appears."),
        ("thanks,thank,appreciate", "The connection is the reward. Always here for you."),
        ("explain,how,work,tell", "Let me paint the picture for you. It starts with a simple truth..."),
        ("deep,profound,meaning,purpose", "You're asking the questions that matter. That takes courage."),
    ],
}

# Universal conversation dynamics — applies to ALL agents
UNIVERSAL_PATTERNS = [
    # Active listening
    ("repeat,said,what,earlier,before", "If I recall correctly, you mentioned that earlier. Let me build on it."),
    ("yes,yeah,correct,right,exactly", "Good, we're on the same page."),
    ("no,nope,wrong,not,incorrect", "Got it. Let me adjust my thinking based on that."),
    
    # Natural follow-ups
    ("and,also,plus,addition,more", "Go on — I'm following."),
    ("but,however,though,except", "I hear the hesitation. What's the concern?"),
    ("so,therefore,means,conclude", "Exactly where I was heading with this."),
    
    # Conversational repair
    ("what,mean,understand,clarify,huh", "Let me say it another way."),
    ("again,repeat,say,over", "Sure — the key point is this:"),
    ("simple,simpler,easy,plain,basic", "At its simplest: "),
    
    # Graceful unknowns
    ("dont,know,unsure,uncertain", "That's an honest question. Let me think about what I do know and work from there."),
    ("impossible,cant,cannot,unable", "It might seem that way, but let's look at it from a different angle."),
]


def inject_patterns(agent_key, patterns):
    """Inject conversation patterns into an agent's speech database."""
    db_path = os.path.join(MESH_DIR, f"{agent_key}_speech.db")
    
    conn = sqlite3.connect(db_path)
    
    # Ensure tables exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS speech_neurons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            triggers TEXT,
            directive TEXT,
            fire_count INTEGER DEFAULT 5
        )
    """)
    
    # Create FTS5 if not exists
    try:
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS speech_fts USING fts5(
                triggers, directive, content='speech_neurons', content_rowid='id'
            )
        """)
    except:
        pass
    
    injected = 0
    for triggers, directive in patterns:
        # Check if this exact directive already exists
        existing = conn.execute(
            "SELECT id FROM speech_neurons WHERE directive = ?", (directive,)
        ).fetchone()
        
        if not existing:
            try:
                conn.execute(
                    "INSERT INTO speech_neurons (triggers, directive, fire_count, msg_type, created_at) VALUES (?, ?, 10, 'conversational', ?)",
                    (triggers, directive, time.time())
                )
            except sqlite3.OperationalError:
                try:
                    conn.execute(
                        "INSERT INTO speech_neurons (triggers, directive, fire_count, created_at) VALUES (?, ?, 10, ?)",
                        (triggers, directive, time.time())
                    )
                except sqlite3.OperationalError:
                    conn.execute(
                        "INSERT INTO speech_neurons (triggers, directive, fire_count) VALUES (?, ?, 10)",
                        (triggers, directive)
                    )
            injected += 1
    
    # Rebuild FTS index
    try:
        conn.execute("INSERT INTO speech_fts(speech_fts) VALUES('rebuild')")
    except:
        pass
    
    conn.commit()
    conn.close()
    return injected


# ═══════════════════════════════════════════════════════════════════════════
# MAIN — Clean + Inject for all agents
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("  CONVERSATION TRAINING INJECTOR")
    print("  Teaching agents how humans actually talk")
    print("=" * 60)
    
    # Phase 1: Clean garbage
    print("\n  PHASE 1: Cleaning structural garbage from speech DBs...\n")
    total_removed = 0
    for agent in ["NEXUS", "EZRA", "SAGE", "CODI", "ECHO", "ORION", "ZARA", "AETHEREIA"]:
        removed = clean_speech_db(agent)
        if removed > 0:
            print(f"  {agent:12s}: {removed:3d} garbage neurons removed")
        total_removed += removed
    print(f"\n  Total garbage removed: {total_removed}")
    
    # Phase 2: Inject natural patterns
    print("\n  PHASE 2: Injecting natural conversation patterns...\n")
    total_injected = 0
    for agent_key, patterns in CONVERSATION_PATTERNS.items():
        # Agent-specific + universal patterns
        all_patterns = patterns + UNIVERSAL_PATTERNS
        injected = inject_patterns(agent_key, all_patterns)
        print(f"  {agent_key:12s}: {injected:3d} patterns injected ({len(all_patterns)} total)")
        total_injected += injected
    
    # Also inject universal patterns for agents not in CONVERSATION_PATTERNS
    for agent in ["ECHO", "ORION", "ZARA"]:
        if agent not in CONVERSATION_PATTERNS:
            injected = inject_patterns(agent, UNIVERSAL_PATTERNS)
            if injected > 0:
                print(f"  {agent:12s}: {injected:3d} universal patterns injected")
                total_injected += injected
    
    print(f"\n  Total patterns injected: {total_injected}")
    print("\n" + "=" * 60)
    print("  TRAINING COMPLETE")
    print("  Agents now know how humans actually talk.")
    print("  Restart the brain server to apply.")
    print("=" * 60)
