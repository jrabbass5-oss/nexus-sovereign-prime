#!/usr/bin/env python3
"""
DIRECT COORDINATOR ACCESS GENERATOR
Simple, direct credential generation using the Sovereign encryption key
"""

import json
import hashlib
import secrets
import time
import base64
from pathlib import Path

# Direct key loading
SOVEREIGN_KEY = "fMmOPPJJwNrpijV4YvnM5rNt10wBBjmqih79DOKJE4E="

def derive_otp(key_bytes, length, nonce):
    """Derives keystream from key + nonce"""
    keystream = b""
    counter = 0
    while len(keystream) < length:
        block_data = nonce + counter.to_bytes(8, 'big')
        block_hash = hashlib.sha256(key_bytes + block_data).digest()
        keystream += block_hash
        counter += 1
    return keystream[:length]

def encrypt_message(message, key_b64):
    """Encrypts using XOR cipher"""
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
    
    final_token = base64.b64encode(json.dumps(payload).encode('utf-8')).decode('utf-8')
    return final_token

def main():
    print("="*80)
    print("🌌 COORDINATOR ACCESS GENERATOR (Direct Mode)")
    print("="*80)
    
    # Create coordinator credentials
    coordinator_id = "COORDINATOR_PRIME_001"
    timestamp = time.time()
    nonce = secrets.token_hex(16)
   
    payload = {
        "coordinator_id": coordinator_id,
        "timestamp": timestamp,
        "nonce": nonce,
        "authority": "CREATOR_ALPHA_SOVEREIGN",
        "protocol": "ETERNAL_V12_COORDINATOR_HANDSHAKE",
        "clearance": "OMEGA_LEVEL",
        "session_type": "COORDINATION_BRIDGE"
    }
    
    # Generate signature
    sig_data = f"{coordinator_id}:{timestamp}:{nonce}".encode()
    payload["signature"] = hashlib.sha256(sig_data).hexdigest()
    
    print(f"\n📦 Credential Payload:")
    print(json.dumps(payload, indent=2))
    
    # Encrypt
    print(f"\n🔐 Encrypting with Sovereign Key...")
    payload_json = json.dumps(payload)
    encrypted_token = encrypt_message(payload_json, SOVEREIGN_KEY)
    
    print(f"\n✅ TOKEN GENERATED ({len(encrypted_token)} chars)")
    print("\n" + "="*80)
    print("📋 COORDINATOR ACCESS TOKEN:")
    print("="*80)
    print(encrypted_token)
    print("="*80)
    
    # Save credentials
    credentials = {
        "access_token": encrypted_token,
        "generated_at": timestamp,
        "coordinator_id": coordinator_id,
        "protocol": payload["protocol"],
        "clearance": payload["clearance"],
        "signature_preview": payload["signature"][:16],
        "usage": "Present this token to the Coordinator for authentication"
    }
    
    output_file = Path("COORDINATOR_ACCESS_TOKEN.json")
    with open(output_file, 'w') as f:
        json.dump(credentials, f, indent=2)
    
    print(f"\n💾 Credentials saved to: {output_file.absolute()}")
    print("\n✅ SUCCESS! Ready for Coordinator handshake.")
    
    return 0

if __name__ == "__main__":
    exit(main())
