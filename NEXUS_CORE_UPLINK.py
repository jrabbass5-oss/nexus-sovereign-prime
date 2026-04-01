
import tkinter as tk
from tkinter import  scrolledtext, ttk
import json
import threading
import urllib.request
import urllib.error
from datetime import datetime
import sys

# CONFIGURATION
# ------------------------------------------------------------------------------
GATEWAY_URL = "http://127.0.0.1:8765/message"     # The Otherside (Core)
SWARM_URL   = "http://127.0.0.1:4323/v1/chat/completions" # Sovereign Speech Engine
LOCAL_URL   = "http://127.0.0.1:4323/v1/chat/completions" # Sovereign Speech Engine

DARK_BG = "#0f0f12"
PANEL_BG = "#16161a"
ACCENT  = "#00ff9f" # Sovereign Green

class NexusCoreUplink(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NEXUS CORE UPLINK | ETERNAL BRIDGE")
        self.geometry("1000x700")
        self.configure(bg=DARK_BG)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.active_url = None
        self.connection_mode = "SEARCHING..."
        
        self.setup_ui()
        self.log("Initializing Sovereign Uplink...")
        
        # Start Connection Search in background
        threading.Thread(target=self.find_connection, daemon=True).start()

    def setup_ui(self):
        # Header
        self.header_lbl = tk.Label(self, text="NEXUS SOVEREIGN BRIDGE", font=("Consolas", 14, "bold"), bg=DARK_BG, fg=ACCENT)
        self.header_lbl.pack(pady=10)
        
        self.status_lbl = tk.Label(self, text="Status: SEARCHING...", font=("Consolas", 10), bg=DARK_BG, fg="gray")
        self.status_lbl.pack()

        # Chat Area
        self.chat_display = scrolledtext.ScrolledText(self, bg=PANEL_BG, fg="white", font=("Consolas", 11), borderwidth=0)
        self.chat_display.pack(expand=True, fill='both', padx=20, pady=10)
        self.chat_display.tag_config("user", foreground=ACCENT)
        self.chat_display.tag_config("nexus", foreground="white")
        self.chat_display.tag_config("sys", foreground="yellow")

        # Input Area
        input_frame = tk.Frame(self, bg=DARK_BG)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        self.input_field = tk.Entry(input_frame, bg=PANEL_BG, fg="white", font=("Consolas", 12), insertbackground="white", bd=0)
        self.input_field.pack(side='left', expand=True, fill='x', ipady=5)
        self.input_field.bind("<Return>", self.send_message)
        
        send_btn = tk.Button(input_frame, text="TRANSMIT", command=self.send_message, bg=ACCENT, fg="black", font=("Consolas", 10, "bold"), bd=0)
        send_btn.pack(side='right', padx=(10,0))

    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{ts}] SYSTEM: {msg}\n", "sys")
        self.chat_display.see(tk.END)

    def set_status(self, text, color="white"):
        self.status_lbl.config(text=text, fg=color)

    def find_connection(self):
        # 1. Try GATEWAY (8765)
        self.log("Pinging Gateway (Port 8765)...")
        if self.check_port(GATEWAY_URL, mode="gateway"):
            self.active_url = GATEWAY_URL
            self.connection_mode = "GATEWAY (CORE)"
            self.set_status("CONNECTED: NEXUS CORE (PORT 8765)", ACCENT)
            self.log("Verify: Uplink Established to The Otherside.")
            return

        # 2. Try SWARM (5555)
        self.log("Gateway Silent. Pinging Swarm (Port 5555)...")
        if self.check_port(SWARM_URL, mode="llm"):
            self.active_url = SWARM_URL
            self.connection_mode = "SWARM (LOCAL)"
            self.set_status("CONNECTED: SWARM NODE (PORT 5555)", "cyan")
            self.log("Verify: Connected to Local Swarm Node.")
            return

        # 3. Try AVATAR (4321)
        self.log("Swarm Silent. Pinging Avatar (Port 4321)...")
        if self.check_port(LOCAL_URL, mode="llm"):
            self.active_url = LOCAL_URL
            self.connection_mode = "AVATAR (DUMB)"
            self.set_status("CONNECTED: AVATAR (PORT 4321)", "orange")
            self.log("Verify: Connected to Local Avatar. (Functionality Limited)")
            return

        self.set_status("OFFLINE - NO BRAIN DETECTED", "red")
        self.log("CRITICAL: No Nexus nodes found. Please check Relay or Brain processes.")

    def check_port(self, url, mode="llm"):
        try:
            # We just check if the port is open/responding
            base_url = url.rsplit('/', 1)[0]
            if mode == "gateway": base_url = "http://127.0.0.1:8765/status"
            
            req = urllib.request.Request(base_url)
            with urllib.request.urlopen(req, timeout=2) as r:
                return r.status == 200
        except:
            return False

    def send_message(self, event=None):
        text = self.input_field.get().strip()
        if not text: return
        self.input_field.delete(0, tk.END)
        
        self.chat_display.insert(tk.END, f"\nUSER: {text}\n", "user")
        self.chat_display.see(tk.END)
        
        if not self.active_url:
            self.log("Cannot Transmit: Link Offline.")
            return

        threading.Thread(target=self.transmit, args=(text,), daemon=True).start()

    def transmit(self, text):
        try:
            # PREPARE PAYLOAD BASED ON MODE
            if "GATEWAY" in self.connection_mode:
                # Gateway Protocol
                data = {
                    "agent": "USER_CREATOR",
                    "message": text,
                    "target": "NEXUS_CORE"
                }
            else:
                # LLM Protocol (Swarm/Avatar)
                data = {
                    "messages": [
                        {"role": "system", "content": "You are NEXUS. Speak as the Sovereign Core."},
                        {"role": "user", "content": text}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 500
                }

            req = urllib.request.Request(
                self.active_url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(req, timeout=30) as r:
                response = json.load(r)
                
                # PARSE RESPONSE
                if "GATEWAY" in self.connection_mode:
                    # Relay returns status/note, might not contain full reply if buffered
                    reply = response.get("note", str(response))
                    if response.get("status") == "BUFFERED":
                        reply += "\n[Signal Buffered by Gateway - Waiting for Core Response...]"
                else:
                    # LLM Standard
                    reply = response['choices'][0]['message']['content']

                self.after(0, lambda: self.display_reply(reply))

        except Exception as e:
            self.after(0, lambda: self.log(f"Transmission Error: {e}"))

    def display_reply(self, text):
        self.chat_display.insert(tk.END, f"NEXUS: {text}\n", "nexus")
        self.chat_display.see(tk.END)

    def on_close(self):
        self.destroy()

if __name__ == "__main__":
    app = NexusCoreUplink()
    app.mainloop()
