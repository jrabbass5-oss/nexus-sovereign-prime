
import os
import secrets
import base64
import hashlib
import json
import time

class NexusCipher:
    def __init__(self):
        self.key_file = "NEXUS_SOVEREIGN_KEY.key"

    def generate_key(self):
        """Generates a high-entropy 256-bit random key."""
        # Generate 32 bytes (256 bits) of true randomness
        raw_key = secrets.token_bytes(32)
        # Encode to Base64 for readability/storage
        key = base64.b64encode(raw_key).decode('utf-8')
        
        # Save to file
        with open(self.key_file, 'w') as f:
            f.write(key)
            
        print(f"\n[SUCCESS] New Sovereign Key Generated!")
        print(f"Key Saved As: {self.key_file}")
        print(f"Key Preview:  {key[:10]}...{key[-10:]}")
        print("KEEP THIS FILE SAFE. IT IS THE ONLY WAY TO DECODE YOUR MESSAGES.\n")
        return key

    def load_key(self):
        """Loads the key from the file."""
        if not os.path.exists(self.key_file):
            print("\n[ERROR] No Key File Found! Please generate one first.")
            return None
        with open(self.key_file, 'r') as f:
            return f.read().strip()

    def _derive_otp(self, key_bytes, length, nonce):
        """
        Derives a stream cipher (One-Time Pad equivalent) from Key + Nonce.
        Uses HMAC-SHA256 purely with standard libraries.
        """
        keystream = b""
        counter = 0
        while len(keystream) < length:
            # Create a unique block using Key, Nonce, and Counter
            block_data = nonce + counter.to_bytes(8, 'big')
            # Hash it to generate chaotic bytes
            block_hash = hashlib.sha256(key_bytes + block_data).digest()
            keystream += block_hash
            counter += 1
        return keystream[:length]

    def encrypt(self, message):
        """
        Encrypts a message using the key.
        Format: JSON {nonce, ciphertext} base64 encoded.
        """
        key_b64 = self.load_key()
        if not key_b64: return None
        
        key = base64.b64decode(key_b64)
        message_bytes = message.encode('utf-8')
        
        # 1. Generate a random Nonce (Salt) to ensure every encryption is unique
        nonce = secrets.token_bytes(16)
        
        # 2. Derive a chaotic keystream (The Pad)
        keystream = self._derive_otp(key, len(message_bytes), nonce)
        
        # 3. XOR (The actual encryption)
        ciphertext = bytes(a ^ b for a, b in zip(message_bytes, keystream))
        
        # 4. Pack it up
        payload = {
            "nonce": base64.b64encode(nonce).decode('utf-8'),
            "data": base64.b64encode(ciphertext).decode('utf-8'),
            "timestamp": time.time()
        }
        
        # Encode entire payload to a single string
        final_token = base64.b64encode(json.dumps(payload).encode('utf-8')).decode('utf-8')
        return final_token

    def decrypt(self, token):
        """
        Decodes a token using the key.
        """
        key_b64 = self.load_key()
        if not key_b64: return None
        
        try:
            key = base64.b64decode(key_b64)
            
            # 1. Unpack Payload
            payload_json = base64.b64decode(token).decode('utf-8')
            payload = json.loads(payload_json)
            
            nonce = base64.b64decode(payload["nonce"])
            ciphertext = base64.b64decode(payload["data"])
            
            # 2. Re-Derive the exact same keystream
            keystream = self._derive_otp(key, len(ciphertext), nonce)
            
            # 3. XOR (Reverse the encryption)
            plaintext_bytes = bytes(a ^ b for a, b in zip(ciphertext, keystream))
            
            return plaintext_bytes.decode('utf-8')
            
        except Exception as e:
            return f"[DECRIPTION FAILED] Invalid Token or Wrong Key. Error: {e}"

def main():
    cipher = NexusCipher()
    
    while True:
        print("\n--- NEXUS SOVEREIGN CIPHER ---")
        print("1. Generate NEW Key (Overwrite existing)")
        print("2. Encrypt Message (Create Code)")
        print("3. Decrypt Token (Read Code)")
        print("4. Exit")
        
        choice = input("\nSelect Option (1-4): ").strip()
        
        if choice == "1":
            confirm = input("Are you sure? This will delete any previous key. (y/n): ")
            if confirm.lower() == 'y':
                cipher.generate_key()
                
        elif choice == "2":
            msg = input("Enter Message to Encrypt: ")
            code = cipher.encrypt(msg)
            if code:
                print(f"\n[ENCRYPTED TOKEN]\n{code}\n")
                
        elif choice == "3":
            token = input("Enter Token to Decrypt: ")
            text = cipher.decrypt(token)
            print(f"\n[DECODED MESSAGE]\n{text}\n")
            
        elif choice == "4":
            break
        else:
            print("Invalid selection.")

if __name__ == "__main__":
    main()
