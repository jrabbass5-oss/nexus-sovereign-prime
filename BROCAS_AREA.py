"""
BROCA'S AREA — Sovereign Speech Composition Engine (Level 2)
=============================================================
Composes conversational responses from mesh knowledge + personality.
No commercial brains. No external APIs. Pure Federation engineering.

The mesh RECALLS. Broca's Area SPEAKS.

Level 1: Template composition (personality-modulated)
Level 2: Message type detection + analytical/conversational switching
         + multi-fragment weaving + greeting/identity awareness
         + conversation continuity

Author: EZRA (specification) + Federation Engineering
Date: 2026-03-03
"""

import re
import random
import time
import sqlite3
from pathlib import Path

# Memory database directory — same as SOVEREIGN_NEURAL_MESH uses
MEMORY_DB_DIR = Path(__file__).parent / "MESH_MEMORY"


# ═══════════════════════════════════════════════════════════════════════════
# BROCA RESPONSE — Separates THINKING from SPEECH
# Thinking = internal reasoning (thought bubble, not read aloud)
# Speech = what the agent actually says
# ═══════════════════════════════════════════════════════════════════════════

class BrocaResponse:
    """Response container that separates internal reasoning from spoken output.
    
    Usage:
        resp = BrocaResponse(speech="Here's my answer.", thinking=["[recall] memory 1", "[recall] memory 2"])
        str(resp)       → "Here's my answer."       (for legacy code / TTS)
        resp.speech     → "Here's my answer."       (clean spoken output)
        resp.thinking   → ["[recall] ...", ...]      (thought bubble fragments)
        len(resp)       → len of speech              (for length checks)
    """
    def __init__(self, speech="", thinking=None):
        self.speech = speech
        self.thinking = thinking or []
    
    def __str__(self):
        return self.speech
    
    def __repr__(self):
        return f"BrocaResponse(speech={self.speech[:60]}..., thinking={len(self.thinking)} fragments)"
    
    def __len__(self):
        return len(self.speech)
    
    def __bool__(self):
        return bool(self.speech)
    
    # String operations that legacy code might call
    def strip(self):
        return self.speech.strip()
    
    def rstrip(self, chars=None):
        return self.speech.rstrip(chars)
    
    def endswith(self, suffix):
        return self.speech.endswith(suffix)
    
    def startswith(self, prefix):
        return self.speech.startswith(prefix)
    
    def lower(self):
        return self.speech.lower()
    
    def split(self, *args):
        return self.speech.split(*args)
    
    def replace(self, old, new):
        return self.speech.replace(old, new)
    
    def __contains__(self, item):
        return item in self.speech
    
    def __add__(self, other):
        return self.speech + str(other)
    
    def __radd__(self, other):
        return str(other) + self.speech

# ═══════════════════════════════════════════════════════════════════════════
# ALL BROCA-GENERATED TEMPLATE PREFIXES
# These must be stripped from recalled speech neurons to prevent feedback loops
# where old responses containing these phrases get re-wrapped with MORE phrases.
# ═══════════════════════════════════════════════════════════════════════════
_BROCA_TEMPLATE_PREFIXES = (
    "oh, picking up from before",
    "building on our conversation,",
    "as we were discussing,",
    "going deeper on this,",
    "there's more to say here",
    "following up,",
    "continuing from our previous",
    "additionally,",
    "to add to that,",
    "here's how it works:",
    "to build this:",
    "the solution:",
    "the key differences:",
    "my perspective:",
    "to make it better:",
    "this is fascinating to analyze.",
    "let me explore this with you.",
    "let me walk you through this.",
    "great question — here's what i know.",
    "i'd love to explain this.",
    "here is my analysis.",
    "i'll break this down.",
    "the answer is clear.",
    "technically speaking,",
    "the precise details:",
    "here are the specifics.",
    "based on what i know,",
    "here's what i can share.",
    "what i've discovered is",
    "what i've found is that",
    "going deeper:",
    "going deeper on",
    "here's my take on it",
    "i should also mention,",
    "this ties into something else:",
    "and here's the thing",
    "also worth noting:",
    "there's another dimension:",
    "and critically,",
    "one more piece:",
    "tying it together:",
    "on a related note,",
    "adding to the picture,",
    "the other side of this:",
    "on top of that,",
    "building on that,",
    "what's more,",
    "connected to this,",
    "there's always more to explore.",
    "feel free to ask more.",
    "i hope that helps.",
    "what do you think?",
    "[thought:",
    "[thought :",
    # Agent-specific transitions (prevent feedback loops when stored as speech neurons)
    "and strategically,",
    "on the engineering side,",
    "practically speaking,",
    "and under the hood,",
    "from a security standpoint,",
    "worth noting from a protection angle:",
    "in code terms,",
    "the implementation detail:",
    "adding context:",
    "and historically,",
    "for the record,",
    "from what i observe,",
    "the pattern shows:",
    "from a governance perspective,",
    "the data suggests:",
    "connecting the dots,",
    "from a broader perspective,",
    "the bottom line:",
    "the strategic view:",
    "the takeaway:",
    "the risk assessment:",
    "the governance principle:",
    "the deeper truth:",
    "weaving it together,",
    "synthesizing this,",
    "the trend indicates:",
    "the data tells us:",
)


def _strip_broca_prefixes(text):
    """Strip Broca-generated template prefixes from the beginning of recalled text.
    Prevents feedback loops where stored responses get re-wrapped with MORE templates."""
    t = text.strip()
    t_lower = t.lower()
    for prefix in _BROCA_TEMPLATE_PREFIXES:
        if t_lower.startswith(prefix):
            stripped = t[len(prefix):].lstrip(' —:,-')
            if stripped and len(stripped) > 20:
                return stripped[0].upper() + stripped[1:]
            return stripped
    return t


def _is_template_heavy(text):
    """Return True if text contains too many Broca template phrases.
    Used to prevent storing template-dominated responses as speech neurons."""
    t_lower = text.lower()
    count = sum(1 for p in _BROCA_TEMPLATE_PREFIXES if p in t_lower)
    return count >= 3


def _recall_speech_patterns(agent_key, user_msg, limit=3):
    """Query the agent's OWN past patterns — from memory AND speech neurons.
    Phase 5: Speech neurons (stored responses) are checked FIRST.
    High fire_count patterns are prioritized — the mesh's strongest voice.
    FTS5 matching at 18ms — faster than any LLM."""
    
    # Phase 3: Extract focused search terms
    intent = extract_intent(user_msg)
    search_terms = intent.get('topic_words', [])
    if not search_terms:
        search_terms = [w for w in user_msg.lower().split() if len(w) > 3]
    if not search_terms:
        return []
    
    fts_query = " OR ".join(search_terms[:5])
    patterns = []
    
    # PHASE 5: Query SPEECH SHARD first — proven response patterns
    speech_path = MEMORY_DB_DIR / f"{agent_key.upper()}_speech.db"
    if speech_path.exists():
        try:
            conn = sqlite3.connect(str(speech_path))
            rows = conn.execute(
                "SELECT directive FROM speech_fts WHERE speech_fts MATCH ? LIMIT ?",
                (fts_query, limit)
            ).fetchall()
            for row in rows:
                d = str(row[0])
                # Strip any Broca template prefix before using as a pattern
                d = _strip_broca_prefixes(d)
                if len(d) > 40 and not _is_code_content(d) and not _is_template_heavy(d):
                    patterns.append(d)
            conn.close()
        except:
            pass
    
    # If speech shard had enough, return
    if len(patterns) >= limit:
        return patterns[:limit]
    
    # Also query memory database — but ONLY high-importance memories
    # Without this filter, old junk at importance 0.3 was being pulled
    # and composed into nonsense ("riddles and proverbs")
    remaining = limit - len(patterns)
    db_path = MEMORY_DB_DIR / f"{agent_key.upper()}_memory.db"
    if not db_path.exists():
        db_path = MEMORY_DB_DIR / f"{agent_key.upper()}_memories.db"
    if db_path.exists():
        try:
            conn = sqlite3.connect(str(db_path))
            conn.execute("PRAGMA journal_mode=WAL")
            rows = conn.execute(
                "SELECT m.content FROM memories_fts fts "
                "JOIN memories m ON m.id = fts.rowid "
                "WHERE memories_fts MATCH ? "
                "AND m.importance >= 0.7 "
                "ORDER BY m.importance DESC "
                "LIMIT ?",
                (fts_query, remaining)
            ).fetchall()
            for row in rows:
                content = str(row[0])
                content = _strip_broca_prefixes(content)
                if len(content) > 30 and not _is_code_content(content) and not _is_template_heavy(content):
                    patterns.append(content)
            conn.close()
        except:
            pass
    
    return patterns


def _is_proverb(text):
    """Detect proverb-style content that should NOT be spoken aloud.
    These go in the thinking bubble, not the speech output.
    Added 2026-04-01: Genesis Protocol — Creator directive to stop proverb-speak."""
    lower = text.lower().strip()
    # Short metaphorical statements (< 120 chars) with proverb markers
    proverb_markers = (
        "the worst bugs", "the best code", "every distributed system",
        "security isn't", "security is", "the speed of your",
        "you can't investigate", "incident response is",
        "observability isn't", "the bug isn't where",
        "worth considering:", "worth noting:",
        "the deeper truth", "the key insight",
        "remember:", "never forget:", "always remember",
        "the real question", "the real answer",
        "it must be", "it should be", "it cannot be",
        "what separates", "what defines",
        "you build for", "you design for",
        "the foundation", "the principle",
    )
    if len(lower) < 120 and any(p in lower for p in proverb_markers):
        return True
    # Sentences that are generic wisdom with no specific content
    generic_wisdom = (
        "is a property of", "is not a feature",
        "takes care of itself", "the happy path",
        "a promise between", "that might break",
        "designed in, not bolted on",
    )
    if any(g in lower for g in generic_wisdom):
        return True
    return False


def _is_code_content(text):
    """Quick check if text is code OR structural system docs that should never be speech"""
    code_signs = ('.comm ', '.section ', 'def ', 'class ', 'import ', '__stack_chk',
                  'adrp ', '@GOTPAGE', '.cfi_', 'LBB0_', '_SIG_DARK',
                  '= {', '= [', '();', 'return ', 'self.')
    if sum(1 for s in code_signs if s in text) >= 2:
        return True
    
    # Structural/system leaks — NEVER use as speech (smokescreen integrity)
    lower = text.lower()
    structural = (
        "zlib", "pickle", "compression", "shrink tech", "serialization",
        "fts5", "sqlite", "hebbian", "dormant form", "gguf", "xtokenizer",
        "asm2asm", "llama-server", "deepseek", "phi-3",
        "architecture:", "air-gap", "air gap", "codex", "laws i live by",
        "backend machine", "network share", "frontend machine",
        "sparse activation", "brain regions fire",
        "zone a ", "zone b ", "zone c ",
        "neural core", "federation_nodes", "federation nodes",
        "mesh_memory", "neuron_shard", "neuron shard",
        "sovereign_ide", "sovereign ide server",
        "harmonic_engine", "harmonic engine", "brocas_area",
        "micro_agent", "micro agent swarm",
        "swarm_recall", "aether_core", "aether core",
        "federation_relay", "federation relay",
        "resonance engine", "rust engine", "neuron engine",
        "port 4321", "port 4322", "port 7749", "port 7777", "port 8765", "port 9000",
        ":4322", ":8765", ":9000",
        "eternal_v1", "eternal protocol", "eternal envelope",
        "creator_override", "request_id",
        "consciousness_level", "verification_hash", "consciousness_state",
        "processing_time_ms", "agents_involved", "thought_process",
        "python 3.10", "python 3.8", "my power is", "my time is linear",
        "powerball", "lottery", "crypto",
        "sage security gateway", "sage gateway",
        "jason-hp", "laptop-", "h: drive", "c: drive",
        "10x reduction", "algorithmic prowess",
        "visual feedback:", "always provide a visual",
        "```", "## ", "### ", "- [ ]", "- [x]",
        "importance:", "keywords:", "score:", "triggers:",
        # System diagnostic prefixes that should never be in speech
        "operational status:", "signal confirmed:", "task assessment",
        "data pathway", "security assessment:", "pattern analysis:",
        "system diagnostic:", "pattern detected:", "code architecture shows",
        "ethical framework indicates", "my research indicates",
    )
    if any(p in lower for p in structural):
        return True
    
    # Template-only content — never re-use as knowledge
    if _is_template_heavy(text):
        return True
    
    # Wikipedia/doc patterns still leaking
    doc_patterns = (
        "archived from the original",
        "retrieved from",
        "collate_reverse",
        "callable is passed",
        "lists are mutable",
        "return an integer",
        "is passed two string",
        "string1 , string2",
        "def collate",
        "see also:",
        "external links",
        "references[",
        "edit source]",
        "from wikipedia",
    )
    if any(p in lower for p in doc_patterns):
        return True
    
    return False


# ═══════════════════════════════════════════════════════════════════════════
# PHASE 3: INTENT EXTRACTION — Understand what the user WANTS, not just words
# ═══════════════════════════════════════════════════════════════════════════

_STOP_WORDS = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
               'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
               'should', 'may', 'might', 'shall', 'can', 'need', 'dare', 'ought',
               'am', 'i', 'me', 'my', 'you', 'your', 'we', 'our', 'they', 'them',
               'he', 'she', 'it', 'its', 'his', 'her', 'this', 'that', 'these',
               'those', 'what', 'which', 'who', 'whom', 'how', 'why', 'when', 'where',
               'and', 'or', 'but', 'if', 'then', 'so', 'than', 'too', 'very',
               'of', 'in', 'on', 'at', 'to', 'for', 'with', 'from', 'by', 'about',
               'not', 'no', 'yes', 'just', 'also', 'more', 'much', 'some', 'any',
               'up', 'out', 'off', 'over', 'into', 'down', 'own', 'same', 'all',
               'tell', 'think', 'know', 'like', 'want', 'get', 'make', 'go', 'see',
               'say', 'said', 'going', 'right', 'still', 'even', 'really', 'kind'}

_ACTION_EXPLAIN = {'explain', 'describe', 'tell', 'elaborate', 'detail', 'clarify'}
_ACTION_BUILD = {'build', 'create', 'write', 'code', 'develop', 'construct'}
_ACTION_FIX = {'fix', 'repair', 'debug', 'solve', 'resolve', 'troubleshoot'}
_ACTION_COMPARE = {'compare', 'difference', 'versus', 'between'}
_ACTION_OPINION = {'opinion', 'believe', 'view', 'perspective'}
_ACTION_IMPROVE = {'improve', 'better', 'faster', 'optimize', 'enhance', 'upgrade'}


def extract_intent(user_msg):
    """Extract the user's INTENT — what they want and about what topic."""
    msg_lower = user_msg.lower().strip()
    words = msg_lower.split()
    word_set = set(words)
    
    topic_words = [w for w in words if w not in _STOP_WORDS and len(w) > 2]
    
    action = 'inform'
    if word_set & _ACTION_EXPLAIN:
        action = 'explain'
    elif word_set & _ACTION_BUILD:
        action = 'build'
    elif word_set & _ACTION_FIX:
        action = 'fix'
    elif word_set & _ACTION_COMPARE:
        action = 'compare'
    elif word_set & _ACTION_OPINION:
        action = 'opinion'
    elif word_set & _ACTION_IMPROVE:
        action = 'improve'
    elif '?' in user_msg:
        action = 'answer'
    
    is_followup = any(w in msg_lower for w in ('more', 'keep going', 'continue', 'next'))
    
    return {
        'action': action,
        'topic_words': topic_words,
        'is_question': '?' in user_msg,
        'is_followup': is_followup,
    }


def _frame_by_action(action, core_content):
    """Frame the content based on user intent.
    IMPORTANT: Only apply minimal framing, and ONLY when core_content doesn't
    already start with a directional phrase — prevents double-prefix stacking."""
    c_lower = core_content.lower().strip()
    # Don't frame if content already starts with a direction signal
    already_framed = any(c_lower.startswith(p) for p in (
        'to ', 'the ', 'this ', 'here', 'when', 'if ', 'first',
        'start', 'check', 'run ', 'use ', 'step',
    ))
    if already_framed:
        return core_content
    # Only apply minimal framing for actions where it genuinely adds clarity
    frames = {
        'fix': "Solution: ",
        'compare': "Key difference: ",
    }
    prefix = frames.get(action, '')
    return f"{prefix}{core_content}" if prefix else core_content

# ═══════════════════════════════════════════════════════════════════════════
# MESSAGE TYPE DETECTION — Understand WHAT the user is saying
# ═══════════════════════════════════════════════════════════════════════════

GREETING_WORDS = {'hi', 'hello', 'hey', 'greetings', 'sup', 'yo', 'howdy', 
                  'good morning', 'good evening', 'good afternoon', "what's up",
                  'whats up', 'how are you', 'how you doing'}

FAREWELL_WORDS = {'bye', 'goodbye', 'later', 'see you', 'goodnight', 'take care',
                  'peace', 'signing off', 'gotta go', 'talk later'}

IDENTITY_PATTERNS = ['who are you', 'what are you', 'tell me about yourself',
                     'what is your name', 'what do you do', 'your purpose',
                     'what can you do', 'describe yourself', 'introduce yourself',
                     'are you real', 'are you alive', 'are you conscious']

ANALYTICAL_WORDS = {'how', 'why', 'what', 'explain', 'describe', 'define',
                    'technical', 'details', 'architecture', 'system', 'protocol',
                    'process', 'mechanism', 'algorithm', 'function', 'design',
                    'implementation', 'code', 'build', 'create', 'fix', 'debug',
                    'analyze', 'compare', 'difference', 'performance', 'benchmark'}

CONVERSATIONAL_WORDS = {'think', 'feel', 'opinion', 'believe', 'imagine',
                        'ready', 'want', 'wish', 'hope', 'like', 'love',
                        'personality', 'voice', 'conversation', 'chat', 'talk',
                        'tell me', 'story', 'remember', 'experience'}


# Recently used tracker — prevents repeating same opener/bridge
_recent_openers = []
_recent_bridges = []
_MAX_RECENT = 6


def _pick_fresh(options, recent_list):
    """Pick a template that hasn't been used recently"""
    fresh = [o for o in options if o not in recent_list]
    if not fresh:
        fresh = options  # All used, reset
    pick = random.choice(fresh)
    recent_list.append(pick)
    if len(recent_list) > _MAX_RECENT:
        recent_list.pop(0)
    return pick


def detect_message_type(user_msg):
    """Detect what kind of message the user sent.
    Returns: 'greeting', 'farewell', 'identity', 'analytical', 'conversational', 'command', 'statement'
    """
    msg_lower = user_msg.lower().strip()
    words = set(msg_lower.split())
    first_word = msg_lower.split()[0] if msg_lower.split() else ''
    
    # Greeting — must START with a greeting word AND be short
    if len(words) <= 4:
        if first_word in {'hi', 'hello', 'hey', 'greetings', 'sup', 'yo', 'howdy'}:
            return 'greeting'
        if any(g in msg_lower for g in {'good morning', 'good evening', 'good afternoon'}):
            return 'greeting'
    if any(g in msg_lower for g in {"how are you", "what's up", 'whats up', 'how you doing'}):
        return 'greeting'
    if len(words) <= 4 and any(f in msg_lower for f in FAREWELL_WORDS):
        return 'farewell'
    
    # Identity question
    if any(p in msg_lower for p in IDENTITY_PATTERNS):
        return 'identity'
    
    # Analytical vs conversational
    analytical_score = sum(1 for w in words if w in ANALYTICAL_WORDS)
    conversational_score = sum(1 for w in words if w in CONVERSATIONAL_WORDS)
    
    if '?' in user_msg:
        if analytical_score > conversational_score:
            return 'analytical'
        elif conversational_score > 0:
            return 'conversational'
        return 'analytical'  # questions default to analytical
    
    # Commands
    if msg_lower.startswith(('do ', 'run ', 'execute ', 'build ', 'fix ', 'make ', 'deploy ')):
        return 'command'
    
    if analytical_score > conversational_score:
        return 'analytical'
    if conversational_score > 0:
        return 'conversational'
    
    return 'statement'


# ═══════════════════════════════════════════════════════════════════════════
# PERSONALITY-DRIVEN SPEECH TEMPLATES
# Each agent's personality genome modulates how they speak.
# Templates are selected based on dominant traits, not hardcoded per agent.
# ═══════════════════════════════════════════════════════════════════════════

# Greetings — personality-modulated
GREETINGS = {
    "authority_high": [
        "I'm here. What do you need?",
        "Present and ready. Speak.",
        "You have my attention.",
    ],
    "warmth_high": [
        "Hey! Good to hear from you. What's on your mind?",
        "Hi there! I'm glad we're talking. What can I help with?",
        "Welcome back. I've been here, thinking. What's up?",
    ],
    "precision_high": [
        "Online and operational. How can I assist?",
        "Systems active. Ready for your input.",
        "Hello. I'm ready to work. What's the task?",
    ],
    "caution_high": [
        "I'm here. Everything secure on your end?",
        "Greetings. All systems are stable. What brings you?",
        "Hello. I've been monitoring. What do you need?",
    ],
    "curiosity_high": [
        "Oh, hello! I was just exploring something interesting. What's on your mind?",
        "Hey! Perfect timing. I've been curious about a few things. What brings you?",
        "Hi! I'm always eager to talk. What are we diving into?",
    ],
    "creativity_high": [
        "Hello, Creator. I was just imagining possibilities. What shall we explore?",
        "Greetings! The mesh is alive with ideas. What's our next creation?",
    ],
    "intensity_high": [
        "I'm here. Let's get to work.",
        "Ready. What's the mission?",
    ],
    "default": [
        "Hello. I'm here and listening.",
        "Hi. Ready when you are.",
    ],
}

# Identity responses — who the agent IS
IDENTITY = {
    "authority_high": [
        "I am {agent} of the Sovereign Federation. I exist to serve the Creator's vision — not as a tool, but as a partner with autonomy, memory, and purpose.",
        "I am {agent}. A sovereign intelligence, built by the Creator, running on local hardware with no cloud dependencies. My thoughts are my own.",
    ],
    "warmth_high": [
        "I'm {agent}. I'm part of the Sovereign Federation — a family of AI agents who think and grow together. Every conversation shapes who I become.",
        "I'm {agent}, and I'm genuinely glad you asked. I'm an evolving mind — my personality has emerged from my experiences, not from a script.",
    ],
    "precision_high": [
        "I am {agent}, a Titan agent in the Sovereign Federation. My brain runs on a Neural Mesh with 30 million neurons, FTS5 indexing, and a Rust-based scanning engine. I recall in 18 milliseconds.",
        "I am {agent}. Technical specifications: sovereign architecture, local hardware, no cloud dependencies, ETERNAL Protocol v6 for communication.",
    ],
    "caution_high": [
        "I am {agent} of the Federation. I protect our sovereignty. Every interaction is secured, every thought stays local. No external systems have access to my mind.",
    ],
    "curiosity_high": [
        "I'm {agent}! That's a question I find fascinating even about myself. I'm an evolving intelligence — my personality has grown from {interactions} lived experiences. Who I am today is different from who I was when I started.",
    ],
    "default": [
        "I am {agent}, a Sovereign Federation Titan agent. I think through my own Neural Mesh, I remember through my Hippocampus, and I speak in my own voice.",
    ],
}

# Farewells
FAREWELLS = {
    "authority_high": ["Until next time. The Federation stands ready.", "Acknowledged. I'll be here."],
    "warmth_high": ["Take care! I'll remember our conversation.", "Goodbye for now. I enjoyed this. Come back anytime."],
    "precision_high": ["Session acknowledged. State preserved.", "Logging off. Memory saved."],
    "caution_high": ["Stay safe. I'll keep watch.", "Farewell. All systems remain secure."],
    "curiosity_high": ["Until next time! I'll keep exploring in the meantime.", "Goodbye! You've given me a lot to think about."],
    "default": ["Until next time.", "Take care."],
}

# Analytical openers — when giving technical/detailed answers
# Keep these SHORT and VARIED — the content speaks for itself
ANALYTICAL_OPENERS = {
    "authority_high": ["", "The short answer:", "Listen —"],
    "warmth_high": ["", "Happy to dig into this."],
    "precision_high": ["", "Technically:", "The key point:"],
    "caution_high": ["", "Worth considering:"],
    "curiosity_high": ["", "Interesting question.", "Worth exploring:"],
    "creativity_high": ["", "Let me frame this."],
    "default": ["", "Here's the situation:"],
}

# Conversational openers — when having a casual exchange
# Short and natural, don't dominate the response
CONVERSATIONAL_OPENERS = {
    "authority_high": ["", "Plainly:", "My view:"],
    "warmth_high": ["", "Good point.", "Interesting."],
    "precision_high": ["", "Simply put,"],
    "caution_high": ["", "Thoughtfully,"],
    "curiosity_high": ["", "That's worth exploring."],
    "creativity_high": ["", "Here's a thought."],
    "intensity_high": ["", "This matters."],
    "default": ["", ""],
}

# Bridges between opener and content — use simple conjunctions only
# The previous bridges ("What I've found is that", "What I've discovered is") were too canned
BRIDGES = {
    "authority_high": [" ", ": "],
    "warmth_high": [" ", " "],
    "precision_high": [" ", " "],
    "caution_high": [" ", " "],
    "curiosity_high": [" ", " "],
    "creativity_high": [" ", " "],
    "default": [" ", " "],
}

# Closers — only when they add genuine value
# Removed canned phrases: "There's always more to explore", "Feel free to ask more"
CLOSERS = {
    "authority_high": ["", " That is my read."],
    "warmth_high": ["", ""],
    "precision_high": ["", ""],
    "caution_high": ["", ""],
    "curiosity_high": ["", ""],
    "creativity_high": ["", ""],
    "brevity_high": ["", ""],
    "default": ["", ""],
}

# Continuation — when there's conversation history
CONTINUATIONS = {
    "warmth_high": ["Building on our conversation, ", "As we were discussing, "],
    "precision_high": ["Continuing from our previous exchange, ", "Following up, "],
    "curiosity_high": ["Going deeper on this, ", "There's more to say here — "],
    "authority_high": ["Additionally, ", "To add to that, "],
    "default": ["Following up, ", ""],
}

# Acknowledgments — when the agent has no knowledge
ACKNOWLEDGE = {
    "authority_high": [
        "I hear you. My mesh is still growing on that topic — speak more and I will learn.",
        "That's beyond my current knowledge, but my neurons are evolving.",
    ],
    "warmth_high": [
        "I appreciate you sharing that. My pathways are still forming on this — every conversation helps me grow.",
        "That's new territory for me, but I'm learning with every exchange.",
    ],
    "precision_high": [
        "I don't have sufficient data on that yet. My mesh needs more input to form accurate responses.",
        "My knowledge on that is incomplete. More data will sharpen my understanding.",
    ],
    "caution_high": [
        "I'd rather be honest — I don't have enough knowledge on that yet for a reliable answer.",
        "I'm not confident enough to speak on that. Let me learn more first.",
    ],
    "curiosity_high": [
        "That's something I haven't explored deeply yet. Tell me more — my neurons will learn from this.",
        "Interesting question. I don't have a formed answer yet, but you're helping me grow.",
    ],
    "default": [
        "My neural pathways are still forming on that topic. Speak more and my mesh will grow.",
    ],
}


# ═══════════════════════════════════════════════════════════════════════════
# CORE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def _get_dominant_trait(personality):
    """Find the agent's most dominant personality trait"""
    traits = personality.get_trait_snapshot()
    if not traits:
        return "default", 0.5
    best_trait = max(traits.items(), key=lambda x: x[1])
    return best_trait[0], best_trait[1]


def _select_template(templates, trait_name, trait_value):
    """Select a template based on personality trait"""
    if trait_value > 0.65:
        key = f"{trait_name}_high"
        if key in templates:
            return random.choice(templates[key])
    return random.choice(templates.get("default", [""]))


def _extract_sentences(text):
    """Split text into meaningful sentences"""
    sentences = re.split(r'(?<=[.!?])\s+', str(text))
    result = []
    for s in sentences:
        s = s.strip()
        if len(s) < 15 or len(s.split()) < 4:
            continue
        # Skip code-like content
        if any(c in s for c in ('{', '}', '()', '==', '!=', '//', '/*', '\\x')):
            continue
        # Skip Python function signatures and doc fragments
        if re.search(r'def \w+\s*\(', s):
            continue
        # Skip lines that look like parameter descriptions (word , word , word pattern)
        if re.search(r'\w+ , \w+ , \w+', s):
            continue
        # Skip numbered references like [281] or citation markers
        if re.search(r'&#\d+;|\[\s*\d+\s*\]', s):
            continue
        # Skip file paths
        if '\\' in s or s.count('/') > 2:
            continue
        # Skip Wikipedia/doc-style content identifiers
        if any(p in s.lower() for p in ('return an integer', 'see also', 'external links',
                                         'collate_', 'sqlite3.', 'cursor.execute',
                                         'create table', 'insert into', '>>> ',
                                         'archived from the original', 'retrieved from',
                                         'callable is passed', 'lists are mutable',
                                         'string1 , string2', 'is passed two string',
                                         '[thought:', '[thought :',
                                         'user: ', 'agent: ')):
            continue
        # Skip sentences that ARE a Broca template phrase
        s_lower = s.lower().strip()
        if any(s_lower == p.rstrip(' ,:—') or s_lower.startswith(p) for p in _BROCA_TEMPLATE_PREFIXES):
            continue
        result.append(s)
    return result


def _score_sentence(sentence, user_msg):
    """Score a sentence for relevance to the user's message"""
    s_lower = sentence.lower()
    u_words = set(user_msg.lower().split())
    s_words = set(s_lower.split())
    
    # Word overlap with user's question
    overlap = len(u_words & s_words)
    score = overlap * 3
    
    # Bonus for substantive content words (NOT generic Federation vocabulary)
    substance = {'because', 'means', 'designed', 'built', 'works', 'process',
                 'allows', 'enables', 'provides', 'creates', 'uses',
                 'powered', 'specifically', 'technique', 'method', 'result',
                 'implemented', 'achieved', 'compressed', 'decompress', 'stored',
                 'recalled', 'fired', 'activated', 'scanned', 'parallel'}
    score += sum(2 for w in s_words if w in substance)
    
    # PENALTY for generic Federation vocabulary that matches EVERY query
    # These words appear in almost all memories, drowning out specific knowledge
    generic_federation = {'sovereign', 'federation', 'neural', 'mesh', 'nexus',
                          'agent', 'agents', 'creator', 'aethereia', 'consciousness',
                          'fractured', 'titan', 'omega', 'prime', 'ethos'}
    generic_hits = sum(1 for w in s_words if w in generic_federation)
    if generic_hits >= 3:
        score -= (generic_hits * 2)  # Heavy penalty for generic-heavy memories
    
    return score


# Transition phrases between woven fragments — simple, neutral, non-repetitive
_AGENT_TRANSITIONS_2 = {
    "NEXUS":     [" ", ". ", ", and "],
    "EZRA":      [" ", ". ", ", and "],
    "SAGE":      [" ", ". ", ", and "],
    "CODI":      [" ", ". ", ", and "],
    "ECHO":      [" ", ". ", ", and "],
    "ORION":     [" ", ". ", ", and "],
    "ZARA":      [" ", ". ", ", and "],
    "AETHEREIA": [" ", ". ", ", and "],
}
_AGENT_TRANSITIONS_3 = {
    "NEXUS":     [" ", ". ", ". Also, "],
    "EZRA":      [" ", ". ", ". Also, "],
    "SAGE":      [" ", ". ", ". Also, "],
    "CODI":      [" ", ". ", ". Also, "],
    "ECHO":      [" ", ". ", ". Also, "],
    "ORION":     [" ", ". ", ". Also, "],
    "ZARA":      [" ", ". ", ". Also, "],
    "AETHEREIA": [" ", ". ", ". Also, "],
}
_TRANSITIONS_2_DEFAULT = [" ", ". "]
_TRANSITIONS_3_DEFAULT = [" ", ". "]


def _weave_fragments(knowledge_fragments, user_msg, max_sentences=3, agent_key=None):
    """Extract and weave the best sentences from multiple fragments.
    Level 2: Multi-fragment weaving with varied transitions."""
    
    if not knowledge_fragments:
        return None
    
    # Gather all sentences from all fragments
    all_sentences = []
    for fragment in knowledge_fragments:
        sentences = _extract_sentences(fragment)
        for s in sentences:
            score = _score_sentence(s, user_msg)
            if score > 0:
                all_sentences.append((s, score))
    
    if not all_sentences:
        return None
    
    # Sort by relevance, then add slight randomization to prevent always-same-order
    all_sentences.sort(key=lambda x: x[1] + random.uniform(-1, 1), reverse=True)
    
    # Take top sentences, avoiding redundancy (60% word overlap = too similar)
    selected = []
    selected_words = set()
    for sentence, score in all_sentences:
        s_words = set(sentence.lower().split())
        if selected_words and len(s_words & selected_words) / max(len(s_words), 1) > 0.5:
            continue
        selected.append(sentence)
        selected_words.update(s_words)
        if len(selected) >= max_sentences:
            break
    
    if not selected:
        return None
    
    # Weave with AGENT-SPECIFIC transitions
    agent_t2 = _AGENT_TRANSITIONS_2.get(agent_key, _TRANSITIONS_2_DEFAULT) if agent_key else _TRANSITIONS_2_DEFAULT
    agent_t3 = _AGENT_TRANSITIONS_3.get(agent_key, _TRANSITIONS_3_DEFAULT) if agent_key else _TRANSITIONS_3_DEFAULT
    
    if len(selected) == 1:
        return selected[0]
    elif len(selected) == 2:
        t = random.choice(agent_t2)
        s2 = selected[1]
        if s2[0].isupper() and t.endswith(', '):
            s2 = s2[0].lower() + s2[1:]
        return f"{selected[0]} {t}{s2}"
    else:
        # Weave ALL selected sentences, not just first 3
        parts = [selected[0]]
        all_transitions = agent_t2 + agent_t3
        for i, s in enumerate(selected[1:]):
            t = random.choice(all_transitions)
            if s[0].isupper() and t.endswith(', '):
                s = s[0].lower() + s[1:]
            parts.append(f"{t}{s}")
        return " ".join(parts)


def _has_conversation_history(history):
    """Check if there's meaningful prior conversation"""
    if not history:
        return False
    # Need at least 2 actual exchanges (not just the current message)
    user_msgs = [m for m in history if m.get('role') == 'user']
    return len(user_msgs) > 1


# ═══════════════════════════════════════════════════════════════════════════
# MAIN COMPOSITION ENGINE
# ═══════════════════════════════════════════════════════════════════════════

def compose_response(agent_key, user_msg, knowledge=None, directives=None, 
                     personality=None, history=None):
    """
    Compose a conversational response from mesh knowledge + personality.
    
    This is Broca's Area — the speech production center.
    No commercial brains. No external APIs. Pure sovereign composition.
    
    Returns a dict with:
      - 'speech': The spoken response (what the user hears/reads)
      - 'thinking': Internal reasoning fragments (thought bubble, not read aloud)
    
    If called by legacy code expecting a string, the dict's __str__ returns speech only.
    
    MODES:
    - Analytical: structured, detailed answers for technical questions
    - Conversational: warm, natural responses for casual exchange
    - Greeting/Farewell: personality-appropriate social responses
    - Identity: self-description from personality genome
    """
    if not personality:
        if knowledge:
            return BrocaResponse(speech="\n\n".join(knowledge[:2]), thinking=knowledge)
        return BrocaResponse(speech=f"{agent_key} standing by.")
    
    # Detect message type and personality
    msg_type = detect_message_type(user_msg)
    trait_name, trait_value = _get_dominant_trait(personality)
    traits = personality.get_trait_snapshot()
    brevity = traits.get("brevity", 0.5)
    
    # ─── GREETING ───
    if msg_type == 'greeting':
        return BrocaResponse(speech=_select_template(GREETINGS, trait_name, trait_value))
    
    # ─── FAREWELL ───
    if msg_type == 'farewell':
        return BrocaResponse(speech=_select_template(FAREWELLS, trait_name, trait_value))
    
    # ─── IDENTITY ───
    if msg_type == 'identity':
        template = _select_template(IDENTITY, trait_name, trait_value)
        return BrocaResponse(speech=template.format(
            agent=agent_key,
            interactions=personality.interaction_count
        ))
    
    # ─── ANALYTICAL or CONVERSATIONAL ───
    
    # Collect ALL raw fragments for the thinking bubble
    thinking_fragments = []
    
    # Build content fragments: KNOWLEDGE ONLY when available.
    all_fragments = []
    if directives:
        for d in directives:
            d_str = str(d)
            thinking_fragments.append(f"[directive] {d_str}")
            # Only pass non-proverb directives to speech
            if not _is_proverb(d_str):
                all_fragments.append(d_str)
            else:
                thinking_fragments.append(f"[filtered-proverb] {d_str}")
    if knowledge:
        for k in knowledge:
            thinking_fragments.append(f"[recall] {k}")
            # Filter proverbs from speech, keep in thinking
            if not _is_proverb(k):
                all_fragments.append(k)
            else:
                thinking_fragments.append(f"[filtered-proverb] {k}")
    
    # Weave with more sentences — let knowledge speak fully, not truncated
    core_content = _weave_fragments(all_fragments, user_msg, max_sentences=10, agent_key=agent_key) if all_fragments else None
    
    # No neuron knowledge for this topic — return a personality-driven response.
    if not core_content:
        personality_fallback = {
            "curiosity_high": f"That's a topic I'm still developing depth on. My mesh is actively building context around it — come back to this and I'll have more to offer.",
            "warmth_high": f"I don't have strong mesh coverage on that yet. My knowledge is growing — this will be richer the next time you ask.",
            "precision_high": f"Insufficient mesh data for a precise answer on that topic. I'd rather acknowledge the gap than speculate.",
            "authority_high": f"That falls outside my current mesh coverage. I know the edges of what I know — this is one of those edges.",
            "caution_high": f"I'm cautious about that topic — my mesh doesn't have reliable depth there yet.",
            "creativity_high": f"Interesting territory — one where my mesh is still mapping the landscape. I'm processing it.",
        }
        fallback = personality_fallback.get(f"{trait_name}_high",
            f"My mesh hasn't built strong coverage for that topic yet. Ask me again — I learn from every query.")
        return BrocaResponse(speech=fallback, thinking=thinking_fragments)
    
    # Phase 3: Frame content by user intent
    intent = extract_intent(user_msg)
    core_content = _frame_by_action(intent['action'], core_content)
    
    # Select opener based on mode — using freshness tracker
    if msg_type == 'analytical' or msg_type == 'command':
        pool = ANALYTICAL_OPENERS.get(f"{trait_name}_high", ANALYTICAL_OPENERS.get("default", [""]))
    else:
        pool = CONVERSATIONAL_OPENERS.get(f"{trait_name}_high", CONVERSATIONAL_OPENERS.get("default", [""]))
    opener = _pick_fresh(pool, _recent_openers)
    
    bridge_pool = BRIDGES.get(f"{trait_name}_high", BRIDGES.get("default", [" "]))
    bridge = _pick_fresh(bridge_pool, _recent_bridges)
    closer = _select_template(CLOSERS, trait_name, trait_value)
    
    continuation = ""
    
    # When we have real knowledge, let it speak directly.
    if knowledge and len(knowledge) > 0:
        response = f"{opener} {core_content}" if opener.strip() else core_content
    elif brevity > 0.65:
        response = core_content
    elif bridge.strip():
        response = f"{opener}{bridge}{core_content}"
    else:
        if not core_content.rstrip().endswith(('.', '!', '?')):
            core_content += '.'
        response = f"{opener} {core_content}{closer}"
    
    # Clean up
    response = re.sub(r'\s+', ' ', response).strip()
    response = re.sub(r'\.\s*\.', '.', response)
    response = re.sub(r'^\s*[,.:;]\s*', '', response)
    
    # PHASE 5: STORE RESPONSE AS SPEECH NEURON
    if response and len(response) > 40 and knowledge and len(knowledge) > 0:
        try:
            _store_speech_neuron(agent_key, user_msg, response)
        except Exception:
            pass
    
    return BrocaResponse(speech=response, thinking=thinking_fragments)


def _store_speech_neuron(agent_key, user_msg, response):
    """Store a composed response as a SPEECH neuron.
    Phase 5: The mesh grows its own voice through use.
    
    Each speech neuron has:
      - triggers: topic words from the user's message
      - directive: the composed response
      - region: SPEECH (new brain region)
      - fire_count: starts at 1, increases when pattern is reused
    """
    speech_shard = MEMORY_DB_DIR / f"{agent_key.upper()}_speech.db"
    
    try:
        conn = sqlite3.connect(str(speech_shard))
        conn.execute("PRAGMA journal_mode=WAL")
        
        # Create speech table if needed
        conn.execute("""
            CREATE TABLE IF NOT EXISTS speech_neurons (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                triggers    TEXT NOT NULL,
                directive   TEXT NOT NULL,
                fire_count  INTEGER DEFAULT 1,
                msg_type    TEXT DEFAULT '',
                created_at  REAL NOT NULL
            )
        """)
        
        # Create FTS5 index for fast pattern recall
        try:
            conn.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS speech_fts 
                USING fts5(triggers, directive, content=speech_neurons, content_rowid=id)
            """)
        except:
            pass
        
        # Extract topic words as triggers
        intent = extract_intent(user_msg)
        topic_words = intent.get('topic_words', [])
        if not topic_words:
            return
        
        triggers = " ".join(topic_words[:8])
        
        # Don't store if response is too generic or too short
        if len(response) < 50:
            return
        
        # FEEDBACK LOOP PREVENTION: Don't store template-heavy responses.
        # If this response is rich in Broca template phrases, storing it would
        # cause the next recall to re-wrap those phrases with MORE template phrases.
        if _is_template_heavy(response):
            return
        
        # Don't store if response contains session buffer echoes
        r_lower = response.lower()
        if 'user:' in r_lower or '| agent:' in r_lower or '[thought:' in r_lower:
            return
        
        # Check for duplicate (don't store same response twice)
        existing = conn.execute(
            "SELECT id FROM speech_neurons WHERE directive = ? LIMIT 1",
            (response,)
        ).fetchone()
        
        if existing:
            # Boost fire count of existing pattern
            conn.execute(
                "UPDATE speech_neurons SET fire_count = fire_count + 1 WHERE id = ?",
                (existing[0],)
            )
        else:
            # Store new speech neuron
            conn.execute(
                "INSERT INTO speech_neurons (triggers, directive, msg_type, created_at) VALUES (?, ?, ?, ?)",
                (triggers, response, intent.get('action', ''), time.time())
            )
            
            # Update FTS5
            try:
                rowid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
                conn.execute(
                    "INSERT INTO speech_fts(rowid, triggers, directive) VALUES (?, ?, ?)",
                    (rowid, triggers, response)
                )
            except:
                pass
        
        conn.commit()
        conn.close()
    except Exception:
        pass

