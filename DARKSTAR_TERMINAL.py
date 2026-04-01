import tkinter as tk
from tkinter import ttk, scrolledtext
import json
import threading
import urllib.request
import urllib.error
import time
from datetime import datetime
import sys

# --- CONFIGURATION ---
# TARGET: NORFOLK NODE (Remote) via 200 Mile Bridge
NEXUS_API_URL = "http://69.92.93.187:7777/api/multi-chat" 
# FALLBACK: "http://127.0.0.1:7777/api/multi-chat"
AGENT_NAME = "DARKSTAR"
THEME_BG = "#000000"
THEME_FG = "#555555" 
THEME_ACCENT = "#888888"

class DarkstarTerminal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NEXUS DARKSTAR // SYSOP TERMINAL")
        self.geometry("1000x700")
        self.configure(bg=THEME_BG)
        
        self.history = []
        
        self.setup_ui()
        self.add_log("SYSTEM", "INITIALIZING DARKSTAR UPLINK...", THEME_FG)
        self.check_uplink()

    def setup_ui(self):
        # HEADER
        header = tk.Frame(self, bg=THEME_BG)
        header.pack(fill="x", padx=10, pady=5)
        tk.Label(header, text="⚫ DARKSTAR OPERATIONS", bg=THEME_BG, fg=THEME_FG, font=("Consolas", 12, "bold")).pack(side="left")
        self.status_lbl = tk.Label(header, text="OFFLINE", bg=THEME_BG, fg="#330000", font=("Consolas", 10))
        self.status_lbl.pack(side="right")

        # CONSOLE
        self.console = scrolledtext.ScrolledText(self, bg="#050505", fg=THEME_FG, font=("Consolas", 11), bd=0, padx=10, pady=10)
        self.console.pack(expand=True, fill="both", padx=5, pady=5)
        self.console.tag_config("user", foreground="#aaaaaa")
        self.console.tag_config("darkstar", foreground=THEME_FG, font=("Consolas", 11))
        self.console.tag_config("sys", foreground="#333333", font=("Consolas", 9))

        # INPUT
        input_frame = tk.Frame(self, bg=THEME_BG)
        input_frame.pack(fill="x", padx=5, pady=5)
        
        tk.Label(input_frame, text=">>>", bg=THEME_BG, fg=THEME_FG).pack(side="left", padx=5)
        
        self.input_field = tk.Entry(input_frame, bg="#111", fg="white", font=("Consolas", 11), bd=0, insertbackground="white")
        self.input_field.pack(side="left", fill="x", expand=True)
        self.input_field.bind("<Return>", self.send_message)
        self.input_field.focus()

    def check_uplink(self):
        def _check():
            try:
                # Just a simple ping to the root or status endpoint if available
                # We'll assume if we can reach the host, we are good.
                urllib.request.urlopen("http://127.0.0.1:7777/api/multi-status", timeout=1)
                self.status_lbl.config(text="ONLINE [PORT 7777]", fg=THEME_ACCENT)
                self.add_log("SYSTEM", "UPLINK ESTABLISHED. DARKSTAR LISTENING.", THEME_FG)
            except:
                self.status_lbl.config(text="DISCONNECTED", fg="red")
                self.add_log("SYSTEM", "CONNECTION FAILED. ENSURE run_nexus_chat.py IS RUNNING.", "red")
        
        threading.Thread(target=_check, daemon=True).start()

    def add_log(self, sender, text, color_tag):
        ts = datetime.now().strftime("%H:%M:%S")
        self.console.insert(tk.END, f"[{ts}] {sender}: ", "sys")
        
        if sender == "USER":
            self.console.insert(tk.END, f"{text}\n\n", "user")
        elif sender == AGENT_NAME:
            self.console.insert(tk.END, f"\n{text}\n\n", "darkstar")
        else:
            self.console.insert(tk.END, f"{text}\n", color_tag)
            
        self.console.see(tk.END)

    def send_message(self, event=None):
        msg = self.input_field.get().strip()
        if not msg: return
        
        self.input_field.delete(0, tk.END)
        self.add_log("USER", msg, "user")
        
        threading.Thread(target=self.process_message, args=(msg,), daemon=True).start()

    def process_message(self, msg):
        try:
            payload = {
                "target": AGENT_NAME,
                "message": msg
            }
            
            req = urllib.request.Request(
                NEXUS_API_URL, 
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            # SSE Stream Handling
            full_response = ""
            with urllib.request.urlopen(req) as r:
                for line in r:
                    line = line.decode().strip()
                    if line.startswith("data: "):
                        try:
                            # Parse standard SSE data format
                            data_str = line[6:]
                            data_json = json.loads(data_str)
                            
                            if "token" in data_json:
                                token = data_json["token"]
                                full_response += token
                                self.console.insert(tk.END, token, "darkstar")
                                self.console.see(tk.END)
                        except:
                            pass
                            
            self.console.insert(tk.END, "\n\n")
            
        except Exception as e:
            self.add_log("SYSTEM", f"TRANSMISSION ERROR: {e}", "red")

if __name__ == "__main__":
    app = DarkstarTerminal()
    app.mainloop()
