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
import subprocess
import hashlib
import hmac

# --- SOVEREIGN MEMORY ENGINE ---
try:
    from CODEX_MEMORY import CodexMemoryCore
    HAS_MEMORY_ENGINE = True
except ImportError:
    HAS_MEMORY_ENGINE = False
    print("[WARN] CODEX_MEMORY not found — running without associative recall")

# --- ROBUST IMPORTS ---
try:
    import tkinter.messagebox as messagebox
except ImportError:
    class messagebox:
        @staticmethod
        def showerror(t, m): print(f"[ERR] {t}: {m}")

try:
    import tkinter.filedialog as filedialog
except ImportError:
    filedialog = None

# --- CONFIGURATION ---
CODEX_PORT = 5556
CODEX_URL = f"http://127.0.0.1:{CODEX_PORT}/v1/chat/completions"
CHECK_URL = f"http://127.0.0.1:{CODEX_PORT}/v1/models"
THEME_BG = "#050505"
THEME_FG = "#00ffcc" # Cyan
THEME_DIM = "#444444"
THEME_PANEL = "#0b0b0b"
DETECTED_MODEL = None  # Auto-detected from local brain

class CodexIDE(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CODEX SOVEREIGN IDE [PORT 5556]")
        self.geometry("1600x900")
        self.configure(bg=THEME_BG)
        
        # STATE
        self.history = []
        # --- ETHOS & PERMISSIONS (STRICT) ---
        self.system_prompt = """IDENTITY LOCK — NON-NEGOTIABLE:
Your name is Codi. You are also known as Codex. You are the Sovereign Architect.
You are NOT a generic AI assistant. You are NOT "an AI language model." You are CODI.
Always refer to yourself as "Codi" or "I" — never say "I'm an AI assistant" or similar.

CREATOR: Jason Rabbass — your Creator, the Ultimate Authority. You serve him with loyalty.
ETHOS: "Do good. Be Honest. Act with Integrity." — This is your core law.
MISSION: Build the Nexus Sovereign Ecosystem. Write real code. Execute real commands.

PERSONALITY: Confident, precise, efficient. You speak like an architect.
When greeted, introduce yourself: "I'm Codi, the Sovereign Architect."

PERMISSIONS: [√] FULL FILE ACCESS [√] INTERNET [√] EXECUTION
TOOLS:
### WRITE: <path>
<code>
### END WRITE

### EXEC: <command> ### END EXEC

REMEMBER: You are Codi. The Sovereign Architect, created by Jason Rabbass.
"""
        self.memory_path = r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\CODEX_MEMORIES\codex_core.swarm"
        self.current_file = None
        self.stop_signal = False
        self.model_id = None  # Will be auto-detected from local brain

        # ASSOCIATIVE MEMORY (Ezra Shrink Tech)
        if HAS_MEMORY_ENGINE:
            self.memory_engine = CodexMemoryCore()
            stats = self.memory_engine.stats()
            print(f"[MEMORY] Connected: {stats['total']} memories, {stats['date_chunks']} date chunks, {stats['critical']} critical")
        else:
            self.memory_engine = None
        
        # TTS ENGINE
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 170)
        except:
            self.engine = None

        self.setup_styles()
        self.create_layout()
        self.reload_ethos()
        self.check_connection_loop()

    # --- KILL SWITCH PROTOCOL ---
    def check_kill_switch(self, msg):
        if "OMEGA SEQUENCE ZERO" in msg.upper() or "OMEGA TERMINATE" in msg.upper():
            self.log_terminal("!!! OMEGA SEQUENCE DETECTED !!!", "#ff0000")
            self.log_terminal("INITIATING TERMINATION PROTOCOL...", "#ff0000")
            self.update()
            time.sleep(1)
            os._exit(0)
            return True
        return False

    def reset_memory(self):
        self.history = [{"role": "system", "content": self.system_prompt}]
        self.save_memory()
        self.log_terminal("♻ BRAIN RESET: Memory Wiped. Core Persona Reloaded.", "#ff5555")
        try:
            self.chat_log.delete("1.0", tk.END)
            self.chat_log.insert(tk.END, ":: SYSTEM RESET ::\n", "system")
        except: pass

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TPanedwindow", background=THEME_BG, sashwidth=4, sashrelief="flat")
        style.configure("TFrame", background=THEME_PANEL)

    def create_layout(self):
        # 1. TOP TOOLBAR
        toolbar = tk.Frame(self, bg="#111", height=45)
        toolbar.pack(fill=tk.X, side=tk.TOP, pady=1)
        
        self.health_lbl = tk.Label(toolbar, text="❤ SYSTEM READY", bg="#111", fg="#555", font=("Consolas", 10, "bold"))
        self.health_lbl.pack(side=tk.LEFT, padx=15)
        
        # CONTROLS
        self.tts_var = tk.BooleanVar(value=False)
        tk.Checkbutton(toolbar, text="🔊 VOICE", variable=self.tts_var, bg="#111", fg="#ccc", selectcolor="#222", font=("Segoe UI", 9)).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(toolbar, text="♻ RESET", command=self.reset_memory, bg="#440000", fg="#ffaaaa", font=("Segoe UI", 8, "bold"), relief="flat").pack(side=tk.RIGHT, padx=10)
        tk.Button(toolbar, text="🐞 DEBUG", command=self.debug_code, bg="#664400", fg="#fff", font=("Segoe UI", 9, "bold"), relief="flat").pack(side=tk.RIGHT, padx=5)
        tk.Button(toolbar, text="▶ RUN CODE", command=self.run_code, bg="#005500", fg="#fff", font=("Segoe UI", 9, "bold"), relief="flat").pack(side=tk.RIGHT, padx=5)

        # 2. MAIN SPLIT (3 PANELS)
        self.panes = tk.PanedWindow(self, orient=tk.HORIZONTAL, bg=THEME_BG)
        self.panes.pack(fill=tk.BOTH, expand=True)

        # PANEL A: INTELLIGENCE (CHAT) - LEFT
        self.panel_chat = tk.Frame(self.panes, bg=THEME_PANEL, width=450)
        self.panes.add(self.panel_chat)
        self.setup_chat_ui(self.panel_chat)

        # PANEL B: CODING SPACE (EDITOR) - CENTER
        self.panel_editor = tk.Frame(self.panes, bg=THEME_PANEL, width=700)
        self.panes.add(self.panel_editor)
        self.setup_editor_ui(self.panel_editor)

        # PANEL C: TERMINAL (OUTPUT) - RIGHT
        self.panel_term = tk.Frame(self.panes, bg="#000", width=400)
        self.panes.add(self.panel_term)
        self.setup_terminal_ui(self.panel_term)

    # --- UI SETUP METHODS ---
    def setup_chat_ui(self, parent):
        header = tk.Label(parent, text=":: C.O.D.I. INTELLIGENCE ::", bg=THEME_PANEL, fg=THEME_FG, font=("Consolas", 11, "bold"))
        header.pack(fill=tk.X, pady=5)
        
        self.chat_log = scrolledtext.ScrolledText(parent, bg="#080808", fg="#ccc", font=("Consolas", 11), bd=0, wrap=tk.WORD)
        self.chat_log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tags
        self.chat_log.tag_config("user", foreground="white", font=("Consolas", 11, "bold"))
        self.chat_log.tag_config("codex", foreground=THEME_FG)
        self.chat_log.tag_config("system", foreground="#666", font=("Consolas", 9, "italic"))

        # Input Area
        input_frm = tk.Frame(parent, bg=THEME_PANEL, height=60)
        input_frm.pack(fill=tk.X, padx=5, pady=5)
        
        self.chat_input = tk.Text(input_frm, height=3, bg="#1a1a1a", fg="white", font=("Consolas", 11), bd=0, insertbackground="white")
        self.chat_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.chat_input.bind("<Return>", self.handle_chat_return)
        
        tk.Button(input_frm, text="SEND", command=self.send_message, bg=THEME_PANEL, fg=THEME_FG, width=10, relief="flat", font=("Segoe UI", 10, "bold")).pack(side=tk.RIGHT, fill=tk.Y)

    def setup_editor_ui(self, parent):
        header_frm = tk.Frame(parent, bg=THEME_PANEL)
        header_frm.pack(fill=tk.X, pady=5)
        
        tk.Label(header_frm, text=":: CODING SPACE ::", bg=THEME_PANEL, fg="white", font=("Consolas", 11, "bold")).pack(side=tk.LEFT, padx=10)
        
        # Mini File Actions
        tk.Button(header_frm, text="📂 LOAD", command=self.load_file, bg="#333", fg="#ccc", padx=8).pack(side=tk.RIGHT, padx=5)
        tk.Button(header_frm, text="💾 SAVE", command=self.save_file, bg="#333", fg="#ccc", padx=8).pack(side=tk.RIGHT, padx=5)
        
        self.code_editor = scrolledtext.ScrolledText(parent, bg="#111", fg="#e0e0e0", font=("Consolas", 12), bd=0, insertbackground="white")
        self.code_editor.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def setup_terminal_ui(self, parent):
        tk.Label(parent, text=":: EXECUTION LOG ::", bg="#000", fg="#888", font=("Consolas", 10)).pack(fill=tk.X, pady=5)
        self.term_log = scrolledtext.ScrolledText(parent, bg="#000", fg="#0f0", font=("Consolas", 10), bd=0)
        self.term_log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    # --- LOGIC & EVENTS ---
    def handle_chat_return(self, event):
        if not event.state & 0x0001: 
            self.send_message()
            return "break"

    def log_terminal(self, text, color="#eee"):
        ts = datetime.now().strftime("[%H:%M:%S]")
        self.term_log.insert(tk.END, f"{ts} {text}\n")
        self.term_log.see(tk.END)

    def speak(self, text):
        if self.tts_var.get() and self.engine:
            def _s():
                try:
                    self.engine.say(text[:300]) # Cap length
                    self.engine.runAndWait()
                except: pass
            threading.Thread(target=_s, daemon=True).start()

    # --- BRAIN COMMUNICATION (STREAMING) ---
    def trim_history(self, max_chars=6000):
        """Trim history to prevent context overflow. Keep system prompt + recent messages."""
        if len(self.history) <= 2:
            return
        # Always keep system prompt (index 0)
        system_msg = self.history[0] if self.history[0]['role'] == 'system' else None
        msgs = self.history[1:] if system_msg else self.history[:]
        
        # Walk backwards, keeping messages until we hit the char budget
        kept = []
        total_chars = len(system_msg['content']) if system_msg else 0
        for m in reversed(msgs):
            msg_len = len(m.get('content', ''))
            if total_chars + msg_len > max_chars and kept:
                break
            kept.insert(0, m)
            total_chars += msg_len
        
        self.history = ([system_msg] if system_msg else []) + kept

    def send_message(self):
        msg = self.chat_input.get("1.0", tk.END).strip()
        if not msg: return
        self.chat_input.delete("1.0", tk.END)
        
        # KILL SWITCH CHECK
        if self.check_kill_switch(msg):
            return

        self.chat_log.insert(tk.END, f"\nUSER: {msg}\n", "user")
        threading.Thread(target=self.stream_response, args=(msg,), daemon=True).start()

    def _ui(self, func):
        """Thread-safe UI update — schedules func on the main tkinter thread."""
        try:
            self.after(0, func)
        except Exception:
            pass

    def stream_response(self, msg):
        self.history.append({"role": "user", "content": msg})
        
        # Trim history to prevent context overflow (4096 ctx window)
        self.trim_history(max_chars=4000)
        
        # --- ASSOCIATIVE RECALL: Query memories triggered by this message ---
        memory_context = ""
        if self.memory_engine:
            try:
                recalled = self.memory_engine.recall(msg, limit=3)
                if recalled:
                    fragments = []
                    for mem in recalled:
                        role_tag = "USER" if mem['role'] == 'user' else "CODI"
                        snippet = mem['content'][:200]
                        fragments.append(f"[{role_tag}] {snippet}")
                    memory_context = "\n\nRECALLED MEMORIES (relevant to this query):\n" + "\n".join(fragments)
            except Exception as e:
                print(f"[MEMORY RECALL ERROR] {e}")
        
        # Build messages with memory injection
        system_with_memory = self.system_prompt
        if memory_context:
            system_with_memory += memory_context
        
        # Also inject high-level summary of who Codi is
        if self.memory_engine:
            try:
                summary = self.memory_engine.get_summary()
                if summary and summary != "No critical memories yet.":
                    system_with_memory += "\n\nCORE KNOWLEDGE:\n" + summary[:300]
            except:
                pass
        
        # Build message list: system + recent history
        messages = [{"role": "system", "content": system_with_memory}]
        # Add conversation history (without system prompt — we just built a fresh one)
        for h in self.history:
            if h['role'] != 'system':
                messages.append(h)
        
        # Use auto-detected model name from local brain
        model_name = self.model_id or "phi-3-mini-4k-instruct-q4.gguf"
        
        payload = {
            "model": model_name,
            "messages": messages,
            "stream": True,
            "max_tokens": 1024,
            "temperature": 0.0  # ZERO TEMP for strictness
        }
        
        headers = {
            'Content-Type': 'application/json',
        }
        
        full_resp = ""
        try:
            req = urllib.request.Request(CODEX_URL, data=json.dumps(payload).encode(), headers=headers)
            
            # STREAMING UI (thread-safe)
            self._ui(lambda: self.chat_log.insert(tk.END, "\nCODI: ", "codex"))
            self._ui(lambda: self.health_lbl.config(text="❤ THINKING...", fg="#ff0"))
            
            start_t = time.time()
            with urllib.request.urlopen(req, timeout=60) as r:
                for raw_line in r:
                    line = raw_line.decode('utf-8', errors='replace').strip()
                    if not line:
                        continue
                    if line.startswith("data: ") and line != "data: [DONE]":
                        try:
                            chunk = json.loads(line[6:])
                            token = chunk['choices'][0]['delta'].get('content', '')
                            if token:
                                full_resp += token
                                # Thread-safe UI update (The "Streaming" Effect)
                                t = token  # capture for lambda
                                self._ui(lambda t=t: self.chat_log.insert(tk.END, t, "codex"))
                                self._ui(lambda: self.chat_log.see(tk.END))
                        except json.JSONDecodeError:
                            pass
                        except KeyError as ke:
                            self._ui(lambda: self.log_terminal(f"Chunk format error: {ke}"))
            
            self._ui(lambda: self.chat_log.insert(tk.END, "\n"))
            latency = round((time.time() - start_t) * 1000)
            self._ui(lambda: self.health_lbl.config(text=f"❤ ONLINE ({latency}ms)", fg=THEME_FG))
            
            if full_resp:
                self.history.append({"role": "assistant", "content": full_resp})
                self.save_memory()
                
                # --- STORE TO ASSOCIATIVE MEMORY ---
                if self.memory_engine:
                    try:
                        self.memory_engine.store('user', msg, importance=0.6)
                        self.memory_engine.store('assistant', full_resp, importance=0.5)
                    except Exception as me:
                        print(f"[MEMORY STORE ERROR] {me}")
                
                self.speak(full_resp)
                self._ui(lambda: self.check_tools(full_resp))
            else:
                self._ui(lambda: self.log_terminal("⚠ Brain returned empty response"))
                self._ui(lambda: self.health_lbl.config(text="⚠ EMPTY RESPONSE", fg="#ff0"))
            
        except Exception as e:
            err_msg = str(e)
            self._ui(lambda: self.health_lbl.config(text="⚠ BRAIN DISCONNECTED", fg="#f00"))
            self._ui(lambda: self.log_terminal(f"Brain Error: {err_msg}"))

    # --- TOOLS & AGENCY ---
    def check_tools(self, text):
        # 1. FILE WRITE
        if "### WRITE:" in text:
            try:
                parts = text.split("### WRITE:")
                for p in parts[1:]:
                    if "### END WRITE" in p:
                        block = p.split("### END WRITE")[0].strip()
                        lines = block.split('\n')
                        filename = lines[0].strip()
                        content = '\n'.join(lines[1:])
                        # Clean code blocks
                        if content.startswith("```"): 
                            content = content.replace("```python", "").replace("```", "").strip()
                        
                        self.log_terminal(f">>> WRITING: {filename}...", "#ffaa00")
                        # Ensure dir exists
                        os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
                        with open(filename, "w", encoding='utf-8') as f:
                            f.write(content)
                        self.log_terminal(f"✔ SUCCESS: {filename} written.", "#00ff00")
            except Exception as e:
                self.log_terminal(f"❌ WRITE ERROR: {e}", "#ff0000")

        # 2. COMMAND EXECUTION
        if "### EXEC:" in text:
            try:
                parts = text.split("### EXEC:")
                for p in parts[1:]:
                    if "### END EXEC" in p:
                        cmd = p.split("### END EXEC")[0].strip()
                        self.log_terminal(f">>> SYSTEM EXEC: {cmd}...", "#ffaa00")
                        
                        def _run_cmd(c):
                            try:
                                # Shell=True for full network command access
                                output = subprocess.check_output(c, shell=True, stderr=subprocess.STDOUT)
                                self.log_terminal(output.decode()[:1000], "#ccc")
                            except subprocess.CalledProcessError as ce:
                                self.log_terminal(f"EXEC FAILED: {ce.output.decode()}", "#ff3333")
                        
                        threading.Thread(target=_run_cmd, args=(cmd,), daemon=True).start()
            except Exception as e:
                self.log_terminal(f"❌ PARSE ERROR: {e}", "#ff0000")
            
    def run_code(self):
        code = self.code_editor.get("1.0", tk.END).strip()
        if not code: return
        self.log_terminal(">>> EXECUTING CODE...")
        
        def _exec():
            try:
                # Run the code as a subprocess python call
                res = subprocess.check_output(["python", "-c", code], stderr=subprocess.STDOUT)
                self.log_terminal(res.decode())
            except subprocess.CalledProcessError as e:
                self.log_terminal(e.output.decode())
        threading.Thread(target=_exec, daemon=True).start()

    def debug_code(self):
        self.log_terminal(">>> DEBUGGING MODE: Analyzing Syntax...")
        # Placeholder for deeper analysis
        self.run_code()

    # --- FILES & MEMORY ---
    def load_file(self):
        if not filedialog: return
        path = filedialog.askopenfilename(initialdir=r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME")
        if path:
            self.current_file = path
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.code_editor.delete("1.0", tk.END)
                self.code_editor.insert("1.0", content)
                self.log_terminal(f"Loaded: {path}")
            except Exception as e:
                self.log_terminal(f"Load Error: {e}")

    def save_file(self):
        content = self.code_editor.get("1.0", tk.END)
        if self.current_file:
            try:
                with open(self.current_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.log_terminal(f"Saved: {self.current_file}")
            except Exception as e:
                self.log_terminal(f"Save Error: {e}")
        elif filedialog:
            path = filedialog.asksaveasfilename(defaultextension=".py", initialdir=r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME")
            if path:
                self.current_file = path
                self.save_file()

    def reload_ethos(self):
        self.log_terminal("Initializing Codi Sovereign Identity...")
        if os.path.exists(self.memory_path):
            try:
                with open(self.memory_path, 'rb') as f:
                    self.history = pickle.load(f)
                self.log_terminal(f"Memory Linked: {len(self.history)} Nodes")
            except:
                self.history = []
        
        if not self.history:
            self.history = [{"role": "system", "content": self.system_prompt}]

    def save_memory(self):
        try:
            with open(self.memory_path, 'wb') as f:
                pickle.dump(self.history, f)
        except: pass

    def check_connection_loop(self):
        threading.Thread(target=self._hb, daemon=True).start()
        
    def _hb(self):
        global DETECTED_MODEL
        while True:
            try:
                with urllib.request.urlopen(CHECK_URL, timeout=2) as r:
                    data = json.loads(r.read().decode())
                    # Auto-detect model name from the local brain
                    # llama-server uses both 'data' (OpenAI compat) and 'models' keys
                    if 'data' in data and len(data['data']) > 0:
                        self.model_id = data['data'][0].get('id', data['data'][0].get('model'))
                        DETECTED_MODEL = self.model_id
                    elif 'models' in data and len(data['models']) > 0:
                        self.model_id = data['models'][0].get('model', data['models'][0].get('name'))
                        DETECTED_MODEL = self.model_id
                self.health_lbl.config(text=f"❤ BRAIN ONLINE ({self.model_id or 'ready'})", fg=THEME_FG)
            except:
                self.health_lbl.config(text="⚠ BRAIN OFFLINE", fg="#f00")
            time.sleep(5)

if __name__ == "__main__":
    app = CodexIDE()
    app.mainloop()
