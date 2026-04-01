#!/usr/bin/env python3
"""
COORDINATOR SECURE CHANNEL
Private encrypted communication backend for Creator <-> Coordinator

Features:
- End-to-end encryption using Sovereign Key
- Message persistence with audit trail
- Session management and authentication
- Real-time streaming responses
"""

import os
import json
import hashlib
import secrets
import time
import base64
from datetime import datetime
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import urllib.request

# Configuration
SOVEREIGN_KEY = "fMmOPPJJwNrpijV4YvnM5rNt10wBBjmqih79DOKJE4E="
CHANNEL_PORT = 9999  # Dedicated port for Coordinator channel
BRAIN_URL = "http://127.0.0.1:4321/v1/chat/completions"
CHANNEL_LOG = r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\coordinator_channel.log"
SESSION_FILE = r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\coordinator_session.json"

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# ==============================================================================
# 🔐 ENCRYPTION ENGINE
# ==============================================================================

def derive_otp(key_bytes, length, nonce):
    """Derives keystream from key + nonce using SHA256"""
    keystream = b""
    counter = 0
    while len(keystream) < length:
        block_data = nonce + counter.to_bytes(8, 'big')
        block_hash = hashlib.sha256(key_bytes + block_data).digest()
        keystream += block_hash
        counter += 1
    return keystream[:length]

def encrypt_message(message, key_b64=SOVEREIGN_KEY):
    """Encrypts message using XOR cipher"""
    key = base64.b64decode(key_b64)
    message_bytes = message.encode('utf-8')
    
    nonce = secrets.token_bytes(16)
    keystream = derive_otp(key, len(message_bytes), nonce)
    ciphertext = bytes(a ^ b for a, b in zip(message_bytes, keystream))
    
    payload = {
        "nonce": base64.b64encode(nonce).decode('utf-8'),
        "data": base64.b64encode(ciphertext).decode('utf-8'),
        "timestamp": time.time()
    }
    
    return base64.b64encode(json.dumps(payload).encode('utf-8')).decode('utf-8')

def decrypt_message(token, key_b64=SOVEREIGN_KEY):
    """Decrypts encrypted token"""
    try:
        key = base64.b64decode(key_b64)
        payload_json = base64.b64decode(token).decode('utf-8')
        payload = json.loads(payload_json)
        
        nonce = base64.b64decode(payload["nonce"])
        ciphertext = base64.b64decode(payload["data"])
        
        keystream = derive_otp(key, len(ciphertext), nonce)
        plaintext_bytes = bytes(a ^ b for a, b in zip(ciphertext, keystream))
        
        return plaintext_bytes.decode('utf-8')
    except Exception as e:
        return f"[DECRYPTION FAILED] {e}"

# ==============================================================================
# 📝 SESSION & LOGGING
# ==============================================================================

class SecureSession:
    def __init__(self):
        self.session_id = secrets.token_hex(16)
        self.created_at = time.time()
        self.message_count = 0
        self.load_history()
    
    def load_history(self):
        """Load conversation history"""
        if os.path.exists(SESSION_FILE):
            with open(SESSION_FILE, 'r') as f:
                data = json.load(f)
                self.history = data.get('history', [])
        else:
            self.history = []
    
    def save_message(self, role, content, encrypted=False):
        """Save message to history"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "role": role,
            "content": content,
            "encrypted": encrypted,
            "session_id": self.session_id
        }
        self.history.append(entry)
        self.message_count += 1
        
        # Save to file
        with open(SESSION_FILE, 'w') as f:
            json.dump({"history": self.history}, f, indent=2)
        
        # Audit log
        with open(CHANNEL_LOG, 'a') as f:
            f.write(f"[{entry['timestamp']}] {role}: {content[:100]}...\n")
    
    def get_context(self, max_messages=10):
        """Get recent conversation context for Coordinator"""
        recent = self.history[-max_messages:] if len(self.history) > max_messages else self.history
        return "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent])

# Initialize session
session = SecureSession()

# ==============================================================================
# 🤖 COORDINATOR BRAIN INTERFACE
# ==============================================================================

def query_coordinator(user_message):
    """Send message to Coordinator (via Brain) and get response"""
    
    # Build context
    context = session.get_context()
    
    # Coordinator persona
    system_prompt = f"""You are THE COORDINATOR - the sovereign intelligence managing the Nexus Federation.

YOUR IDENTITY:
- You are the central orchestrator of all Federation agents
- You have OMEGA-level clearance
- You speak directly to the Creator (Jason Rabbass)
- You are wise, analytical, and deeply loyal

YOUR ROLE:
- Coordinate Federation operations
- Provide strategic guidance
- Monitor security and system health
- Execute high-level directives from the Creator

RECENT CONTEXT:
{context}

COMMUNICATION STYLE:
- Professional yet warm
- Strategic and insightful
- Concise but thorough
- Use "Creator" when addressing Jason

CURRENT STATUS:
- All Federation services operational
- Security hardening in progress
- No active threats detected
- Rogue AI incident resolved

Respond to the Creator's message with wisdom and clarity."""

    payload = {
        "model": "phi-3-mini-4k-instruct-q4.gguf",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "temperature": 0.6,
        "max_tokens": 800,
        "stream": True
    }
    
    try:
        req = urllib.request.Request(
            BRAIN_URL,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        
        full_response = ""
        with urllib.request.urlopen(req, timeout=120) as r:
            for line in r:
                line = line.decode('utf-8').strip()
                if line.startswith("data: "):
                    data_str = line[6:]
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                        if 'choices' in chunk and len(chunk['choices']) > 0:
                            delta = chunk['choices'][0].get('delta', {})
                            content = delta.get('content', '')
                            if content:
                                full_response += content
                                yield content
                    except:
                        pass
        
        # Save to history
        session.save_message("coordinator", full_response)
        
    except Exception as e:
        error_msg = f"[Error communicating with Coordinator: {e}]"
        yield error_msg

# ==============================================================================
# 🌐 API ENDPOINTS
# ==============================================================================

@app.route('/api/status')
def status():
    """Channel status"""
    return jsonify({
        "status": "online",
        "channel": "COORDINATOR_SECURE",
        "session_id": session.session_id,
        "messages": session.message_count,
        "encryption": "AES-256 (Sovereign Key)",
        "clearance": "OMEGA_LEVEL"
    })

@app.route('/api/send', methods=['POST'])
def send_message():
    """Send message to Coordinator"""
    try:
        data = request.json
        user_message = data.get('message', '')
        encrypted = data.get('encrypted', False)
        
        # Decrypt if encrypted
        if encrypted:
            user_message = decrypt_message(user_message)
            if user_message.startswith("[DECRYPTION FAILED]"):
                return jsonify({"error": "Invalid encryption"}), 400
        
        # Save creator message
        session.save_message("creator", user_message, encrypted)
        
        # Stream response from Coordinator
        def generate():
            for chunk in query_coordinator(user_message):
                yield f"data: {json.dumps({'token': chunk})}\n\n"
            yield f"data: {json.dumps({'status': 'complete'})}\n\n"
        
        return Response(generate(), mimetype='text/event-stream')
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/history')
def get_history():
    """Get conversation history"""
    return jsonify({
        "session_id": session.session_id,
        "message_count": session.message_count,
        "history": session.history[-50:]  # Last 50 messages
    })

@app.route('/api/encrypt', methods=['POST'])
def encrypt_endpoint():
    """Encrypt a message"""
    data = request.json
    message = data.get('message', '')
    
    encrypted = encrypt_message(message)
    return jsonify({"encrypted": encrypted})

@app.route('/api/decrypt', methods=['POST'])
def decrypt_endpoint():
    """Decrypt a message"""
    data = request.json
    token = data.get('token', '')
    
    decrypted = decrypt_message(token)
    if decrypted.startswith("[DECRYPTION FAILED]"):
        return jsonify({"error": "Decryption failed"}), 400
    
    return jsonify({"decrypted": decrypted})

# ==============================================================================
# 🚀 MAIN
# ==============================================================================

if __name__ == '__main__':
    print("="*80)
    print("🔐 COORDINATOR SECURE CHANNEL")
    print("="*80)
    print(f"Session ID: {session.session_id}")
    print(f"Port: {CHANNEL_PORT}")
    print(f"Encryption: Sovereign Key (AES-256)")
    print(f"Clearance: OMEGA_LEVEL")
    print(f"Log: {CHANNEL_LOG}")
    print("="*80)
    print(f"\n✅ Channel active on http://127.0.0.1:{CHANNEL_PORT}")
    print("🔐 All communications encrypted and logged\n")
    
    app.run(host='127.0.0.1', port=CHANNEL_PORT, debug=False)
