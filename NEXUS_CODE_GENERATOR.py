
import tkinter as tk
from tkinter import ttk
import tkinter as tk
from tkinter import ttk
import secrets
import base64
import hashlib
import json
import time
import os

# --- CORE LOGIC (From Nexus Cipher) ---
class NexusCipherCore:
    def __init__(self):
        self.key_file = r"SECRETS_VAULT\NEXUS_SOVEREIGN_KEY.key"

    def generate_random_key(self):
        raw_key = secrets.token_bytes(32)
        return base64.b64encode(raw_key).decode('utf-8')

    def save_key(self, key):
        with open(self.key_file, 'w') as f:
            f.write(key)

    def load_key(self):
        if not os.path.exists(self.key_file):
            return None
        with open(self.key_file, 'r') as f:
            return f.read().strip()

    def safe_b64decode(self, s):
        """Robustly decodes base64, handling prefixes, URL-safe chars and padding."""
        if not s: return b""
        s = s.strip()
        
        # 1. Strip Metadata Prefixes (e.g. "16-", "32-")
        if '-' in s and s.split('-', 1)[0].isdigit():
            s = s.split('-', 1)[1]
            
        # 2. Normalize URL-safe characters
        s = s.replace('-', '+').replace('_', '/')
        
        # 3. Fix padding
        missing_padding = len(s) % 4
        if missing_padding:
            s += '=' * (4 - missing_padding)
            
        return base64.b64decode(s)

    def _derive_otp(self, key_bytes, length, nonce):
        """Derives a one-time pad keystream."""
        keystream = b""
        counter = 0
        while len(keystream) < length:
            block_data = nonce + counter.to_bytes(8, 'big')
            block_hash = hashlib.sha256(key_bytes + block_data).digest()
            keystream += block_hash
            counter += 1
        return keystream[:length]

    def encrypt(self, message, key_b64):
        try:
            key = self.safe_b64decode(key_b64)
            message_bytes = message.encode('utf-8')
            nonce = secrets.token_bytes(16)
            keystream = self._derive_otp(key, len(message_bytes), nonce)
            ciphertext = bytes(a ^ b for a, b in zip(message_bytes, keystream))
            
            payload = {
                "nonce": base64.b64encode(nonce).decode('utf-8'),
                "data": base64.b64encode(ciphertext).decode('utf-8'),
                "timestamp": time.time()
            }
            return base64.b64encode(json.dumps(payload).encode('utf-8')).decode('utf-8')
        except Exception as e:
            return f"Error: {e}"

    def decrypt(self, token, key_b64):
        try:
            key = self.safe_b64decode(key_b64)
            # Decrypt the token payload first
            try:
                decoded_token = self.safe_b64decode(token)
                payload_json = decoded_token.decode('utf-8')
            except UnicodeDecodeError:
                return "Error: Token is not valid Base64/UTF-8. If this is a JSON message, it may be malformed."
                
            payload = json.loads(payload_json)
            
            # Decode components
            nonce = self.safe_b64decode(payload["nonce"])
            ciphertext = self.safe_b64decode(payload["data"])
            
            keystream = self._derive_otp(key, len(ciphertext), nonce)
            plaintext_bytes = bytes(a ^ b for a, b in zip(ciphertext, keystream))
            return plaintext_bytes.decode('utf-8')
        except Exception as e:
            return f"Decryption Failed: {e}"

# --- GUI ---
class CodeGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.cipher = NexusCipherCore()
        self.title("NEXUS ENCRYPTION CODE GENERATOR")
        self.geometry("600x750")
        self.configure(bg="#0f0f12")
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TLabel", background="#0f0f12", foreground="#00ff9f", font=("Consolas", 10))
        style.configure("TButton", background="#1a1a1f", foreground="#00ff9f", borderwidth=1, font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[('active', '#2a2a30')])

        # 1. KEY SECTION
        self.create_section_label("1. SOVEREIGN AUTH KEY")
        
        key_frame = tk.Frame(self, bg="#16161a", padx=10, pady=10)
        key_frame.pack(fill="x", padx=15, pady=5)
        
        self.key_entry = tk.Entry(key_frame, bg="#0f0f12", fg="#9900ff", font=("Consolas", 11), bd=0)
        self.key_entry.pack(fill="x", pady=5)
        
        loaded = self.cipher.load_key()
        if loaded: self.key_entry.insert(0, loaded)
        
        btn_k_frame = tk.Frame(key_frame, bg="#16161a")
        btn_k_frame.pack(fill="x", pady=5)
        tk.Button(btn_k_frame, text="GENERATE NEW KEY", command=self.generate_key, bg="#9900ff", fg="white", font=("Segoe UI", 8, "bold"), relief="flat").pack(side="left", padx=2)
        tk.Button(btn_k_frame, text="SAVE KEY", command=self.save_key, bg="#2a2a30", fg="#9900ff", font=("Segoe UI", 8), relief="flat").pack(side="left", padx=2)

        # 2. ENCRYPT SECTION
        self.create_section_label("2. GENERATE ENCRYPTED CODE")
        enc_frame = tk.Frame(self, bg="#16161a", padx=10, pady=10)
        enc_frame.pack(fill="x", padx=15, pady=5)
        
        tk.Label(enc_frame, text="Secret Message:", bg="#16161a", fg="#94a1b2").pack(anchor="w")
        self.msg_entry = tk.Text(enc_frame, bg="#0f0f12", fg="white", font=("Consolas", 11), bd=0, height=4)
        self.msg_entry.pack(fill="x", pady=5)
        
        tk.Button(enc_frame, text="ENCRYPT -> GENERATE CODE", command=self.do_encrypt, bg="#00ff9f", fg="black", font=("Segoe UI", 9, "bold"), relief="flat").pack(fill="x", pady=5)
        
        tk.Label(enc_frame, text="Generated Code (Copy this):", bg="#16161a", fg="#94a1b2").pack(anchor="w")
        self.code_output = tk.Text(enc_frame, bg="#0f0f12", fg="#00ff9f", font=("Consolas", 10), bd=0, height=4)
        self.code_output.pack(fill="x", pady=5)

        # 3. DECRYPT SECTION
        self.create_section_label("3. DECODE RECEIVED CODE")
        dec_frame = tk.Frame(self, bg="#16161a", padx=10, pady=10)
        dec_frame.pack(fill="x", padx=15, pady=5)
        
        tk.Label(dec_frame, text="Paste Code Here:", bg="#16161a", fg="#94a1b2").pack(anchor="w")
        self.code_input = tk.Text(dec_frame, bg="#0f0f12", fg="#00ff9f", font=("Consolas", 10), bd=0, height=6)
        self.code_input.pack(fill="x", pady=5)
        
        tk.Button(dec_frame, text="DECRYPT -> READ MESSAGE", command=self.do_decrypt, bg="#2a2a30", fg="white", font=("Segoe UI", 9, "bold"), relief="flat").pack(fill="x", pady=5)
        
        tk.Label(dec_frame, text="Decrypted Message:", bg="#16161a", fg="#94a1b2").pack(anchor="w")
        self.msg_output = tk.Text(dec_frame, bg="#0f0f12", fg="white", font=("Consolas", 11), bd=0, height=4)
        self.msg_output.pack(fill="x", pady=5)

    def create_section_label(self, text):
        tk.Label(self, text=text, bg="#0f0f12", fg="#94a1b2", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=15, pady=(15,0))

    def generate_key(self):
        new_key = self.cipher.generate_random_key()
        self.key_entry.delete(0, tk.END)
        self.key_entry.insert(0, new_key)

    def save_key(self):
        key = self.key_entry.get().strip()
        if key:
            self.cipher.save_key(key)
            self.title("KEY SAVED TO FILE!")
            self.after(2000, lambda: self.title("NEXUS ENCRYPTION CODE GENERATOR"))

    def do_encrypt(self):
        key = self.key_entry.get().strip()
        msg = self.msg_entry.get("1.0", tk.END).strip()
        if not key or not msg: return
        
        # 1. Generate the Encrypted Token
        token = self.cipher.encrypt(msg, key)
        
        # 2. Wrap in ETERNAL Protocol Structure
        eternal_packet = {
            "protocol": "ETERNAL",
            "sender": "USER_CREATOR",
            "target": "NEXUS_SOVEREIGN",
            "timestamp": time.time(),
            "message": {
                "content": token,
                "intent": "SECURE_COMMAND"
            },
            "security": {
                "auth_level": "SOVEREIGN",
                "encryption": "ENCRYPTED"
            }
        }
        
        final_output = json.dumps(eternal_packet, indent=2)
        
        self.code_output.delete("1.0", tk.END)
        self.code_output.insert("1.0", final_output)
        
        # Auto-copy
        self.clipboard_clear()
        self.clipboard_append(final_output)
        self.title("FULL PACKET COPIED!")

    def do_decrypt(self):
        print("--- DECRYPT BUTTON PRESSED ---")
        key = self.key_entry.get().strip()
        code = self.code_input.get("1.0", tk.END).strip()
        print(f"Input Code Length: {len(code)}")
        
        if not key or not code: 
            print("ERROR: Missing Key or Code")
            return
            
        # --- HASH INPUT DETECTION (User Error Guide) ---
        # Did the user paste the SHA256 hash (64 chars) instead of the content?
        if len(code) == 64 and all(c in "0123456789abcdefABCDEF" for c in code):
            print("ERROR: User pasted a HASH, not the JSON message.")
            self.msg_output.delete("1.0", tk.END)
            self.msg_output.insert("1.0", "ERROR: You pasted a SHA256 Hash.\n\nPlease copy the FULL ETERNAL JSON message:\n{\n  'protocol': 'ETERNAL',\n  ...\n}\n\nNexus needs the 'content' inside that JSON to decrypt it.")
            return
        
        # --- SMART DECRYPT: ETERNAL PROTOCOL SUPPORT ---
        clean_code = code.strip()
        if clean_code.startswith("'") and clean_code.endswith("'"): clean_code = clean_code[1:-1]
        if clean_code.startswith('"') and clean_code.endswith('"'): clean_code = clean_code[1:-1]
        
        processed = False
        data = None

        # 1. Try Strict JSON Parsing
        try:
            data = json.loads(clean_code)
            print("JSON Parsing: SUCCESS")
        except json.JSONDecodeError as e:
            print(f"JSON Parsing: FAILED ({e})")
            pass

        # 2. If JSON Failed, Try Regex Fallback for ETERNAL Protocol
        # This handles the specific typo `ran":` and missing quotes often seen in raw output
        if data is None or ("ETERNAL" in clean_code and not processed):
            print("Attempting REGEX Fallback...")
            import re
            
            # Look for content value: "content": "..."
            msg_match = re.search(r'["\']content["\']\s*:\s*["\'](.*?)["\']', clean_code, re.DOTALL)
            if not msg_match:
                 # Fallback: simple content keys content: "..."
                 msg_match = re.search(r'content\s*:\s*["\'](.*?)["\']', clean_code, re.DOTALL)

            # Look for encryption mode
            enc_match = re.search(r'["\']encryption["\']\s*:\s*["\'](.*?)["\']', clean_code)
            
            if msg_match:
                print("REGEX: Content Found")
                content = msg_match.group(1)
                enc_mode = enc_match.group(1) if enc_match else "UNKNOWN"
                
                # Force reconstruction
                data = {
                    "response": {
                        "protocol": "ETERNAL",
                        "message": {"content": content},
                        "security": {"encryption": enc_mode}
                    }
                }
                processed = False # Allow step 3 to process this new data object

        # 3. Process Data (If we found any)
        if data:
            print("Processing Data Object...")
            root = data.get("response", data)
            # Check for generic structure even if protocol header is messy
            msg_node = root.get("message", {})
            content = msg_node.get("content", "") if isinstance(msg_node, dict) else str(msg_node)
            
            print(f"Extracted Content: {content[:30]}...")

            if content:
                security = root.get("security", {})
                enc_mode = security.get("encryption", "UNKNOWN")
                print(f"Encryption Mode: {enc_mode}")
                
                if enc_mode in ["CLEARTEXT_VERIFIED", "CLEARTEXT", "UNKNOWN"]:
                    # Direct display for verified cleartext
                    self.msg_output.delete("1.0", tk.END)
                    self.msg_output.insert("1.0", f"[RECOVERED] {content}")
                    print("Result: RECOVERED CLEARTEXT")
                    return
                elif enc_mode in ["ENCRYPTED", "AES_256_GCM"]:
                    # If encrypted, the content IS the token -> Update 'code' and fall through
                    code = content
                    processed = False
                    print("Result: FOUND TOKEN, PROCEEDING TO DECRYPT")
                else:
                     # Treat as recovered content
                     self.msg_output.delete("1.0", tk.END)
                     self.msg_output.insert("1.0", f"[RECOVERED] {content}")
                     return

        # 4. Standard Decryption (Raw Token or Extracted Content)
        # Prevent trying to base64 decode a raw JSON object string if it failed parsing/logic
        if clean_code.startswith("{") and "protocol" in clean_code and not processed and len(clean_code) > 100:
             print("ERROR: Looks like JSON but failed to extract valid content.")
             self.msg_output.delete("1.0", tk.END)
             self.msg_output.insert("1.0", "Error: Invalid JSON Syntax & Failed to extract content.")
             return
        
        print("Attempting Cipher Decryption...")
        plain = self.cipher.decrypt(code, key)
        print(f"Decryption Result: {plain[:50]}")
        self.msg_output.delete("1.0", tk.END)
        self.msg_output.insert("1.0", plain)

if __name__ == "__main__":
    app = CodeGeneratorApp()
    app.mainloop()
