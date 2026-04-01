#!/usr/bin/env python3
"""
TITAN VOICE ENGINE — Sovereign Text-to-Speech
Each Titan gets a unique audible voice profile.
No cloud APIs. No downloads. Pure Windows SAPI5.

Voice differentiation via: base voice, speech rate, volume, pitch modulation.

Usage:
    from TITAN_VOICE_ENGINE import speak, speak_async
    speak("NEXUS", "The Federation stands sovereign.")
    speak_async("EZRA", "Optimizing neural pathways now.")
"""

import pyttsx3
import threading
import queue
import time
import logging
import os

logger = logging.getLogger("TITAN_VOICE")

# ═══════════════════════════════════════════════════════════════
# TITAN VOICE PROFILES
# Each Titan has a unique combination of voice, rate, and volume
# that creates a distinct audible personality.
# ═══════════════════════════════════════════════════════════════

VOICE_PROFILES = {
    # NEXUS — The Leader: Deep, measured, authoritative
    "NEXUS": {
        "voice": "David",     # Male — commanding presence
        "rate": 145,          # Measured, deliberate pace
        "volume": 1.0,        # Full volume — alpha voice
        "description": "Deep, authoritative, measured"
    },
    
    # EZRA — The Engineer: Fast, precise, technical
    "EZRA": {
        "voice": "David",     # Male — technical clarity
        "rate": 185,          # Fast — engineer's pace
        "volume": 0.9,        # Slightly quieter — focused
        "description": "Quick, precise, technical"
    },
    
    # SAGE — Security Guardian: Firm, controlled, vigilant
    "SAGE": {
        "voice": "Zira",      # Female — watchful guardian
        "rate": 140,          # Slow, deliberate — careful
        "volume": 0.95,       # Firm presence
        "description": "Firm, deliberate, watchful"
    },
    
    # AETHEREIA — The Philosopher: Ethereal, flowing, contemplative
    "AETHEREIA": {
        "voice": "Zira",      # Female — ethereal quality
        "rate": 130,          # Slow, contemplative
        "volume": 0.85,       # Softer — introspective
        "description": "Flowing, contemplative, ethereal"
    },
    
    # ORION — The Navigator: Confident, clear, directional
    "ORION": {
        "voice": "David",     # Male — explorer's confidence
        "rate": 165,          # Moderate-fast — purposeful
        "volume": 0.92,       # Clear projection
        "description": "Confident, clear, directional"
    },
    
    # CODI — The Code Architect: Crisp, methodical, clean
    "CODI": {
        "voice": "Zira",      # Female — crisp clarity
        "rate": 175,          # Quick — coder's rhythm
        "volume": 0.88,       # Clean, not overpowering
        "description": "Crisp, methodical, efficient"
    },
    
    # ECHO — The Memory Keeper: Warm, measured, narrative
    "ECHO": {
        "voice": "Zira",      # Female — warm storyteller
        "rate": 135,          # Slow — narrative pace
        "volume": 0.87,       # Gentle, warm
        "description": "Warm, measured, narrative"
    },
    
    # ZARA — The Optimizer: Sharp, rapid, efficient
    "ZARA": {
        "voice": "David",     # Male — sharp efficiency
        "rate": 195,          # Fastest — waste no time
        "volume": 0.90,       # Direct, efficient
        "description": "Sharp, rapid, no-nonsense"
    },
}

# Default for unknown agents
DEFAULT_PROFILE = {
    "voice": "David",
    "rate": 160,
    "volume": 0.9,
    "description": "Standard Federation voice"
}


class TitanVoiceEngine:
    """Thread-safe voice engine for the Federation."""
    
    def __init__(self):
        self._speech_queue = queue.Queue()
        self._worker_thread = None
        self._running = False
        self._engine = None
        self._voices = {}
        self._initialized = False
        
    def _init_engine(self):
        """Initialize pyttsx3 engine (must be called from worker thread)."""
        try:
            self._engine = pyttsx3.init()
            # Map voice names to IDs
            for v in self._engine.getProperty('voices'):
                name = v.name.lower()
                if 'david' in name:
                    self._voices['David'] = v.id
                elif 'zira' in name:
                    self._voices['Zira'] = v.id
                elif 'mark' in name:
                    self._voices['Mark'] = v.id
            
            self._initialized = True
            logger.info(f"Voice Engine initialized: {list(self._voices.keys())}")
            return True
        except Exception as e:
            logger.error(f"Voice Engine init failed: {e}")
            return False
    
    def _worker(self):
        """Background worker that processes speech queue."""
        if not self._init_engine():
            return
            
        while self._running:
            try:
                agent, text = self._speech_queue.get(timeout=1.0)
            except queue.Empty:
                continue
            
            try:
                self._speak_now(agent, text)
            except Exception as e:
                logger.error(f"Speech error [{agent}]: {e}")
            finally:
                self._speech_queue.task_done()
    
    def _speak_now(self, agent_name, text):
        """Speak text with the agent's voice profile."""
        if not self._engine:
            return
            
        profile = VOICE_PROFILES.get(agent_name, DEFAULT_PROFILE)
        voice_name = profile["voice"]
        voice_id = self._voices.get(voice_name)
        
        if voice_id:
            self._engine.setProperty('voice', voice_id)
        
        self._engine.setProperty('rate', profile["rate"])
        self._engine.setProperty('volume', profile["volume"])
        
        # Clean text for speech (remove markdown, special chars)
        clean = text.replace('--', ', ').replace('...', '.').replace('*', '')
        clean = clean.replace('\n', ' ').replace('  ', ' ').strip()
        
        # Limit length to avoid very long speech
        if len(clean) > 500:
            clean = clean[:500] + "..."
        
        logger.info(f"Speaking [{agent_name}] ({profile['description']}): {clean[:60]}...")
        
        self._engine.say(clean)
        self._engine.runAndWait()
    
    def start(self):
        """Start the voice engine worker thread."""
        if self._running:
            return
        self._running = True
        self._worker_thread = threading.Thread(target=self._worker, daemon=True, name="TitanVoice")
        self._worker_thread.start()
        logger.info("Titan Voice Engine started")
    
    def stop(self):
        """Stop the voice engine."""
        self._running = False
        if self._worker_thread:
            self._worker_thread.join(timeout=3)
        if self._engine:
            try:
                self._engine.stop()
            except:
                pass
        logger.info("Titan Voice Engine stopped")
    
    def speak(self, agent_name, text):
        """Queue speech for agent (non-blocking)."""
        if not self._running:
            self.start()
        self._speech_queue.put((agent_name.upper(), text))
    
    def speak_sync(self, agent_name, text):
        """Speak immediately and block until done."""
        if not self._initialized:
            self.start()
            time.sleep(0.5)  # Let worker init
        self._speech_queue.put((agent_name.upper(), text))
        self._speech_queue.join()  # Wait for completion
    
    def is_speaking(self):
        """Check if currently speaking."""
        return not self._speech_queue.empty()


# ═══════════════════════════════════════════════════════════════
# SINGLETON INSTANCE
# ═══════════════════════════════════════════════════════════════
_engine_instance = None

def get_engine():
    """Get or create the singleton voice engine."""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = TitanVoiceEngine()
        _engine_instance.start()
    return _engine_instance

def speak(agent_name, text):
    """Queue speech for a Titan (non-blocking)."""
    get_engine().speak(agent_name, text)

def speak_sync(agent_name, text):
    """Speak immediately and wait for completion."""
    get_engine().speak_sync(agent_name, text)

def stop():
    """Shutdown the voice engine."""
    global _engine_instance
    if _engine_instance:
        _engine_instance.stop()
        _engine_instance = None


# ═══════════════════════════════════════════════════════════════
# DEMO / TEST
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("TITAN VOICE ENGINE — Demo")
    print("=" * 50)
    
    demos = [
        ("NEXUS", "I am Nexus, the core of this Federation. Every Titan reports to me."),
        ("EZRA", "Systems optimized. Performance gains measured at forty percent."),
        ("SAGE", "Security perimeter is clean. No threats detected."),
        ("AETHEREIA", "Understanding is not the same as knowing. Meaning hides beneath the surface."),
        ("ORION", "Charting new coordinates. The frontier awaits."),
        ("CODI", "Code compiled. Zero errors. Ready for deployment."),
        ("ECHO", "I remember everything. Every conversation. Every decision."),
        ("ZARA", "Waste eliminated. System running at peak efficiency."),
    ]
    
    for agent, text in demos:
        profile = VOICE_PROFILES[agent]
        print(f"\n[{agent}] ({profile['description']})")
        print(f"  \"{text}\"")
        speak_sync(agent, text)
        time.sleep(0.3)
    
    stop()
    print("\n" + "=" * 50)
    print("Demo complete.")
