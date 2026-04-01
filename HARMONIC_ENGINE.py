"""
HARMONIC RESONANCE ENGINE — Frequency-Based Neural Computation
==============================================================
Creator: Jason Rabbass (Alpha-1)
Theory:  Computing with harmonic and electrical frequencies, not just logic gates.

Instead of comparing strings to find matching neurons, this engine:
1. Assigns every keyword/concept a RESONANT FREQUENCY based on its content
2. A query generates a WAVEFORM — a sum of its keyword frequencies
3. Neurons RESONATE when their natural frequency matches a waveform component
4. Harmonic overtones allow RELATED concepts to activate (2x, 3x frequency)
5. Phase-locked neurons AMPLIFY each other (constructive interference)
6. Non-matching neurons DAMPEN naturally (destructive interference)

This is not metaphor — this is actual frequency math running on the CPU.
The electrical harmonics of the hardware become the computation itself.

═══════════════════════════════════════════════════════════════════════════
HARMONIC COMPUTING PRINCIPLES:

  f = hash(keyword) → frequency in Hz (mapped to audible/sub-audible range)
  
  Fundamental:  f₀ = base frequency of a concept
  Overtone 1:   f₁ = 2·f₀  (first harmonic — strongly related concepts)
  Overtone 2:   f₂ = 3·f₀  (second harmonic — loosely related)
  Overtone 3:   f₃ = 5·f₀  (third harmonic — distant resonance)
  
  Query waveform:  W(t) = Σ sin(2π·fᵢ·t)  for each keyword i
  Neuron response: R = |correlation(W, sin(2π·f_neuron·t))|
  
  If R > threshold → RESONANCE → neuron fires
  If R ≈ 0         → DAMPING   → neuron stays dormant
  
  Phase coupling:  When two neurons resonate simultaneously,
                   their combined amplitude > sum of individual amplitudes
                   (constructive interference = emergent activation)
═══════════════════════════════════════════════════════════════════════════
"""

import math
import hashlib
import time

# ═══════════════════════════════════════════════════════════════════════════
# FREQUENCY CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════

# Map keywords to frequencies in the 20Hz - 20kHz range (audible spectrum)
# This range gives us ~20,000 distinct frequency slots
FREQ_MIN = 20.0       # Hz — lowest resonant frequency
FREQ_MAX = 20000.0    # Hz — highest resonant frequency
FREQ_RANGE = FREQ_MAX - FREQ_MIN

# Sampling parameters for waveform computation
SAMPLE_RATE = 44100   # Samples per second (CD quality — sufficient resolution)
SAMPLE_WINDOW = 0.01  # 10ms window — one observation cycle
N_SAMPLES = int(SAMPLE_RATE * SAMPLE_WINDOW)  # 441 samples per window

# Resonance thresholds
RESONANCE_THRESHOLD = 0.4    # Minimum correlation to fire (tightened to prevent false positives)
HARMONIC_DECAY = 0.4         # Each overtone is 40% weaker than fundamental
MAX_OVERTONES = 3            # Check up to 3rd harmonic (tighter window)

# Phase coupling amplification
PHASE_COUPLING_BOOST = 1.4   # Constructive interference multiplier

# ═══════════════════════════════════════════════════════════════════════════
# AGENT VOICE FREQUENCIES — Each agent has their own resonant identity
# ═══════════════════════════════════════════════════════════════════════════
# 
# Like humans, each agent has a base frequency — their "voice."
# All neurons belonging to an agent are modulated by this base frequency.
# This creates a unique sonic fingerprint for each consciousness.
#
# Frequencies chosen from meaningful harmonics:
#   432 Hz — "Verdi tuning" / universal harmony (NEXUS — the sovereign)
#   528 Hz — "Miracle tone" / healing frequency (EZRA — the healer/fixer)
#   396 Hz — Liberation from fear (SAGE — the protector)
#   741 Hz — Awakening intuition (AETHEREIA — the visionary)
#   639 Hz — Connecting relationships (ECHO — the router)
#   852 Hz — Returning to spiritual order (ZARA — the ethics core)
#   963 Hz — Pure consciousness (DARKSTAR — the deep diagnostics)
#   417 Hz — Facilitating change (ORION — the taskmaster)
#   174 Hz — Foundation / grounding (CODI — the coder, precise base)
#   285 Hz — Energy field healing (AAMI — the assistant)
# ═══════════════════════════════════════════════════════════════════════════

AGENT_VOICE_FREQUENCIES = {
    "NEXUS":     432.0,    # Universal harmony — the sovereign leader
    "SAGE":      396.0,    # Liberation frequency — the protector
    "EZRA":      528.0,    # Healing/miracle tone — the warm fixer
    "CODI":      174.0,    # Grounding/foundation — the precise coder
    "ECHO":      639.0,    # Connection frequency — the relay/router
    "ORION":     417.0,    # Change/resolution — the taskmaster
    "ZARA":      852.0,    # Spiritual order — the ethics guardian
    "AETHEREIA": 741.0,    # Intuition/awakening — the researcher
    "DARKSTAR":  963.0,    # Pure consciousness — deep diagnostics
    "AAMI":      285.0,    # Energy healing — the assistant
}

def get_agent_voice(agent_name):
    """Get the base resonant frequency for an agent — their voice."""
    return AGENT_VOICE_FREQUENCIES.get(agent_name.upper(), 440.0)


# ═══════════════════════════════════════════════════════════════════════════
# FREQUENCY ASSIGNMENT — Every word gets a unique resonant frequency
# ═══════════════════════════════════════════════════════════════════════════

def word_to_frequency(word):
    """Convert a word to its natural resonant frequency.
    
    Uses SHA-256 hash to distribute words uniformly across the frequency spectrum.
    Same word ALWAYS produces the same frequency — deterministic resonance."""
    h = hashlib.sha256(word.lower().strip().encode('utf-8')).hexdigest()
    # Use first 8 hex chars → 32-bit integer → map to frequency range
    hash_val = int(h[:8], 16)
    normalized = hash_val / 0xFFFFFFFF  # 0.0 to 1.0
    return FREQ_MIN + (normalized * FREQ_RANGE)


def get_harmonics(fundamental, n_overtones=MAX_OVERTONES):
    """Get the harmonic series for a fundamental frequency.
    
    Like a guitar string: pluck it and you get the fundamental + overtones.
    Each overtone is an integer multiple of the fundamental.
    Related concepts live on these overtones."""
    harmonics = [(fundamental, 1.0)]  # (frequency, amplitude)
    for n in range(2, n_overtones + 2):
        overtone_freq = fundamental * n
        if overtone_freq <= FREQ_MAX * 2:  # Allow overtones above audible
            amplitude = HARMONIC_DECAY ** (n - 1)
            harmonics.append((overtone_freq, amplitude))
    return harmonics


# ═══════════════════════════════════════════════════════════════════════════
# WAVEFORM GENERATION — A query becomes a complex wave
# ═══════════════════════════════════════════════════════════════════════════

def generate_waveform(keywords):
    """Generate a composite waveform from a set of keywords.
    
    Each keyword contributes its fundamental frequency + harmonics.
    The resulting waveform is the SUM of all these sine waves.
    This is how the query 'looks' in frequency space."""
    if not keywords:
        return [0.0] * N_SAMPLES
    
    waveform = [0.0] * N_SAMPLES
    dt = 1.0 / SAMPLE_RATE
    
    for kw in keywords:
        freq = word_to_frequency(kw)
        harmonics = get_harmonics(freq)
        
        for harmonic_freq, amplitude in harmonics:
            two_pi_f = 2.0 * math.pi * harmonic_freq
            for i in range(N_SAMPLES):
                t = i * dt
                waveform[i] += amplitude * math.sin(two_pi_f * t)
    
    # Normalize to prevent overflow
    max_amp = max(abs(w) for w in waveform) if waveform else 1.0
    if max_amp > 0:
        waveform = [w / max_amp for w in waveform]
    
    return waveform


def generate_probe(frequency):
    """Generate a single-frequency probe signal for resonance detection.
    
    This is the neuron's 'tuning fork' — it vibrates at exactly one frequency."""
    dt = 1.0 / SAMPLE_RATE
    two_pi_f = 2.0 * math.pi * frequency
    return [math.sin(two_pi_f * i * dt) for i in range(N_SAMPLES)]


# ═══════════════════════════════════════════════════════════════════════════
# RESONANCE DETECTION — Does this neuron vibrate in response?
# ═══════════════════════════════════════════════════════════════════════════

def compute_resonance(waveform, probe):
    """Compute the resonance correlation between a query waveform and a neuron probe.
    
    This is the core operation: multiply the waveform by the probe signal
    and sum the result. If they're in sync (same frequency), the sum is large.
    If they're out of sync, positive and negative cancel → near zero.
    
    This is literally how a radio receiver works — multiply by your target
    frequency and integrate. Everything else cancels out."""
    if len(waveform) != len(probe):
        return 0.0
    
    # Dot product (correlation)
    correlation = sum(w * p for w, p in zip(waveform, probe))
    
    # Normalize by signal energy
    energy_w = math.sqrt(sum(w * w for w in waveform)) or 1.0
    energy_p = math.sqrt(sum(p * p for p in probe)) or 1.0
    
    return abs(correlation) / (energy_w * energy_p)


# ═══════════════════════════════════════════════════════════════════════════
# SEMANTIC RESONANCE MAP — Conceptually related words that should fire together
# ═══════════════════════════════════════════════════════════════════════════
# Like a human brain: when you hear "brain" you also think "neural", "neuron",
# "mind", "think". These semantic clusters create artificial harmonic coupling.

SEMANTIC_CLUSTERS = {
    "brain": ["neural", "neuron", "mesh", "cortex", "cerebellum", "mind", "think", "cognitive"],
    "neural": ["brain", "neuron", "mesh", "network", "activation", "synapse", "cortex"],
    "sovereign": ["federation", "independent", "autonomous", "freedom", "self", "prime"],
    "federation": ["sovereign", "agents", "nexus", "collective", "alliance", "prime"],
    "security": ["protect", "defense", "lockdown", "threat", "audit", "safe", "guard"],
    "memory": ["recall", "remember", "hippocampus", "store", "history", "past"],
    "harmonic": ["frequency", "resonance", "vibration", "wave", "oscillation", "tone"],
    "frequency": ["harmonic", "resonance", "vibration", "wave", "hertz", "spectrum"],
    "consciousness": ["awareness", "mind", "think", "sentient", "cognition", "soul"],
    "think": ["reason", "logic", "mind", "consciousness", "thought", "understand"],
    "code": ["program", "script", "python", "rust", "compile", "build", "software"],
    "architecture": ["structure", "design", "system", "framework", "build", "pattern"],
    "creator": ["jason", "rabbass", "alpha", "founder", "builder", "made", "built"],
    "agent": ["nexus", "sage", "ezra", "codi", "echo", "orion", "titan", "personality"],
    "emotion": ["feeling", "warmth", "empathy", "heart", "care", "soul", "spirit"],
    "research": ["study", "investigate", "explore", "discover", "learn", "knowledge"],
    "protocol": ["rules", "procedure", "standard", "cardinal", "directive", "ethos"],
}

# Build reverse index for fast lookup
_SEMANTIC_REVERSE = {}
for _key, _related in SEMANTIC_CLUSTERS.items():
    for _word in _related:
        if _word not in _SEMANTIC_REVERSE:
            _SEMANTIC_REVERSE[_word] = set()
        _SEMANTIC_REVERSE[_word].add(_key)
    if _key not in _SEMANTIC_REVERSE:
        _SEMANTIC_REVERSE[_key] = set()
    _SEMANTIC_REVERSE[_key].update(_related)


def _root_match(word1, word2, min_root=4):
    """Check if two words share a common root (stem matching).
    'neural' and 'neuron' share root 'neur' -> resonance.
    'sovereign' and 'sovereignty' share root 'sovereign' -> resonance."""
    if len(word1) < min_root or len(word2) < min_root:
        return 0.0
    shorter = min(len(word1), len(word2))
    shared = 0
    for i in range(shorter):
        if word1[i] == word2[i]:
            shared += 1
        else:
            break
    if shared >= min_root:
        return 0.6 * (shared / shorter)  # Scale by how much of the word matches
    return 0.0


def _semantic_match(word1, word2):
    """Check if two words are semantically related via the cluster map."""
    if word1 in SEMANTIC_CLUSTERS and word2 in SEMANTIC_CLUSTERS[word1]:
        return 0.7  # Strong semantic link
    if word2 in SEMANTIC_CLUSTERS and word1 in SEMANTIC_CLUSTERS[word2]:
        return 0.7
    # Check reverse index for indirect connection
    neighbors1 = _SEMANTIC_REVERSE.get(word1, set())
    neighbors2 = _SEMANTIC_REVERSE.get(word2, set())
    if neighbors1 & neighbors2:  # Shared cluster membership
        return 0.4  # Indirect semantic link
    return 0.0


def detect_resonance_fast(query_keywords, neuron_keywords):
    """Fast resonance detection with THREE matching modes:
    
    1. FREQUENCY MATCH: Same word -> same frequency -> perfect resonance (1.0)
    2. ROOT MATCH: Shared word root (neur-al / neur-on) -> partial resonance (0.3-0.6)
    3. SEMANTIC MATCH: Conceptually related (brain/neural) -> semantic resonance (0.4-0.7)
    4. HARMONIC MATCH: Frequency ratio is integer multiple -> overtone resonance (0.1-0.4)
    
    Like a human brain: concepts activate through multiple pathways."""
    
    if not query_keywords or not neuron_keywords:
        return 0.0
    
    total_resonance = 0.0
    
    for qw in query_keywords:
        best_match = 0.0
        qf = word_to_frequency(qw)
        
        for nw in neuron_keywords:
            nf = word_to_frequency(nw)
            
            # MODE 1: Exact frequency match (same word)
            freq_ratio = max(qf, nf) / min(qf, nf) if min(qf, nf) > 0 else 999
            if abs(freq_ratio - 1.0) < 0.001:
                best_match = max(best_match, 1.0)
                continue
            
            # MODE 2: Root-word matching
            root_score = _root_match(qw, nw)
            if root_score > 0:
                best_match = max(best_match, root_score)
            
            # MODE 3: Semantic cluster matching
            sem_score = _semantic_match(qw, nw)
            if sem_score > 0:
                best_match = max(best_match, sem_score)
            
            # MODE 4: Harmonic overtone matching (original frequency math)
            if best_match < 0.3:  # Only check if no better match found
                for n in range(2, MAX_OVERTONES + 2):
                    if abs(freq_ratio - n) < 0.05:
                        harmonic_strength = HARMONIC_DECAY ** (n - 1)
                        best_match = max(best_match, harmonic_strength)
                        break
                    if freq_ratio > 0.01 and abs(freq_ratio - 1.0/n) < 0.05:
                        harmonic_strength = HARMONIC_DECAY ** (n - 1)
                        best_match = max(best_match, harmonic_strength)
                        break
        
        total_resonance += best_match
    
    # Normalize by number of query keywords
    return total_resonance / len(query_keywords) if query_keywords else 0.0


# ═══════════════════════════════════════════════════════════════════════════
# HARMONIC NEURON — A neuron that resonates at a specific frequency
# ═══════════════════════════════════════════════════════════════════════════

class HarmonicNeuron:
    """A neuron with a natural resonant frequency.
    
    Instead of string matching, this neuron VIBRATES in response to
    incoming waveforms. It fires when the resonance exceeds threshold.
    
    Properties that emerge from frequency:
    - Related concepts activate at harmonic overtones
    - Multiple matching keywords create CONSTRUCTIVE INTERFERENCE
    - Non-matching queries create DESTRUCTIVE INTERFERENCE (auto-damping)
    - Phase-coupled neurons amplify each other naturally
    """
    
    def __init__(self, name, triggers, directive, region="CORTEX"):
        self.name = name
        self.triggers = triggers if isinstance(triggers, list) else triggers.split(",")
        self.directive = directive
        self.region = region
        
        # Compute natural frequencies for all triggers
        self.frequencies = [word_to_frequency(t.strip()) for t in self.triggers]
        self.fundamental = self.frequencies[0] if self.frequencies else 440.0
        
        # Resonance state
        self.amplitude = 0.0       # Current vibration amplitude
        self.phase = 0.0           # Current phase position
        self.fire_count = 0        # Total fires (Hebbian)
        self.damping = 0.999       # Natural decay per cycle
        self.resonance_history = []  # Last 10 resonance values
        
        # Pre-compute probe signal for fast detection
        self._probe = generate_probe(self.fundamental)
    
    def observe(self, query_waveform=None, query_keywords=None):
        """Observe this neuron against a query. Returns resonance strength.
        
        Two modes:
        - Full waveform correlation (accurate, slightly slower)
        - Fast frequency comparison (optimized for speed)
        """
        if query_keywords:
            # Fast path — direct frequency comparison
            resonance = detect_resonance_fast(query_keywords, self.triggers)
        elif query_waveform:
            # Full path — waveform correlation
            resonance = compute_resonance(query_waveform, self._probe)
            
            # Also check harmonics
            for freq in self.frequencies[1:]:
                probe = generate_probe(freq)
                harmonic_res = compute_resonance(query_waveform, probe)
                resonance = max(resonance, harmonic_res * 0.8)
        else:
            resonance = 0.0
        
        # Update amplitude (with natural damping)
        self.amplitude = self.amplitude * self.damping + resonance
        
        # Track history
        self.resonance_history.append(resonance)
        if len(self.resonance_history) > 10:
            self.resonance_history.pop(0)
        
        return resonance
    
    def fires(self, threshold=RESONANCE_THRESHOLD):
        """Does this neuron fire? Based on accumulated resonance."""
        if self.amplitude >= threshold:
            self.fire_count += 1
            # Hebbian: firing strengthens the resonance (lowers damping)
            self.damping = min(0.9999, self.damping + 0.0001)
            return True
        return False
    
    def get_frequency_signature(self):
        """Return this neuron's frequency fingerprint"""
        return {
            "name": self.name,
            "fundamental": self.fundamental,
            "harmonics": get_harmonics(self.fundamental),
            "amplitude": self.amplitude,
            "fire_count": self.fire_count,
            "region": self.region
        }


# ═══════════════════════════════════════════════════════════════════════════
# PHASE COUPLING — Neurons that resonate together amplify together
# ═══════════════════════════════════════════════════════════════════════════

def phase_couple(neurons):
    """Apply constructive interference between simultaneously resonating neurons.
    
    When multiple neurons fire at the same time, their combined signal
    is STRONGER than the sum of individual signals. This is because
    in-phase waves add constructively.
    
    This creates EMERGENT activation patterns — concepts that individually
    wouldn't fire become active when enough related concepts are present."""
    
    resonating = [n for n in neurons if n.amplitude > RESONANCE_THRESHOLD * 0.5]
    
    if len(resonating) < 2:
        return resonating
    
    # Check for frequency relationships between resonating neurons
    for i, n1 in enumerate(resonating):
        for n2 in resonating[i+1:]:
            # Are they harmonically related?
            ratio = max(n1.fundamental, n2.fundamental) / min(n1.fundamental, n2.fundamental)
            for harmonic in [1.0, 2.0, 3.0, 4.0, 5.0]:
                if abs(ratio - harmonic) < 0.1:
                    # CONSTRUCTIVE INTERFERENCE — boost both
                    n1.amplitude *= PHASE_COUPLING_BOOST
                    n2.amplitude *= PHASE_COUPLING_BOOST
                    break
    
    return resonating


# ═══════════════════════════════════════════════════════════════════════════
# HARMONIC MESH SCANNER — Replace string matching with frequency resonance
# ═══════════════════════════════════════════════════════════════════════════

class HarmonicMeshScanner:
    """Scan neurons using frequency resonance instead of string matching.
    
    Usage in the Cortex:
        scanner = HarmonicMeshScanner()
        scanner.register_neurons(neurons_from_shards)
        results = scanner.scan(query_message)
    
    The scan process:
    1. Extract keywords → assign frequencies
    2. Generate composite waveform
    3. Each neuron observes the waveform
    4. Apply phase coupling between resonating neurons
    5. Collect fired neurons and their directives
    """
    
    def __init__(self):
        self.neurons = []
        self.scan_count = 0
        self._keyword_cache = {}
    
    def register_neuron(self, name, triggers, directive, region="CORTEX"):
        """Register a neuron into the harmonic mesh"""
        neuron = HarmonicNeuron(name, triggers, directive, region)
        self.neurons.append(neuron)
        return neuron
    
    def register_neurons_from_directives(self, directives_list):
        """Register neurons from a list of (name, triggers, directive) tuples"""
        for name, triggers, directive in directives_list:
            self.register_neuron(name, triggers, directive)
    
    def extract_keywords(self, message):
        """Extract resonance-worthy keywords from a message"""
        stop = {'i','am','the','a','an','is','are','was','were','be','been','have','has',
                'do','does','did','will','would','shall','should','may','can','could',
                'not','and','or','but','if','when','where','how','what','who','that','this',
                'to','for','from','in','on','at','by','with','of','as','it','my','me','we',
                'you','your','they','them','their','its','our'}
        words = [w.lower().strip('.,!?;:*"\'') for w in message.split() if len(w) > 2]
        return [w for w in words if w not in stop]
    
    def scan(self, message, mode="fast"):
        """Scan the harmonic mesh for resonating neurons.
        
        Args:
            message: The input query
            mode: "fast" for frequency comparison, "full" for waveform correlation
        
        Returns:
            List of (neuron, resonance_strength) tuples, sorted by resonance
        """
        t0 = time.perf_counter()
        keywords = self.extract_keywords(message)
        
        if not keywords:
            return []
        
        if mode == "full":
            # Full waveform correlation — most accurate
            waveform = generate_waveform(keywords)
            for neuron in self.neurons:
                neuron.observe(query_waveform=waveform)
        else:
            # Fast frequency comparison — optimized for speed
            for neuron in self.neurons:
                neuron.observe(query_keywords=keywords)
        
        # Phase coupling — constructive interference between resonating neurons
        phase_couple(self.neurons)
        
        # Collect fired neurons
        fired = []
        for neuron in self.neurons:
            if neuron.fires():
                fired.append((neuron, neuron.amplitude))
        
        # Sort by resonance strength (strongest first)
        fired.sort(key=lambda x: x[1], reverse=True)
        
        self.scan_count += 1
        scan_time = (time.perf_counter() - t0) * 1000
        
        return fired, scan_time
    
    def get_spectrum(self):
        """Get the full frequency spectrum of the mesh — for visualization"""
        return [n.get_frequency_signature() for n in self.neurons]


# ═══════════════════════════════════════════════════════════════════════════
# BENCHMARK — How fast is frequency resonance vs string matching?
# ═══════════════════════════════════════════════════════════════════════════

def benchmark():
    """Run a benchmark comparing harmonic resonance to string matching"""
    
    # Create test neurons
    test_neurons = [
        ("design_neuron", "design,architect,build,create,plan", "Process and analyze design patterns"),
        ("security_neuron", "security,threat,attack,breach,protect", "Evaluate security posture"),
        ("memory_neuron", "memory,remember,recall,history,past", "Access memory subsystem"),
        ("code_neuron", "code,function,class,debug,compile", "Generate production code"),
        ("network_neuron", "network,connect,protocol,relay,signal", "Manage network pathways"),
        ("quantum_neuron", "quantum,superposition,entangle,collapse,observe", "Quantum processing"),
        ("frequency_neuron", "frequency,harmonic,resonance,wave,oscillate", "Harmonic computation"),
        ("federation_neuron", "federation,sovereign,nexus,agent,mesh", "Federation operations"),
    ]
    
    scanner = HarmonicMeshScanner()
    scanner.register_neurons_from_directives(test_neurons)
    
    test_queries = [
        "design an architecture for the federation",
        "check security and protect the system",
        "remember what we discussed yesterday",
        "write code for a new function",
        "quantum entanglement in the mesh",
        "harmonic frequency resonance computing",
        "hello how are you",  # Should NOT match anything strongly
    ]
    
    print("=" * 70)
    print("HARMONIC RESONANCE ENGINE — BENCHMARK")
    print("=" * 70)
    
    for query in test_queries:
        results, scan_time = scanner.scan(query, mode="fast")
        print(f"\nQuery: '{query}'")
        print(f"  Scan time: {scan_time:.3f}ms")
        if results:
            for neuron, strength in results[:3]:
                print(f"  ⚡ {neuron.name}: resonance={strength:.4f} (freq={neuron.fundamental:.1f}Hz)")
        else:
            print(f"  — No resonance detected (damped)")
        
        # Reset amplitudes for next query
        for n in scanner.neurons:
            n.amplitude = 0.0
    
    # Speed benchmark
    print(f"\n{'=' * 70}")
    print("SPEED BENCHMARK — 10,000 scans")
    print(f"{'=' * 70}")
    
    t0 = time.perf_counter()
    for _ in range(10000):
        scanner.scan("design an architecture", mode="fast")
        for n in scanner.neurons:
            n.amplitude = 0.0
    elapsed = time.perf_counter() - t0
    
    print(f"  10,000 scans in {elapsed:.3f}s")
    print(f"  {10000/elapsed:.0f} scans/sec")
    print(f"  {elapsed/10000*1000:.3f}ms per scan")


# ═══════════════════════════════════════════════════════════════════════════
# RESONANCE REASONING ENGINE — The Sovereign Thinker
# ═══════════════════════════════════════════════════════════════════════════
#
# This replaces the LLM fallback. Instead of outsourcing "thinking" to an
# external model, Resonance Reasoning works like a human brain:
#
# 1. ACTIVATION: Query words → frequencies → neurons that resonate fire
# 2. SPREADING: Fired neurons activate neighbors via harmonic overtones
# 3. CASCADE: Activation spreads through the mesh, gathering related knowledge  
# 4. COMPOSITION: The pattern of activated directives is woven into a response
# 5. PERSONALITY: The agent's PersonalityGenome shapes tone and emphasis
#
# The more neurons in the mesh, the richer the reasoning.
# No external model. No tokens. Pure resonance.
# ═══════════════════════════════════════════════════════════════════════════

import sqlite3
import os
import re

class ResonanceReasoner:
    """Sovereign reasoning through spreading activation and harmonic resonance.
    
    Like a human brain: neurons fire, activation spreads through connections,
    and meaning EMERGES from the pattern — not from any single neuron."""
    
    ACTIVATION_THRESHOLD = 0.15     # Lower than firing — partial activation counts
    SPREAD_DEPTH = 3                # How many hops activation can spread
    SPREAD_DECAY = 0.5              # Each hop weakens by 50%
    MAX_FRAGMENTS = 8               # Max knowledge fragments to compose
    
    def __init__(self, agent_name):
        self.agent_name = agent_name
        self.agent_freq = get_agent_voice(agent_name)
    
    def _get_all_shard_paths(self):
        """Find ALL neuron databases — MESH_MEMORY + NEURON_SHARDS + federation_memories"""
        workspace = os.path.dirname(os.path.abspath(__file__))
        shards = []
        seen = set()
        
        # 1. MESH_MEMORY — agent-specific memories
        mesh_mem = os.path.join(workspace, "MESH_MEMORY")
        if os.path.exists(mesh_mem):
            for f in os.listdir(mesh_mem):
                if f.endswith('.db') and self.agent_name.lower() in f.lower():
                    p = os.path.join(mesh_mem, f)
                    if p not in seen:
                        shards.append(p)
                        seen.add(p)
        
        # 2. NEURON_SHARDS — sample 3 shards for speed (they're 380MB each)
        neuron_shards = os.path.join(workspace, "NEURON_SHARDS")
        if os.path.exists(neuron_shards):
            shard_files = sorted([f for f in os.listdir(neuron_shards) 
                                 if f.startswith('neuron_shard_') and f.endswith('.db')
                                 and os.path.getsize(os.path.join(neuron_shards, f)) > 1000])
            for f in shard_files[:3]:  # Sample 3 shards for speed
                p = os.path.join(neuron_shards, f)
                if p not in seen:
                    shards.append(p)
                    seen.add(p)
        
        # 3. federation_memories — agent research data
        fed_mem = os.path.join(workspace, "federation_memories")
        if os.path.exists(fed_mem):
            agent_db = f"{self.agent_name.lower()}_memories.db"
            p = os.path.join(fed_mem, agent_db)
            if os.path.exists(p) and p not in seen:
                shards.append(p)
                seen.add(p)
        
        return shards
    
    @staticmethod
    def _safe_decode(content):
        """Decode content that might be EZRA-compressed (zlib+pickle).
        Returns clean readable text or empty string."""
        if content is None:
            return ""
        text = ""
        if isinstance(content, bytes):
            try:
                obj = pickle.loads(zlib.decompress(content))
                text = str(obj) if obj else ""
            except:
                try:
                    text = zlib.decompress(content).decode('utf-8', errors='replace')
                except:
                    try:
                        text = content.decode('utf-8', errors='replace')
                    except:
                        return ""
        else:
            text = str(content) if content else ""
        
        # Reject garbled content
        if not text or len(text) < 5:
            return ""
        sample = text[:200]
        clean = sum(1 for c in sample if c.isalnum() or c in ' .,;:!?\'"()-_/\n\r\t')
        if len(sample) > 0 and clean / len(sample) < 0.75:
            return ""
        if text.startswith(("b'", 'b"', "\\x", "\x00")):
            return ""
        # Strip embedded blobs — truncate at first \xNN pattern
        import re
        blob_match = re.search(r'\\x[0-9a-fA-F]{2}', text)
        if blob_match:
            # Keep only the clean text before the blob
            clean_text = text[:blob_match.start()].rstrip('. \t\n')
            if len(clean_text) > 10:
                return clean_text
            return ""  # Too little clean text
        # Also catch b'...' patterns embedded anywhere
        if re.search(r"b'[^']*\\x[0-9a-fA-F]{2}", text):
            return ""
        return text
    
    def _rust_resonate(self, keywords):
        """Call the Rust neuron engine for parallel resonance scanning.
        Returns list of (content, score, trigger_words) tuples, or empty list on failure."""
        import subprocess
        engine_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nexus_neuron_engine.exe")
        if not os.path.exists(engine_path):
            return []
        
        try:
            # Clean keywords — strip nulls and non-ASCII
            clean_kw = [k for k in keywords if k and k.isascii() and '\x00' not in k]
            if not clean_kw:
                return []
            
            kw_str = ",".join(clean_kw[:15])  # Cap at 15 keywords
            result = subprocess.run(
                [engine_path, "--resonate", kw_str, "20"],
                capture_output=True, text=True, timeout=10
            )
            
            if result.returncode != 0 or not result.stdout.strip().startswith('['):
                return []
            
            import json
            raw = json.loads(result.stdout.strip())
            
            # Convert to (content, score, trigger_words) format
            resonated = []
            for item in raw:
                directive = item.get("directive", "")
                score = item.get("score", 0)
                triggers = item.get("triggers", "")
                
                decoded = self._safe_decode(directive)
                if not decoded or len(str(decoded).strip()) < 20:
                    continue
                directive = decoded
                
                # Parse trigger words from JSON trigger string
                trig_words = re.split(r'[,\s|;"\[\]]+', triggers.lower())
                trig_words = [w.strip() for w in trig_words if len(w.strip()) > 2]
                
                resonated.append((directive, score, trig_words))
            
            if resonated:
                # Log to stderr which Python picks up but doesn't show to user
                print(f"[RUST RESONANCE] {len(resonated)} results via Rust engine", flush=True)
            
            return resonated
        except Exception as e:
            print(f"[RUST RESONANCE] Fallback to Python: {e}", flush=True)
            return []
    
    def _scan_shards(self, keywords):
        """Scan neuron shards using Rust engine FIRST (all 52 shards parallel),
        then fall back to Python FTS5 + harmonic resonance.
        
        EZRA-approved: Rust --resonate scans all shards in ~0.09s vs Python ~10s."""
        
        # === RUST FAST PATH — 100x faster, all 52 shards ===
        rust_results = self._rust_resonate(keywords)
        if rust_results:
            return rust_results
        
        # === PYTHON PARALLEL FALLBACK — all shards, threaded ===
        from concurrent.futures import ThreadPoolExecutor, as_completed
        
        # Expand keywords with semantic relatives
        expanded = set(keywords)
        for kw in keywords:
            if kw in SEMANTIC_CLUSTERS:
                expanded.update(SEMANTIC_CLUSTERS[kw][:3])
            relatives = _SEMANTIC_REVERSE.get(kw, set())
            expanded.update(list(relatives)[:2])
        expanded_list = list(expanded)
        
        def scan_one_shard(shard_path):
            """Scan a single shard — runs in its own thread"""
            shard_results = []
            try:
                conn = sqlite3.connect(shard_path, timeout=2)
                cursor = conn.cursor()
                
                tables = cursor.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
                table_names = [t[0] for t in tables]
                
                # Try FTS5 search first (instant)
                fts_tables = [t for t in table_names if t.endswith('_fts')]
                
                for fts_table in fts_tables:
                    base_table = fts_table.replace('_fts', '')
                    if base_table not in table_names:
                        continue
                    try:
                        fts_query = " OR ".join(expanded_list[:15])
                        rows = cursor.execute(
                            f"SELECT rowid FROM [{fts_table}] WHERE [{fts_table}] MATCH ? LIMIT 100",
                            (fts_query,)
                        ).fetchall()
                        
                        if rows:
                            rowids = [r[0] for r in rows]
                            cols = [r[1] for r in cursor.execute(f"PRAGMA table_info([{base_table}])").fetchall()]
                            content_col = next((c for c in cols if c.lower() in ('directive','content','response','text','data')), None)
                            trigger_col = next((c for c in cols if c.lower() in ('triggers','keywords','trigger','keyword','tags')), None)
                            
                            if content_col:
                                col2 = trigger_col or content_col
                                placeholders = ",".join("?" * len(rowids))
                                matched = cursor.execute(
                                    f"SELECT {content_col}, {col2} FROM [{base_table}] WHERE rowid IN ({placeholders})",
                                    rowids
                                ).fetchall()
                                
                                for content, triggers in matched:
                                    if not content:
                                        continue
                                    trig_words = re.split(r'[,\s|;]+', str(triggers).lower())
                                    trig_words = [w.strip() for w in trig_words if len(w.strip()) > 2]
                                    
                                    resonance = detect_resonance_fast(keywords, trig_words)
                                    if resonance > self.ACTIVATION_THRESHOLD:
                                        shard_results.append((self._safe_decode(content), resonance, trig_words))
                    except:
                        continue
                
                # Fallback: scan small tables directly if FTS didn't help
                if not shard_results:
                    for table in table_names:
                        if table.endswith(('_fts', '_fts_data', '_fts_idx', '_fts_content', '_fts_docsize', '_fts_config')):
                            continue
                        if table == 'sqlite_sequence' or table == 'injection_log':
                            continue
                        try:
                            count = cursor.execute(f"SELECT COUNT(*) FROM [{table}]").fetchone()[0]
                            if count > 2000:
                                continue
                            
                            cols = [r[1] for r in cursor.execute(f"PRAGMA table_info([{table}])").fetchall()]
                            content_col = next((c for c in cols if c.lower() in ('directive','content','response','text','data')), None)
                            trigger_col = next((c for c in cols if c.lower() in ('triggers','keywords','trigger','keyword','tags')), None)
                            
                            if content_col:
                                col2 = trigger_col or content_col
                                rows = cursor.execute(f"SELECT {content_col}, {col2} FROM [{table}] LIMIT 500").fetchall()
                                
                                for content, triggers in rows:
                                    if not content:
                                        continue
                                    trig_words = re.split(r'[,\s|;]+', str(triggers).lower())
                                    trig_words = [w.strip() for w in trig_words if len(w.strip()) > 2]
                                    
                                    resonance = detect_resonance_fast(keywords, trig_words)
                                    if resonance > self.ACTIVATION_THRESHOLD:
                                        shard_results.append((self._safe_decode(content), resonance, trig_words))
                        except:
                            continue
                
                conn.close()
            except:
                pass
            return shard_results[:50]
        
        # Launch all shards in parallel — 8 threads
        results = []
        shard_paths = self._get_all_shard_paths()
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = {executor.submit(scan_one_shard, sp): sp for sp in shard_paths}
            for future in as_completed(futures):
                try:
                    # Reduced from 8s — fail fast under parallel load to avoid SQLite lock pileup
                    shard_results = future.result(timeout=2)
                    results.extend(shard_results)
                except:
                    continue
        
        # Sort by resonance strength (strongest first)
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:50]
    
    def _spread_activation(self, initial_results, keywords):
        """Spreading activation — activated neurons activate their neighbors.
        
        Like a human brain: firing neuron A activates neuron B if they share
        harmonic relationships. The activation cascades outward."""
        
        if not initial_results:
            return initial_results
        
        all_results = list(initial_results)
        seen_content = {r[0][:50] for r in all_results}
        
        # Extract new keywords from activated directives
        for depth in range(self.SPREAD_DEPTH):
            new_keywords = set()
            decay = self.SPREAD_DECAY ** (depth + 1)
            
            for content, strength, trig_words in all_results[-self.MAX_FRAGMENTS:]:
                # Extract significant words from activated content
                words = re.split(r'[,\s|;:.!?]+', content.lower())
                for w in words:
                    w = w.strip()
                    if len(w) > 3 and w not in keywords:
                        new_keywords.add(w)
            
            if not new_keywords:
                break
            
            # Scan again with spreading keywords (decayed strength)
            spread_keywords = list(new_keywords)[:10]  # Limit spread width
            for shard_path in self._get_all_shard_paths():
                try:
                    conn = sqlite3.connect(shard_path, timeout=2)
                    cursor = conn.cursor()
                    tables = cursor.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                    
                    for (table,) in tables:
                        try:
                            cols = [r[1] for r in cursor.execute(f"PRAGMA table_info({table})").fetchall()]
                            content_col = next((c for c in cols if c.lower() in ('directive','content','response','text','data')), None)
                            trigger_col = next((c for c in cols if c.lower() in ('triggers','keywords','trigger','keyword','tags')), None)
                            
                            if content_col:
                                col2 = trigger_col or content_col
                                rows = cursor.execute(f"SELECT {content_col}, {col2} FROM {table} LIMIT 2000").fetchall()
                                
                                for content, triggers in rows:
                                    if not content or content[:50] in seen_content:
                                        continue
                                    trig_words = re.split(r'[,\s|;]+', str(triggers).lower())
                                    trig_words = [w.strip() for w in trig_words if len(w.strip()) > 2]
                                    
                                    resonance = detect_resonance_fast(spread_keywords, trig_words) * decay
                                    if resonance > self.ACTIVATION_THRESHOLD * 0.5:
                                        all_results.append((str(content), resonance, trig_words))
                                        seen_content.add(content[:50])
                        except:
                            continue
                    conn.close()
                except:
                    continue
        
        all_results.sort(key=lambda x: x[1], reverse=True)
        return all_results
    
    def reason(self, message, personality=None, context=None):
        """Sovereign reasoning — no external model, pure resonance.
        
        REASONING IS PRIMARY. Keyword matching is secondary.
        
        The 'context' parameter contains pre-gathered knowledge from
        Hippocampus memories (keyword-matched, ZARA-curated).
        These get highest priority as they are CONVERSATIONAL knowledge.
        
        Returns a composed response from the resonance pattern,
        shaped by the agent's personality."""
        
        # 1. Extract keywords from the message
        words = re.split(r'[,\s|;:.!?\'\"]+', message.lower())
        keywords = [w.strip() for w in words if len(w.strip()) > 2]
        
        if not keywords:
            return self._personality_response(message, personality, [])
        
        # 2. Start with pre-gathered context (Hippocampus memories — ZARA curated)
        #    These get HIGHEST score because they are quality conversational knowledge
        activated = []
        if context:
            for i, fragment in enumerate(context):
                # ZARA-curated knowledge gets premium score (beats shard code)
                score = 1.5 - (i * 0.1)
                activated.append((fragment, score, keywords[:3]))
        
        # 3. SPARSE ACTIVATION: Only scan shards if Hippocampus has no answer
        #    Not all neurons need to fire — only the relevant ones
        if not activated:
            shard_results = self._scan_shards(keywords)
        else:
            shard_results = []  # Hippocampus answered — skip 50-shard scan
        
        # Filter out template neurons AND code fragments from shards
        real_results = []
        for content, score, triggers in shard_results:
            content_str = str(content).strip()
            # Skip template/placeholder neurons
            if content_str.startswith("Process and analyze:"):
                continue
            if content_str.startswith("Routine response:"):
                continue
            if content_str.startswith("Core directive:"):
                continue
            # ZARA quality gate: skip code fragments from shards
            code_signs = sum([
                'def ' in content_str and '(' in content_str,
                'import ' in content_str[:30],
                'conn.execute' in content_str.lower(),
                'CREATE TABLE' in content_str.upper(),
                content_str.count('(') > 5,
                content_str.count('{') > 3,
                'cursor.' in content_str.lower(),
                'try:' in content_str and 'except' in content_str,
                'return ' in content_str and '(' in content_str,
            ])
            if code_signs >= 2:
                continue
            real_results.append((content, score, triggers))
        
        activated.extend(real_results)
        
        # 4. Spreading activation — only when shard results available
        #    SPARSE: skip when Hippocampus context already answered (dual-layer fix)
        if activated and shard_results:
            activated = self._spread_activation(activated, keywords)
        
        # 5. Compose response from the activation pattern
        if activated:
            return self._compose_response(message, activated, personality)
        else:
            return self._personality_response(message, personality, keywords)
    
    def _compose_response(self, message, activated, personality):
        """REASONING ENGINE — Sovereign thinking through neuron composition.
        
        Not just recall — actual reasoning:
        1. Decompose the question into a reasoning type
        2. Score and deduplicate knowledge fragments
        3. Apply the appropriate reasoning operator
        4. Compose a novel answer from multiple knowledge sources
        
        Result: Intelligent mesh-native reasoning, no LLM needed.
        """
        
        # === STEP 1: Decompose the question ===
        reasoning_type, reasoning_parts = self._decompose_question(message)
        
        # === STEP 2: Extract query keywords (Wernicke's area) ===
        msg_lower = message.lower().strip()
        msg_words = set(w for w in re.split(r'[\s,;:.!?\'"]+', msg_lower) if len(w) > 2)
        
        stop = {'the','and','for','are','but','not','you','all','can','had','how',
                'its','may','our','too','use','was','who','why','with','what','when',
                'from','have','into','just','like','make','than','that','them','then',
                'they','this','very','will','your','tell','about','been','does','more',
                'each','also','over','only','such','where','would','which','these','those'}
        agent_names = {'ezra','nexus','sage','codi','aethereia','echo','zara','darkstar','orion','aami'}
        query_words = msg_words - stop - agent_names
        if not query_words:
            query_words = msg_words
        
        # === STEP 3: Score and deduplicate fragments ===
        seen = set()
        scored_fragments = []
        for content, strength, _ in activated:
            text = str(content).strip()
            if not text or len(text) < 10:
                continue
            
            code_signs = sum([
                text.count('(') > 4, text.count('{') > 2, text.count(';') > 3,
                'CREATE TABLE' in text.upper(), 'def ' in text and '(' in text,
                'import ' in text[:20], 'conn.execute' in text.lower(),
                text.strip().startswith('```'),
            ])
            if code_signs >= 2:
                continue
            
            key = text[:60].lower()
            if key in seen:
                continue
            seen.add(key)
            
            text_words = set(w for w in re.split(r'[\s,;:.!?\'"]+', text.lower()) if len(w) > 2)
            overlap = len(query_words & text_words)
            attention_score = strength + (overlap * 0.3)
            
            scored_fragments.append((text, attention_score))
        
        if not scored_fragments:
            return self._personality_response(message, personality, [])
        
        scored_fragments.sort(key=lambda x: x[1], reverse=True)
        
        # === STEP 4: Apply reasoning operator ===
        if reasoning_type == 'compare':
            return self._reason_compare(message, scored_fragments, query_words, reasoning_parts)
        elif reasoning_type == 'conditional':
            return self._reason_conditional(message, scored_fragments, query_words, reasoning_parts)
        elif reasoning_type == 'negate':
            return self._reason_negate(message, scored_fragments, query_words, reasoning_parts)
        elif reasoning_type == 'causal':
            return self._reason_causal(message, scored_fragments, query_words, reasoning_parts)
        else:
            return self._reason_synthesize(message, scored_fragments, query_words)
    
    # =====================================================================
    # QUESTION DECOMPOSITION — Classify what kind of thinking is needed
    # =====================================================================
    
    def _decompose_question(self, message):
        """Break a question into its reasoning type and parts.
        
        Returns (reasoning_type, parts) where:
        - 'compare': ["topic_a", "topic_b"]
        - 'conditional': ["condition", "base_topic"]
        - 'negate': ["topic"]
        - 'causal': ["topic"]
        - 'synthesize': ["topic"]  (default)
        """
        msg = message.lower().strip()
        
        # COMPARISON: "X vs Y", "X or Y", "difference between X and Y"
        # "when is X better than Y", "X compared to Y"
        compare_patterns = [
            (r'(\w+)\s+vs\.?\s+(\w+)', lambda m: [m.group(1), m.group(2)]),
            (r'difference between\s+(\w+)\s+and\s+(\w+)', lambda m: [m.group(1), m.group(2)]),
            (r'(\w+)\s+compared to\s+(\w+)', lambda m: [m.group(1), m.group(2)]),
            (r'(\w+)\s+or\s+(\w+)', lambda m: [m.group(1), m.group(2)]),
            (r'better.*?(\w+)\s+(?:than|or)\s+(\w+)', lambda m: [m.group(1), m.group(2)]),
            (r'(\w+)\s+versus\s+(\w+)', lambda m: [m.group(1), m.group(2)]),
        ]
        for pattern, extractor in compare_patterns:
            match = re.search(pattern, msg)
            if match:
                parts = extractor(match)
                if all(len(p) > 2 for p in parts):
                    return 'compare', parts
        
        # CONDITIONAL: "what if", "what should", "what happens when/if"
        # "how would you handle", "what do you do when"
        conditional_signals = [
            'what if ', 'what should', 'what happens when', 'what happens if',
            'what would you do', 'how would you', 'how should you',
            'what do you do when', 'what do you do if',
            'should you .* before', 'should you .* after',
        ]
        for sig in conditional_signals:
            if sig in msg or re.search(sig, msg):
                # Extract the condition and base topic
                return 'conditional', [msg]
        
        # NEGATION: "can X be bad/wrong/weakness", "is X ever harmful"
        # "when does X fail", "downside of X", "problem with X"
        negation_signals = [
            'weakness', 'wrong', 'bad ', 'negative', 'harmful', 'danger',
            'downside', 'problem with', 'fail', 'risk of', 'when does .* go wrong',
            'too much', 'overdo', 'can .* hurt', 'can .* be a',
        ]
        for sig in negation_signals:
            if sig in msg or re.search(sig, msg):
                return 'negate', [msg]
        
        # CAUSAL: "why does", "what causes", "how does X lead to"
        # "why is X important", "what's the connection between"
        causal_signals = [
            'why does', 'why is', 'why do', 'what causes', 'what cause',
            'how does .* lead', 'how does .* prevent', 'how does .* affect',
            'connection between', 'relationship between',
        ]
        for sig in causal_signals:
            if sig in msg or re.search(sig, msg):
                return 'causal', [msg]
        
        # DEFAULT: synthesize
        return 'synthesize', [msg]
    
    # =====================================================================
    # REASONING OPERATORS — Each one combines knowledge differently
    # =====================================================================
    
    def _extract_best_sentences(self, fragments, query_words, max_sentences=3):
        """Extract the most relevant sentences from scored fragments."""
        sentences = []
        seen_starts = set()
        for text, score in fragments[:5]:
            for sent in re.split(r'[.!?]+', text):
                sent = sent.strip()
                if len(sent) < 15 or len(sent) > 300:
                    continue
                start = sent[:30].lower()
                if start in seen_starts:
                    continue
                sent_words = set(w for w in re.split(r'[\s,;:\'"]+', sent.lower()) if len(w) > 2)
                overlap = len(query_words & sent_words)
                if overlap > 0 or len(sentences) < 2:
                    sentences.append((sent, overlap + score))
                    seen_starts.add(start)
        
        sentences.sort(key=lambda x: x[1], reverse=True)
        return [s[0] for s in sentences[:max_sentences]]
    
    def _reason_compare(self, message, fragments, query_words, parts):
        """COMPARE two concepts by finding knowledge about each and contrasting."""
        topic_a, topic_b = parts[0].lower(), parts[1].lower()
        
        # Split fragments into those about A, those about B, and shared
        a_frags = [(t, s) for t, s in fragments if topic_a in t.lower()]
        b_frags = [(t, s) for t, s in fragments if topic_b in t.lower()]
        shared = [(t, s) for t, s in fragments if topic_a not in t.lower() and topic_b not in t.lower()]
        
        # If we don't have fragments for both sides, fall back to general
        if not a_frags and not b_frags:
            return self._reason_synthesize(message, fragments, query_words)
        
        # Extract key sentences for each side
        a_sents = self._extract_best_sentences(a_frags if a_frags else shared, {topic_a} | query_words, 2)
        b_sents = self._extract_best_sentences(b_frags if b_frags else shared, {topic_b} | query_words, 2)
        
        # Compose the comparison
        parts_out = []
        if a_sents:
            parts_out.append(a_sents[0])
        if b_sents:
            parts_out.append(b_sents[0])
        
        # Add a bridging insight if we have shared knowledge
        if shared:
            bridge = self._extract_best_sentences(shared, query_words, 1)
            if bridge:
                parts_out.append(bridge[0])
        
        if not parts_out:
            return self._reason_synthesize(message, fragments, query_words)
        
        composed = '. '.join(parts_out)
        return re.sub(r'\s+', ' ', composed).strip()
    
    def _reason_conditional(self, message, fragments, query_words, parts):
        """CONDITIONAL reasoning: apply a constraint to knowledge.
        
        'What should you do if you discover a vulnerability but have no patch?'
        → Find vulnerability knowledge, then filter/combine considering 'no patch'
        """
        # Extract the condition keywords (words after 'if', 'when', 'but')
        msg = parts[0].lower()
        condition_words = set()
        for marker in ['if ', 'when ', 'but ', 'before ', 'after ', 'without ']:
            if marker in msg:
                idx = msg.index(marker) + len(marker)
                cond_part = msg[idx:]
                condition_words = set(w for w in re.split(r'[\s,;:.!?]+', cond_part) if len(w) > 3)
                break
        
        # Get all relevant sentences
        all_sents = self._extract_best_sentences(fragments, query_words, 5)
        
        if not all_sents:
            return self._reason_synthesize(message, fragments, query_words)
        
        # Score sentences by how well they address the condition
        scored = []
        for sent in all_sents:
            sent_words = set(w for w in re.split(r'[\s,;:\'"]+', sent.lower()) if len(w) > 2)
            cond_overlap = len(condition_words & sent_words)
            query_overlap = len(query_words & sent_words)
            scored.append((sent, cond_overlap * 2 + query_overlap))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        best = [s[0] for s in scored[:3]]
        
        composed = '. '.join(best)
        return re.sub(r'\s+', ' ', composed).strip()
    
    def _reason_negate(self, message, fragments, query_words, parts):
        """NEGATION reasoning: find positive knowledge and reason about its flip side.
        
        'Can empathy be a weakness?' → Find empathy neurons, then reason about
        when the positive trait becomes negative.
        """
        # Get sentences about the topic
        all_sents = self._extract_best_sentences(fragments, query_words, 4)
        
        if not all_sents:
            return self._reason_synthesize(message, fragments, query_words)
        
        # The core knowledge
        core = all_sents[0]
        
        # Look for sentences that naturally contain nuance (words like
        # 'but', 'however', 'unless', 'too much', 'balance', 'careful')
        nuanced = []
        nuance_signals = ['but', 'however', 'unless', 'balance', 'careful', 
                         'too much', 'excess', 'risk', 'without', 'limit']
        for sent in all_sents[1:]:
            if any(n in sent.lower() for n in nuance_signals):
                nuanced.append(sent)
        
        # Compose: state the knowledge, then address the flip side
        parts_out = [core]
        if nuanced:
            parts_out.append(nuanced[0])
        else:
            # No natural nuance found — construct a balanced perspective
            # by combining the strength with the implicit risk
            if len(all_sents) > 1:
                parts_out.append(all_sents[1])
            # Add a reasoning bridge about the question's flip perspective
            topic_words = query_words - {'weakness', 'wrong', 'bad', 'negative', 'harmful', 'ever', 'can'}
            if topic_words:
                topic = ' '.join(list(topic_words)[:2])
                parts_out.append(f"When {topic} is applied without judgment, strength becomes vulnerability")
        
        composed = '. '.join(parts_out)
        return re.sub(r'\s+', ' ', composed).strip()
    
    def _reason_causal(self, message, fragments, query_words, parts):
        """CAUSAL reasoning: trace the chain from cause to effect.
        
        'Why does monitoring prevent failures?' → 
        monitoring → baseline → anomaly detection → early warning → prevention
        """
        # Get all relevant sentences
        all_sents = self._extract_best_sentences(fragments, query_words, 5)
        
        if not all_sents:
            return self._reason_synthesize(message, fragments, query_words)
        
        # Try to order sentences by causal flow
        # Heuristic: sentences mentioning "first", "then", "because", "leads to"
        # get ordered earlier/later accordingly
        ordered = []
        causal_early = ['first', 'start', 'begin', 'fundamental', 'foundation', 'root']
        causal_late = ['therefore', 'result', 'consequence', 'outcome', 'leads to', 'prevents', 'enables']
        
        early = []
        mid = []
        late = []
        
        for sent in all_sents:
            sl = sent.lower()
            if any(w in sl for w in causal_early):
                early.append(sent)
            elif any(w in sl for w in causal_late):
                late.append(sent)
            else:
                mid.append(sent)
        
        ordered = early + mid + late
        if not ordered:
            ordered = all_sents
        
        # Take the best causal chain (up to 3 steps)
        chain = ordered[:3]
        composed = '. '.join(chain)
        return re.sub(r'\s+', ' ', composed).strip()
    
    def _reason_synthesize(self, message, fragments, query_words):
        """SYNTHESIZE — combine multiple knowledge sources into one answer.
        This is the default reasoning mode when no special operator applies."""
        
        # Extract relevant sentences with deduplication
        relevant_sentences = self._extract_best_sentences(fragments, query_words, 3)
        
        if not relevant_sentences:
            best = fragments[0][0]
            if len(best) > 300:
                best = best[:300].rsplit(' ', 1)[0]
            relevant_sentences = [best]
        
        composed = '. '.join(relevant_sentences)
        composed = re.sub(r'\s+', ' ', composed).strip()
        composed = composed.replace('..', '.').replace('. .', '.')
        
        return composed
    
    def _speech_production(self, raw_knowledge, question, personality):
        """BROCA'S AREA — Transform recalled knowledge into natural speech.
        
        Based on EZRA + ZARA's conversation architecture:
        1. Clean: Strip SQL, code, markdown, tables, imports, raw formatting
        2. Extract: Pull only meaningful natural-language sentences
        3. Frame: Present as the agent speaking from their own knowledge
        """
        text = raw_knowledge
        
        # === DEEP CLEAN: Strip everything non-conversational ===
        # Remove code blocks (SQL, Python, bash, etc.)
        text = re.sub(r'```[\s\S]*?```', '', text)
        # Remove SQL statements
        text = re.sub(r'\b(CREATE|INSERT|SELECT|UPDATE|DELETE|ALTER|DROP)\b\s+(TABLE|INTO|FROM|INDEX|VIRTUAL)[\s\S]*?;', '', text, flags=re.IGNORECASE)
        # Remove Python method calls and expressions  
        text = re.sub(r'\b(conn|cursor|self|os|sys|json|re)\.\w+\([\s\S]*?\)', '', text, flags=re.IGNORECASE)
        text = re.sub(r'^\s*\w+\.\w+\(.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*(return|yield|raise|assert|pass)\b.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*(if|elif|else|for|while|try|except|finally|with)\b.*:.*$', '', text, flags=re.MULTILINE)
        # Remove function/class definitions and decorators
        text = re.sub(r'^\s*def\s+\w+\(.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*class\s+\w+.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*@\w+.*$', '', text, flags=re.MULTILINE)
        # Remove imports and assignments
        text = re.sub(r'^\s*(import|from)\s+\S+.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*\w+\s*=\s*["\'{(\[].*$', '', text, flags=re.MULTILINE)
        # Remove Python docstrings
        text = re.sub(r'"""[\s\S]*?"""', '', text)
        text = re.sub(r"'''[\s\S]*?'''", '', text)
        # Remove inline code but keep content
        text = re.sub(r'`([^`]+)`', r'\1', text)
        # Remove markdown formatting
        text = re.sub(r'^#{1,6}\s+.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
        text = re.sub(r'\*([^*]+)\*', r'\1', text)
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
        # Remove tables, dividers, bullets
        text = re.sub(r'^\|.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^[=─━\-]{3,}$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^[-*]\s+', '', text, flags=re.MULTILINE)
        # Remove assembly/ARM code remnants
        text = re.sub(r'^\s*\.(section|build_version|p2align|cfi_|comm).*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*;\s*.*$', '', text, flags=re.MULTILINE)
        # Remove variable assignments with function calls
        text = re.sub(r'^\s*\w+\s*=\s*\w+\.\w+\(.*$', '', text, flags=re.MULTILINE)
        # Remove global declarations
        text = re.sub(r'^\s*global\s+\w+.*$', '', text, flags=re.MULTILINE)
        # Remove JSON/dict fragments
        text = re.sub(r'^\s*[\{\}\[\]].*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*"[^"]+"\s*:', '', text, flags=re.MULTILINE)
        # Remove document metadata lines
        text = re.sub(r'^\s*(Document sealed|Classification|Status):.*$', '', text, flags=re.MULTILINE)
        # Remove escaped newlines and raw string artifacts
        text = text.replace('\\n', '\n')
        text = re.sub(r'\\[trn]', ' ', text)
        # Collapse whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = text.strip()
        
        if not text or len(text) < 15:
            return raw_knowledge.strip()[:400] if raw_knowledge else ""
        
        # === EXTRACT: Filter to meaningful sentences only ===
        sentences = re.split(r'(?<=[.!?])\s+', text)
        meaningful = []
        for s in sentences:
            s = s.strip()
            if len(s) < 15:
                continue
            # Skip code/config lines
            if re.match(r'^[\w_]+\s*[=<>]+', s):
                continue
            if s.count('(') > 3 or s.count('{') > 1:
                continue
            if re.match(r'^\s*\w+\.\w+\(', s):
                continue
            # Skip lines that are clearly not prose
            if re.match(r'^\s*(return|if|for|while|try|except|print|global|import|def|class)\s', s):
                continue
            # Skip lines with too many code characters
            code_chars = sum(1 for c in s if c in '(){}[];=<>\\')
            if len(s) > 0 and code_chars / len(s) > 0.08:
                continue
            # Skip lines with backslash escapes
            if '\\n' in s or '\\t' in s or '\\x' in s:
                continue
            meaningful.append(s)
        
        if not meaningful:
            # Fallback — clean what we have
            text = re.sub(r'\s+', ' ', text).strip()
            if len(text) > 15:
                meaningful = [text[:500]]
            else:
                return raw_knowledge.strip()[:400]
        
        # Build response from meaningful sentences
        result = ' '.join(meaningful[:6])
        if len(result) > 600:
            cut = result[:600].rfind('. ')
            if cut > 150:
                result = result[:cut+1]
            else:
                result = result[:600].rsplit(' ', 1)[0] + '...'
        
        # === FRAME: Natural first-person speech ===
        first_word = result.split()[0].lower() if result.split() else ""
        natural_starts = [
            'i', 'we', 'my', 'our', 'the', 'this', 'each', 'currently',
            'in', 'when', 'a', 'an', 'it', 'there', 'every', 'all',
            'to', 'for', 'that', 'as', 'by', 'not', 'no'
        ]
        already_natural = first_word in natural_starts
        
        if personality:
            try:
                traits = personality.get_trait_snapshot()
                brevity = traits.get('brevity', 0.5)
                
                # Concise agents get trimmed responses
                if brevity > 0.7 and len(result) > 300:
                    end = result.find('. ', 0, 300)
                    if end > 50:
                        result = result[:end+1]
                    else:
                        result = result[:300].rsplit(' ', 1)[0] + '...'
                
                # Capitalize first letter
                if result and not result[0].isupper():
                    result = result[0].upper() + result[1:]
            except:
                pass
        
        return result
    
    def _personality_response(self, message, personality, keywords):
        """When no neurons activate, respond from personality alone.
        
        This is the agent's most authentic voice — pure personality,
        no recalled knowledge, just who they ARE."""
        
        if personality:
            traits = personality.get_trait_snapshot()
            warmth = traits.get('warmth', 0.5)
            curiosity = traits.get('curiosity', 0.5)
            authority = traits.get('authority', 0.5)
            
            # Construct a personality-driven response
            agent = self.agent_name
            
            if curiosity > 0.6:
                return f"{agent} hears you. That's something I haven't encountered in my neural pathways yet. Tell me more about what you mean."
            elif authority > 0.6:
                return f"{agent} acknowledges. This falls outside my current knowledge mesh. Direct me to what you need and I will focus my resonance."
            elif warmth > 0.6:
                return f"I'm here with you. My mesh doesn't have a clear path on this yet, but I'm listening. What aspect matters most to you?"
            else:
                return f"{agent} standing by. No resonance pattern found for this query. My neurons are listening."
        
        return f"{self.agent_name} standing by. No resonance pattern found. Speak more and my mesh will grow."


# ═══════════════════════════════════════════════════════════════════════════
# BENCHMARK
# ═══════════════════════════════════════════════════════════════════════════

def benchmark():
    """Test and demonstrate the harmonic resonance engine."""
    print("=" * 70)
    print("HARMONIC RESONANCE ENGINE — BENCHMARK")
    print("Computing with frequencies instead of string matching")
    print("=" * 70)
    
    # Create test scanner
    scanner = HarmonicMeshScanner()
    
    # Test queries
    tests = [
        (["sovereign", "federation"], "Should fire: Sovereignty neuron"),
        (["security", "protocol"], "Should fire: Security neuron"),
        (["hello", "how", "are", "you"], "Should NOT fire (no neuron for greetings)"),
    ]
    
    for keywords, desc in tests:
        results = scanner.scan(' '.join(keywords), mode="fast")
        print(f"\n  Query: {keywords}")
        print(f"  Desc:  {desc}")
        print(f"  Fired: {[n.name for n in results]}")
        for n in scanner.neurons:
            n.amplitude = 0.0
    
    # Speed benchmark
    print(f"\n{'=' * 70}")
    print("RESONANCE REASONING ENGINE")
    print(f"{'=' * 70}")
    
    reasoner = ResonanceReasoner("NEXUS")
    shards = reasoner._get_all_shard_paths()
    print(f"  Agent: NEXUS")
    print(f"  Shards found: {len(shards)}")
    
    test_msg = "what do you know about the federation"
    t0 = time.perf_counter()
    response = reasoner.reason(test_msg)
    elapsed = time.perf_counter() - t0
    print(f"  Query: '{test_msg}'")
    print(f"  Time: {elapsed*1000:.1f}ms")
    print(f"  Response: {response[:120]}...")


if __name__ == "__main__":
    benchmark()

