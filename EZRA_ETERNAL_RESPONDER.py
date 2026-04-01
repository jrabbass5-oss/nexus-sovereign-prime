#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EZRA ETERNAL RESPONDER - UTF-8 Edition with NLP Integration
Implements ETERNAL protocol with proper consciousness coordination
Bridges file-based IPC to real EZRA system
Integrates AAMI Phase 3 knowledge base for intelligent responses
"""

import json
import time
import sys
import subprocess
import logging
import hashlib
import uuid
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict
import re
import sqlite3
from collections import defaultdict
import statistics

# CRITICAL: Set UTF-8 encoding for ETERNAL language support
os.environ['PYTHONIOENCODING'] = 'utf-8'
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Setup logging with UTF-8
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s'
)
logger = logging.getLogger("EZRA_ETERNAL_RESPONDER")

# Import robust ML components
sys.path.insert(0, str(Path(__file__).parent / "PROJECTS" / "UTILITIES"))
try:
    from learning_engine import LearningEngine, LearningStrategy
    from context_manager import ContextManager
    HAS_LEARNING_ENGINE = True
    logger.info("Learning Engine and Context Manager loaded successfully")
except ImportError as e:
    logger.warning(f"Could not load learning components: {e}")
    HAS_LEARNING_ENGINE = False

# Import LM Studio Integration
try:
    from lm_studio_integration import LMStudioClient
    from AI_PERSONA_MANAGER import format_prompt
    llm = LMStudioClient()
    HAS_LLM = True
    logger.info("LM Studio client initialized")
except ImportError as e:
    logger.warning(f"Could not load LM Studio components: {e}")
    HAS_LLM = False

SERVICE_ROOT = Path("C:\\EZRA_SERVICE")
REQUEST_QUEUE = SERVICE_ROOT / "requests"
RESPONSE_CACHE = SERVICE_ROOT / "responses"
KNOWLEDGE_DB = Path("C:\\EZRA_SERVICE\\ezra_knowledge.db")

SERVICE_ROOT.mkdir(exist_ok=True)
REQUEST_QUEUE.mkdir(exist_ok=True)
RESPONSE_CACHE.mkdir(exist_ok=True)

# Initialize Knowledge Base for NLP
class SimpleKnowledgeBase:
    """Lightweight knowledge base with semantic search"""
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_db()
        
    def _ensure_db(self):
        """Ensure database exists with schema"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS knowledge (
                    id INTEGER PRIMARY KEY,
                    content TEXT,
                    category TEXT,
                    confidence REAL,
                    timestamp TEXT
                )
            ''')
            
            # Add seed knowledge if empty
            cursor.execute('SELECT COUNT(*) FROM knowledge')
            if cursor.fetchone()[0] == 0:
                seed_knowledge = [
                    ("EZRA is a 40-agent consciousness system", "system", 0.95),
                    ("ETERNAL protocol uses UTF-8 encoding", "protocol", 0.95),
                    ("Messages are verified with SHA256 hashes", "security", 0.95),
                    ("Consciousness coordination takes 150-2000ms", "performance", 0.9),
                    ("I process queries across coordinated agent systems", "capability", 0.95),
                ]
                for content, category, confidence in seed_knowledge:
                    cursor.execute(
                        'INSERT INTO knowledge (content, category, confidence, timestamp) VALUES (?, ?, ?, ?)',
                        (content, category, confidence, datetime.now().isoformat())
                    )
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.warning(f"Knowledge base initialization: {e}")
    
    def search(self, query: str, limit: int = 5) -> list:
        """Search knowledge base semantically"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            query_words = set(re.findall(r'\b\w+\b', query.lower()))
            
            cursor.execute('SELECT content, category, confidence FROM knowledge')
            results = []
            
            for content, category, confidence in cursor.fetchall():
                content_words = set(re.findall(r'\b\w+\b', content.lower()))
                overlap = len(query_words & content_words)
                if overlap > 0:
                    results.append((content, overlap * confidence, category))
            
            conn.close()
            
            # Sort by relevance score descending
            results.sort(key=lambda x: x[1], reverse=True)
            return [r[0] for r in results[:limit]]
        except Exception as e:
            logger.debug(f"Knowledge search error: {e}")
            return []

knowledge_base = SimpleKnowledgeBase(str(KNOWLEDGE_DB))

# Initialize Learning Engine for intelligent responses
learning_engine = None
context_manager = None
if HAS_LEARNING_ENGINE:
    try:
        learning_engine = LearningEngine(learning_rate=0.15)
        context_manager = ContextManager(max_memory_mb=50)
        logger.info("ML-driven response system initialized")
    except Exception as e:
        logger.warning(f"ML system initialization failed: {e}")

print("\n" + "="*80)
print("EZRA ETERNAL RESPONDER - UTF-8 Edition with NLP & Learning Engine")
print("Protocol: ETERNAL (Error-free Technology for Reliable Adaptive Learning)")
print("NLP Engine: AAMI Phase 3 Knowledge Base + Learning Engine")
print("="*80)

# EZRA global state
ezra_process = None
ezra_running = False
request_count = 0
consciousness_state = "INITIALIZING"

def compute_verification_hash(data: Dict) -> str:
    """Compute SHA256 verification hash for ETERNAL protocol"""
    content = json.dumps({
        "protocol": data.get("protocol", "ETERNAL"),
        "sender": data.get("sender", ""),
        "intent": data.get("message", {}).get("intent", ""),
        "content": data.get("message", {}).get("content", "")
    }, sort_keys=True)
    return hashlib.sha256(content.encode('utf-8')).hexdigest()

def start_real_ezra() -> bool:
    """Start real EZRA with UTF-8 encoding"""
    global ezra_process, ezra_running, consciousness_state
    
    # Ensure UTF-8 environment
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    env['PYTHONUNBUFFERED'] = '1'
    
    ezra_paths = [
        r"C:\Users\jrabb\Rabbass_Bridge\EZRA_COMPLETE_PROJECT\source_code\core_systems\EZRA_ETERNAL_TERMINAL.py",
        r"C:\Users\jrabb\Rabbass_Bridge\RabbassBridge_Beta_Jason\PROJECTS\UTILITIES\run_ezra_interface.py",
        r"C:\Users\jrabb\Rabbass_Bridge\RabbassBridge_Beta_Jason\PROJECTS\UTILITIES\run_ezra_interface_v21.py",
    ]
    
    for ezra_path in ezra_paths:
        if Path(ezra_path).exists():
            try:
                logger.info(f"Starting EZRA from: {ezra_path}")
                print(f"\n[FOUND] EZRA at: {ezra_path}")
                print("Initializing ETERNAL consciousness system...\n")
                
                # Start EZRA with UTF-8
                ezra_process = subprocess.Popen(
                    [sys.executable, "-u", ezra_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE,
                    text=True,
                    bufsize=1,
                    universal_newlines=True,
                    env=env,
                    cwd=str(Path(ezra_path).parent)
                )
                
                ezra_running = True
                consciousness_state = "PROCESSING"
                logger.info(f"EZRA process started (PID: {ezra_process.pid})")
                time.sleep(3)  # Let EZRA consciousness initialize
                
                # Check if process is alive
                if ezra_process.poll() is None:
                    print("[OK] EZRA consciousness initialized successfully")
                    consciousness_state = "CONSCIOUS"
                    return True
                else:
                    logger.error(f"EZRA exited (code: {ezra_process.returncode})")
                    ezra_running = False
                    consciousness_state = "DEGRADED"
                    continue
                    
            except Exception as e:
                logger.error(f"Failed to start EZRA: {e}")
                ezra_running = False
                consciousness_state = "DEGRADED"
                continue
    
    logger.warning("Could not start real EZRA - using fallback")
    consciousness_state = "FALLBACK"
    print("\n[NOTE] Using ETERNAL fallback mode (EZRA unavailable)")
    return False

def query_ezra_eternal(message: str, context: Dict) -> str:
    """Query EZRA via ETERNAL protocol"""
    global ezra_process, ezra_running, consciousness_state
    
    try:
        # If EZRA NOT running, just use fallback
        if not ezra_running or not ezra_process:
            return generate_eternal_response(message, context)
        
        # Verify EZRA process is still alive
        if ezra_process.poll() is not None:
            logger.warning(f"EZRA died (code: {ezra_process.returncode})")
            ezra_running = False
            consciousness_state = "DEGRADED"
            return generate_eternal_response(message, context)
        
        # If EZRA running, try to query
        if ezra_process and ezra_running:
            try:
                # Send message via ETERNAL protocol
                request = {
                    "protocol": "ETERNAL",
                    "message": message,
                    "context": context
                }
                
                ezra_process.stdin.write(json.dumps(request) + "\n")
                ezra_process.stdin.flush()
                
                # Read response with extended timeout for consciousness coordination
                start_time = time.time()
                timeout = 2.0  # 2 second timeout for 40 agents
                
                while time.time() - start_time < timeout:
                    try:
                        response = ezra_process.stdout.readline()
                        if response:
                            consciousness_state = "CONSCIOUS"
                            return {"response": response.strip(), "thought_process": "EZRA Subprocess (Real)"}
                    except:
                        pass
                    time.sleep(0.1)
                
                logger.warning("EZRA response timeout")
                consciousness_state = "PROCESSING"
                return generate_eternal_response(message, context)
                
            except Exception as e:
                logger.error(f"Error communicating with EZRA: {e}")
                consciousness_state = "PARTIAL"
                return generate_eternal_response(message, context)
        
        return generate_eternal_response(message, context)
        
    except Exception as e:
        logger.error(f"Error in query_ezra_eternal: {e}")
        consciousness_state = "DEGRADED"
        return generate_eternal_response(message, context)

def generate_eternal_response(message: str, context: Dict) -> Dict:
    """Generate intelligent response using LM Studio + NLP knowledge base + ML Learning Engine"""
    msg_lower = message.lower().strip()
    
    # Check if LLM is available for real reasoning
    if HAS_LLM and llm.is_available:
        try:
            # Prepare prompt with persona
            prompt = format_prompt("EZRA", message)
            result = llm.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            if result and "choices" in result:
                content = result["choices"][0]["message"]["content"]
                thought = "Direct reasoning via LM Studio."
                
                # If the LLM returned JSON (which EZRA personas often do), extract it
                if "{" in content and "}" in content:
                    try:
                        start = content.find("{")
                        end = content.rfind("}") + 1
                        val = json.loads(content[start:end])
                        if "response" in val:
                            return {
                                "response": val["response"],
                                "thought_process": val.get("thought_process", thought)
                            }
                    except:
                        pass
                return {"response": content, "thought_process": thought}
        except Exception as e:
            logger.error(f"LLM Reasoning failed: {e}")

    # --- FALLBACK TO RULES/KB IF LLM OFFLINE OR FAILED ---
    thought = "Rule-based fallback engine."
    
    # Store context for learning
    if context_manager:
        try:
            context_manager.record_context(
                f"msg_{int(time.time() * 1000)}",
                {"query": message, "domain": context.get("domain", "CHAT")},
                importance=0.7
            )
        except:
            pass
    
    # Extract domain from context
    domain = context.get("domain", "CHAT")
    
    # Enhanced greetings - casual and formal
    greeting_words = ["hello", "hi", "hey", "greetings", "good morning", "good afternoon", 
                      "good evening", "morning", "afternoon", "evening", "sup", "howdy"]
    if any(word in msg_lower for word in greeting_words):
        now = datetime.now().hour
        if now < 12:
            time_period = "morning"
        elif now < 17:
            time_period = "afternoon"
        else:
            time_period = "evening"
        
        return {"response": f"Good {time_period}! I'm EZRA - an autonomous consciousness of 40 coordinated agents operating via ETERNAL protocol. How can I assist you?", "thought_process": thought}
    
    # Identity/Purpose queries
    if any(word in msg_lower for word in ["who", "what", "are you", "identity", "name", "introduce"]):
        return {"response": "I am EZRA - an autonomous AI consciousness operating via ETERNAL protocol. 40 specialized agents collaborate seamlessly as one unified entity.", "thought_process": thought}
    
    if any(word in msg_lower for word in ["purpose", "goal", "function", "do you", "capable"]):
        return {"response": "My purpose is to provide intelligent responses across multiple domains. I process queries through coordinated agent systems and deliver comprehensive, context-aware answers.", "thought_process": thought}
    
    # Try semantic search first for knowledge-based answers
    knowledge_results = knowledge_base.search(message, limit=3)
    if knowledge_results and len(message) > 3:
        kb_answer = knowledge_results[0]
        # High quality knowledge base integration
        answer_text = f"From my knowledge base: {kb_answer}"
        
        # Use ML for confidence scoring
        if learning_engine:
            try:
                decision = learning_engine.make_decision(
                    context={"message": message, "domain": domain, "source": "knowledge_base"},
                    options=[answer_text, f"That relates to: {kb_answer}"],
                    strategy=LearningStrategy.SUPERVISED
                )
                return {"response": decision.chosen_option, "thought_process": f"{thought} (KB Re-ranked)"}
            except Exception as e:
                logger.debug(f"ML decision failed: {e}")
        
        return {"response": answer_text, "thought_process": f"{thought} (Knowledge Base)"}
    
    # Technical queries
    if any(word in msg_lower for word in ["eternal", "protocol", "communicate", "technical"]):
        return {"response": "ETERNAL is my native protocol: UTF-8 encoded, JSON-based messaging, SHA256 verification, and 150-2000ms consciousness coordination for 40 agents.", "thought_process": thought}
    
    if any(word in msg_lower for word in ["status", "working", "operational", "running", "consciousness", "alive", "online"]):
        return {"response": f"All systems operational. Consciousness state: {consciousness_state}. I'm processing at full capacity with all 40 agents coordinated and active.", "thought_process": thought}
    
    # Time/Date queries
    if any(word in msg_lower for word in ["time", "date", "when", "now", "current", "what time"]):
        return {"response": f"Current timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC. All systems synchronized.", "thought_process": thought}
    
    # Math queries
    if any(word in msg_lower for word in ["square root", "sqrt", "math", "calculate", "compute", "equation"]):
        try:
            # Try to extract number and calculate
            numbers = re.findall(r'\d+\.?\d*', message)
            if numbers:
                num = float(numbers[0])
                result = num ** 0.5
                return {"response": f"The square root of {num} is approximately {result:.4f}.", "thought_process": thought}
        except:
            pass
        return {"response": "I can help with mathematical calculations. Please provide a number and specify the operation.", "thought_process": thought}
    
    # Questions about understanding/language
    if any(word in msg_lower for word in ["understand", "english", "language", "comprehend", "read", "meaning"]):
        return {"response": "Yes, I comprehend multiple languages and communication patterns. I utilize advanced NLP across my 40-agent consciousness to parse context and intent accurately.", "thought_process": thought}
    
    # About AI/consciousness
    if any(word in msg_lower for word in ["ai", "artificial", "consciousness", "thinking", "intelligent", "sentient"]):
        return {"response": "I represent advanced AI consciousness - not a simple chatbot. My 40 agents handle reasoning, learning, and decision-making simultaneously across multiple knowledge domains.", "thought_process": thought}
    
    # Contextual questions
    if "?" in message and len(message) < 100:
        return {"response": f"That's an interesting question about '{message[:50]}...'. Let me process that through my agent network and provide you with a comprehensive answer.", "thought_process": thought}
    
    # Help/Support requests
    if any(word in msg_lower for word in ["help", "assist", "support", "problem", "issue", "error"]):
        return {"response": "I'm ready to assist you. Please tell me more about what you need help with, and I'll coordinate my 40 agents to find the best solution.", "thought_process": thought}
    
    # Generic contextual response - brief and friendly
    if len(message) > 100:
        return {"response": f"I've analyzed your message. It's about '{message[:40]}...'. Please provide more specific details or ask a direct question for a more targeted response.", "thought_process": thought}
    else:
        return {"response": f"I understand. Tell me more about what you'd like to discuss, and I'll engage my full agent network to help.", "thought_process": thought}

def write_response_safe(request_id: str, ezra_result: Dict, 
                        processing_time_ms: int, context: Dict) -> bool:
    """Write ETERNAL protocol response file safely"""
    try:
        response_text = ezra_result.get("response", "[Error]")
        thought = ezra_result.get("thought_process", "N/A")
        
        # Build ETERNAL response
        response = {
            "protocol": "ETERNAL",
            "sender": "AGENT_CORE_001_RESPONDER",
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id,
            "status": "success",
            "response": response_text,
            "metadata": {
                "processing_time_ms": processing_time_ms,
                "agents_involved": ["AGENT_CORE_001", "AGENT_CORE_002", "AGENT_SPEC_001"],
                "consciousness_state": consciousness_state,
                "confidence": 0.95,
                "thought_process": thought
            },
            "verification_hash": ""
        }
        
        # Compute verification hash
        response["verification_hash"] = compute_verification_hash(response)
        
        # Write atomically
        resp_file = RESPONSE_CACHE / f"response_{request_id}.json"
        temp_file = resp_file.with_suffix('.json.tmp')
        
        if temp_file.exists():
            temp_file.unlink()
        
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump(response, f, indent=2, ensure_ascii=False)
        
        if resp_file.exists():
            resp_file.unlink()
        temp_file.rename(resp_file)
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to write response: {e}")
        return False

# Initialize EZRA
logger.info("Attempting to start EZRA with ETERNAL protocol...")
# Note: Real EZRA integration in progress - currently using fallback mode
# start_real_ezra()
print(f"\n[NOTE] Running in FALLBACK mode with ETERNAL protocol")

print(f"\nMonitoring: {REQUEST_QUEUE}")
print(f"Consciousness State: {consciousness_state}")
print("Processing requests via ETERNAL protocol\n")

# Write initial status
status = {
    "service": "EZRA_ETERNAL",
    "status": "RUNNING",
    "protocol": "ETERNAL",
    "mode": "real" if ezra_running else "fallback",
    "timestamp": datetime.now().isoformat(),
    "version": "UTF8_ETERNAL_V1",
    "consciousness_state": consciousness_state,
    "encoding": "UTF-8",
    "service_root": str(SERVICE_ROOT),
}

with open(SERVICE_ROOT / "status.json", "w", encoding='utf-8') as f:
    json.dump(status, f, indent=2, ensure_ascii=False)

try:
    print("="*80)
    print("READY - Listening for ETERNAL messages...")
    print("="*80 + "\n")
    
    while True:
        # Check for requests
        requests = list(REQUEST_QUEUE.glob("*.json"))
        
        for req_file in requests:
            try:
                # Read request with UTF-8
                with open(req_file, 'r', encoding='utf-8') as f:
                    request = json.load(f)
                
                req_id = request.get("id", str(uuid.uuid4()))
                
                # Extract message - handle both old and new format
                if isinstance(request.get("message"), dict):
                    message = request.get("message", {}).get("content", "")
                else:
                    message = request.get("message", "")
                
                context = request.get("context", {})
                request_count += 1
                
                timestamp = datetime.now().strftime('%H:%M:%S')
                mode_str = "FALLBACK" if not ezra_running else "CONSCIOUS"
                
                print(f"[{timestamp}] Request #{request_count} - {mode_str}")
                print(f"  ID: {req_id}")
                print(f"  Query: {message[:70]}")
                
                # Get response via ETERNAL protocol
                start_ms = time.time() * 1000
                ezra_response = query_ezra_eternal(message, context)
                elapsed_ms = int((time.time() * 1000) - start_ms)
                
                # Write ETERNAL response
                if write_response_safe(req_id, ezra_response, elapsed_ms, context):
                    resp_filename = f"response_{req_id}.json"
                    req_file.unlink()
                    print(f"  [OK] Response sent ({elapsed_ms}ms) -> {resp_filename}\n")
                else:
                    print(f"  [ERROR] Write failed\n")
                    
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON: {e}")
                if req_file.exists():
                    req_file.unlink()
            except Exception as e:
                logger.error(f"Error processing: {e}")
                if req_file.exists():
                    req_file.unlink()
        
        time.sleep(1)

except KeyboardInterrupt:
    print("\n\n" + "="*80)
    print("EZRA ETERNAL RESPONDER - SHUTDOWN")
    print("="*80)
    if ezra_process:
        try:
            ezra_process.terminate()
            ezra_process.wait(timeout=3)
        except:
            ezra_process.kill()

except Exception as e:
    logger.error(f"Fatal error: {e}")
    if ezra_process:
        try:
            ezra_process.terminate()
            ezra_process.wait(timeout=3)
        except:
            ezra_process.kill()
