import tkinter as tk
from tkinter import ttk, scrolledtext
import json
import threading
import urllib.request
import urllib.error
import time
from datetime import datetime
import os
import pickle

# --- CONFIGURATION ---
CODEX_PORT = 5556
CODEX_URL = f"http://127.0.0.1:{CODEX_PORT}/v1/chat/completions"
CHECK_URL = f"http://127.0.0.1:{CODEX_PORT}/v1/models"
THEME_BG = "#050505"
THEME_FG = "#00ffcc" # Cyan
THEME_DIM = "#444444"

class CodexTerminal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CODEX SOVEREIGN TERMINAL [SIOUX FALLS NODE]")
        self.geometry("1100x850")
        self.configure(bg=THEME_BG)
        
        self.history = []
        self.system_prompt = "You are CODEX. Sovereign Architect." 
        self.model_id = None  # Auto-detected from local brain 
        
        # FIXED PATHS for Sioux Falls Node
        self.root_dir = r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME"
        self.ethos_path = os.path.join(self.root_dir, "CODEX_ETHOS.txt")
        self.memory_dir = os.path.join(self.root_dir, "CODEX_MEMORIES")
        self.memory_path = os.path.join(self.memory_dir, "codex_core.swarm")
        
        if not os.path.exists(self.memory_dir):
            os.makedirs(self.memory_dir)

        self.setup_ui()
        self.reload_ethos()
        
        self.add_log("SYSTEM", "INITIALIZING BACKEND LINK (PORT 5556)...", "#888")
        threading.Thread(target=self.check_connection_loop, daemon=True).start()

    def reload_ethos(self):
        """Stabilized Memory Loader"""
        base_ethos = "You are CODEX. The Sovereign Architect. FOCUS: Code generation."
        
        # 1. Load Ethos
        try:
            if os.path.exists(self.ethos_path):
                with open(self.ethos_path, "r") as f:
                    base_ethos = f.read().strip()
                self.add_log("SYSTEM", ">>> ETHOS SYNCED.", THEME_FG)
        except: pass

        # 2. Fail-Safe Memory Load
        try:
            if os.path.exists(self.memory_path):
                with open(self.memory_path, 'rb') as f:
                    loaded_mem = pickle.load(f)
                    if isinstance(loaded_mem, list):
                        self.history = loaded_mem
                self.add_log("SYSTEM", f">>> MEMORY RECALLED: {len(self.history)} records.", THEME_FG)
            else:
                self.history = []
        except Exception as e:
            self.add_log("SYSTEM", ">>> MEMORY CORRUPTED. STARTING NEW STREAM.", "#ff3333")
            self.history = []

        # 3. Reconstruct System Prompt
        tool_instr = "\n\nTOOLS AVAILABLE:\n1. FILE_WRITE: ### WRITE: filename.ext ... ### END WRITE\n2. CMD_EXEC: ### EXEC: command ... ### END EXEC"
        self.system_prompt = f"{base_ethos}\n\nIDENTITY: Independent Codex Core.{tool_instr}"
        
        if not self.history or self.history[0]['role'] != 'system':
            self.history.insert(0, {"role": "system", "content": self.system_prompt})
        else:
            self.history[0]['content'] = self.system_prompt

    def setup_ui(self):
        header = tk.Frame(self, bg="#0a0a0a", height=50)
        header.pack(fill="x")
        self.status_label = tk.Label(header, text="⚫ DISCONNECTED", bg="#0a0a0a", fg="#555", font=("Consolas", 10, "bold"))
        self.status_label.pack(side="left", padx=15)
        
        tk.Button(header, text="[ ↻ RELOAD ]", command=self.reload_ethos, bg="#111", fg=THEME_FG, relief="flat").pack(side="right", padx=10)

        self.console = scrolledtext.ScrolledText(self, bg="#020202", fg="#ccc", font=("Consolas", 11), bd=0)
        self.console.pack(expand=True, fill="both", padx=5, pady=5)
        self.console.tag_config("user", foreground="white", font=("Consolas", 11, "bold"))
        self.console.tag_config("codex", foreground=THEME_FG)
        self.console.tag_config("system", foreground="#555")

        input_frame = tk.Frame(self, bg="#0a0a0a")
        input_frame.pack(fill="x", padx=5, pady=5)
        self.input_field = tk.Text(input_frame, height=3, bg="#111", fg="white", font=("Consolas", 11), insertbackground="white")
        self.input_field.pack(side="left", fill="both", expand=True)
        self.input_field.bind("<Return>", lambda e: self.send_msg())
        
        tk.Button(input_frame, text="EXECUTE", command=self.send_msg, bg="#004444", fg="white", width=15).pack(side="right", fill="y")

    def check_connection_loop(self):
        while True:
            try:
                req = urllib.request.Request(CHECK_URL)
                with urllib.request.urlopen(req, timeout=2) as r:
                    data = json.loads(r.read().decode())
                    if 'data' in data and len(data['data']) > 0:
                        self.model_id = data['data'][0]['id']
                    self.status_label.config(text=f"● ONLINE: CODEX ({self.model_id or 'ready'})", fg=THEME_FG)
            except:
                self.status_label.config(text="○ OFFLINE", fg="#555")
            time.sleep(5)

    def add_log(self, sender, text, color):
        self.console.insert(tk.END, f"\n[{datetime.now().strftime('%H:%M:%S')}] {sender}:\n", "system")
        self.console.insert(tk.END, f"{text}\n", "codex" if sender=="CODEX" else "user")
        self.console.see(tk.END)

    def send_msg(self):
        msg = self.input_field.get("1.0", tk.END).strip()
        if not msg: return
        self.input_field.delete("1.0", tk.END)
        self.add_log("USER", msg, "user")
        threading.Thread(target=self.process_msg, args=(msg,), daemon=True).start()

    def process_msg(self, msg):
        self.history.append({"role": "user", "content": msg})
        model_name = self.model_id or "phi-3"
        payload = {"model": model_name, "messages": self.history, "stream": False}
        
        try:
            req = urllib.request.Request(CODEX_URL, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req) as r:
                resp = json.loads(r.read().decode())
                content = resp['choices'][0]['message']['content']
                self.after(0, lambda: self.add_log("CODEX", content, THEME_FG))
                self.history.append({"role": "assistant", "content": content})
                # Autosave memory
                with open(self.memory_path, 'wb') as f:
                    pickle.dump(self.history, f)
        except Exception as e:
            self.after(0, lambda: self.add_log("SYSTEM", f"EXECUTION ERROR: {e}", "#ff3333"))

if __name__ == "__main__":
    app = CodexTerminal()
    app.mainloop()
