#!/usr/bin/env python3
"""
COORDINATOR ACCESS GENERATOR
Generates encrypted authentication credentials for secure Coordinator handshake
Uses Nexus Cipher infrastructure + Master Key validation
"""

import os
import sys
import json
import base64
import hashlib
import secrets
import time
from pathlib import Path

# Add cipher path
sys.path.insert(0, r"h:\Rabbass_Bridge\NEXUS")
try:
    from nexus_cipher import NexusCipher
except ImportError:
    print("ERROR: Cannot import nexus_cipher from h:\\Rabbass_Bridge\\NEXUS")
    sys.exit(1)

class CoordinatorAccessGenerator:
    def __init__(self):
        self.vault_path = Path(r"h:\Rabbass_Bridge\RabbassBridge_Beta_Jason\secrets_vault")
        self.encrypted_keys_dir = self.vault_path / "encrypted_keys"
        self.master_key_file = self.vault_path / "encryption.key"
        
        # Configure cipher with correct key path
        self.cipher = NexusCipher()
        # Set the key file to the correct location in SECRETS_VAULT
        sovereign_key = Path(r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\SECRETS_VAULT\NEXUS_SOVEREIGN_KEY.key")
        if sovereign_key.exists():
            self.cipher.key_file = str(sovereign_key)
        else:
            # Fallback: use master encryption key
            self.cipher.key_file = str(self.master_key_file)
        
    def load_master_key(self):
        """Loads the master encryption key"""
        if not self.master_key_file.exists():
            print(f"❌ Master key not found: {self.master_key_file}")
            return None
        
        with open(self.master_key_file, 'r') as f:
            key = f.read().strip()
            print(f"✅ Master key loaded: {key[:10]}...{key[-10:]}")
            return key
    
    def verify_vault_integrity(self):
        """Verifies the encrypted keys vault"""
        print("\n🔍 Verifying vault integrity...")
        
        if not self.encrypted_keys_dir.exists():
            print(f"❌ Encrypted keys directory not found")
            return False
        
        key_files = list(self.encrypted_keys_dir.glob("master_key_*.json"))
        print(f"✅ Found {len(key_files)} encrypted key files")
        
        # Load most recent
        if key_files:
            latest = sorted(key_files, reverse=True)[0]
            print(f"📄 Latest key: {latest.name}")
            
            with open(latest, 'r') as f:
                key_data = json.load(f)
                print(f"   Algorithm: {key_data.get('algorithm')}")
                print(f"   Version: {key_data.get('key_version')}")
                print(f"   Timestamp: {key_data.get('timestamp')}")
                return True
        
        return False
    
    def generate_handshake_token(self, coordinator_id="COORDINATOR_PRIME_001"):
        """Generates a secure handshake token for coordinator authentication"""
        print(f"\n🔐 Generating handshake token for: {coordinator_id}")
        
        # Create authentication payload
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
        signature = hashlib.sha256(sig_data).hexdigest()
        payload["signature"] = signature
        
        # Encrypt using Nexus Cipher
        payload_json = json.dumps(payload, indent=2)
        print(f"\n📦 Payload structure:")
        print(payload_json)
        
        # Encrypt
        encrypted_token = self.cipher.encrypt(payload_json)
        
        if encrypted_token:
            print(f"\n✅ HANDSHAKE TOKEN GENERATED")
            print(f"Token length: {len(encrypted_token)} chars")
            return encrypted_token, payload
        else:
            print("\n❌ Token generation failed")
            return None, None
    
    def generate_coordinator_credentials(self):
        """Full credential generation workflow"""
        print("="*80)
        print("🌌 NEXUS COORDINATOR ACCESS GENERATOR v1.0")
        print("="*80)
        
        # Step 1: Verify vault
        if not self.verify_vault_integrity():
            print("\n⚠️ Vault integrity check failed - proceeding with caution")
        
        # Step 2: Load master key
        master_key = self.load_master_key()
        if not master_key:
            return None
        
        # Step 3: Generate handshake token
        token, payload = self.generate_handshake_token()
        
        if not token:
            return None
        
        # Step 4: Create credential package
        credentials = {
            "access_token": token,
            "generated_at": time.time(),
            "coordinator_id": payload["coordinator_id"],
            "protocol": payload["protocol"],
            "clearance": payload["clearance"],
            "usage": "Present this token to the Coordinator for authentication",
            "verification_signature": payload["signature"][:16]
        }
        
        # Save to secure location
        output_file = Path(r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME") / "COORDINATOR_ACCESS_TOKEN.json"
        with open(output_file, 'w') as f:
            json.dump(credentials, f, indent=2)
        
        print(f"\n💾 Credentials saved to: {output_file}")
        print("\n" + "="*80)
        print("📋 ACCESS TOKEN (Copy this):")
        print("="*80)
        print(token)
        print("="*80)
        
        return credentials

def main():
    """Main execution"""
    generator = CoordinatorAccessGenerator()
    
    print("\n🚀 Initiating Coordinator Access Generation...")
    credentials = generator.generate_coordinator_credentials()
    
    if credentials:
        print("\n✅ SUCCESS! Credentials ready for Coordinator handshake.")
        print("\n📡 Next steps:")
        print("   1. Present the ACCESS_TOKEN to the Coordinator")
        print("   2. Await validation response")
        print("   3. Establish secure communication channel")
        
        # Verify decryption works
        print("\n🔄 Verifying token integrity (decryption test)...")
        cipher = NexusCipher()
        decrypted = cipher.decrypt(credentials["access_token"])
        
        if decrypted and not decrypted.startswith("[DECRIPTION FAILED]"):
            print("✅ Token verified - decryption successful")
            print(f"   Coordinator ID confirmed: {credentials['coordinator_id']}")
        else:
            print("⚠️ Warning: Token decryption test failed")
    else:
        print("\n❌ Credential generation failed")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
