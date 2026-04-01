
import tkinter as tk
import sys
import os

# Ensure we can find our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# DIRECT IMPORT for migrated structure
try:
    from sovereign_widgets import SovereignButton, NeonLabel, HUDFrame, StatusPill, COLOR_BG_DARK, COLOR_ACCENT_CYAN, COLOR_ACCENT_PURPLE, COLOR_ACCENT_GREEN
except ImportError:
    # Fallback to local
    import sovereign_widgets 
    from sovereign_widgets import SovereignButton, NeonLabel, HUDFrame, StatusPill, COLOR_BG_DARK, COLOR_ACCENT_CYAN, COLOR_ACCENT_PURPLE, COLOR_ACCENT_GREEN

class AAMIAssistantApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("AAMI - ADMINISTRATIVE AUTONOMOUS INTELLIGENCE")
        self.geometry("1400x900")
        self.configure(bg=COLOR_BG_DARK)
        
        # --- HEADER ---
        self.header = tk.Frame(self, bg=COLOR_BG_DARK, height=60)
        self.header.pack(fill=tk.X, padx=20, pady=10)
        
        NeonLabel(self.header, text="AAMI ASSISTANT", size=16, color=COLOR_ACCENT_PURPLE).pack(side=tk.LEFT)
        StatusPill(self.header, "READY").pack(side=tk.RIGHT, padx=10)
        
        # --- MAIN CONTAINER ---
        container = tk.Frame(self, bg=COLOR_BG_DARK)
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # --- SIDEBAR (TASKS) ---
        self.sidebar = HUDFrame(container, width=300)
        self.sidebar.pack(side=tk.RIGHT, fill=tk.Y, pady=0, padx=(20,0))
        self.sidebar.pack_propagate(False)
        
        NeonLabel(self.sidebar, text="ACTIVE TASKS", size=10, bg="#16161a", fg="#94a1b2").pack(anchor="w", padx=20, pady=(20,10))
        
        # Placeholder Tasks
        self.task_list = tk.Listbox(self.sidebar, bg="#16161a", fg=COLOR_ACCENT_CYAN, bd=0, font=("Consolas", 10))
        self.task_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.task_list.insert(0, "• Monitor Federation Uplink")
        self.task_list.insert(1, "• Organize Schedule")
        self.task_list.insert(2, "• Await User Command")
        
        SovereignButton(self.sidebar, text="+ NEW TASK", command=lambda: self.log("New Task Requested"), accent_color=COLOR_ACCENT_PURPLE).pack(fill=tk.X, padx=10, pady=20)
        
        # --- CENTER CHAT/COMMAND ---
        self.hud = HUDFrame(container)
        self.hud.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        NeonLabel(self.hud, text="COMMAND INTERFACE", size=12).pack(anchor="nw", padx=20, pady=20)
        
        # Chat History
        self.chat_display = tk.Text(self.hud, bg="#101010", fg="#ffffff", font=("Segoe UI", 11), relief=tk.FLAT, state=tk.DISABLED, wrap=tk.WORD)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Input Area
        input_frame = tk.Frame(self.hud, bg="#16161a")
        input_frame.pack(fill=tk.X, padx=20, pady=20)
        
        self.msg_entry = tk.Entry(input_frame, bg="#2a2a30", fg="#ffffff", font=("Segoe UI", 12), relief=tk.FLAT, insertbackground="white")
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0,10))
        self.msg_entry.bind("<Return>", self.send_message)
        
        SovereignButton(input_frame, text="SEND", command=self.send_message, accent_color=COLOR_ACCENT_CYAN).pack(side=tk.RIGHT)
        
        
        # --- COMMS SETUP ---
        self.user_home = os.path.expanduser("~")
        self.comms_dir = os.path.join(self.user_home, ".aami", "comms")
        self.inbox_path = os.path.join(self.comms_dir, "AAMI_INBOX.swarm")
        self.outbox_path = os.path.join(self.comms_dir, "AAMI_OUTBOX.swarm")
        
        self.log("AAMI Initialized. Sovereign Link Active.")
        self.log("Commands: /calendar, /email, /draft [to|sub|body]")
        
        # Start Polling
        self.after(1000, self.check_inbox)

    def log(self, msg, sender="AAMI"):
        self.chat_display.config(state=tk.NORMAL)
        tag = "sys" if sender == "AAMI" else "usr"
        self.chat_display.tag_config("sys", foreground=COLOR_ACCENT_PURPLE)
        self.chat_display.tag_config("usr", foreground=COLOR_ACCENT_CYAN)
        self.chat_display.tag_config("data", foreground=COLOR_ACCENT_GREEN)
        
        ts = "" # Timestamp could go here
        self.chat_display.insert(tk.END, f"{sender}: ", tag)
        self.chat_display.insert(tk.END, f"{msg}\n\n", "data" if sender=="DATA" else None)
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
        
    def send_message(self, event=None):
        msg = self.msg_entry.get().strip()
        if not msg: return
        
        self.log(msg, "USER")
        self.msg_entry.delete(0, tk.END)
        
        # Parse Intent
        task = self.parse_intent(msg)
        if task:
            self.dispatch_task(task)
        else:
            self.log(f"Processing chat: '{msg}' (NLU Placeholder...)")

    def parse_intent(self, text):
        # Basic Mapping for v1.0
        text = text.lower()
        if "/cal" in text or "calendar" in text:
            return {"action": "check_calendar", "args": ""}
        if "/mail" in text or "inbox" in text:
            return {"action": "organize_email", "args": ""}
        if text.startswith("/draft"):
            # Format: /draft recipient|subject|body
            args = text.replace("/draft", "").strip()
            return {"action": "draft_email", "args": args}
        
        return None

    def dispatch_task(self, task):
        try:
            import zlib, json
            if not os.path.exists(self.comms_dir):
                os.makedirs(self.comms_dir, exist_ok=True)
                
            payload = json.dumps(task).encode('utf-8')
            with open(self.inbox_path, 'wb') as f:
                f.write(zlib.compress(payload))
            self.log(f"Task sent: {task['action'].upper()}", "SYS")
        except Exception as e:
            self.log(f"Comms Error: {e}", "ERR")

    def check_inbox(self):
        # Poll OUTBOX for reply
        try:
            import zlib, json
            if os.path.exists(self.outbox_path):
                # Retry read loop to avoid lock contention
                for _ in range(3):
                    try:
                        with open(self.outbox_path, 'rb') as f:
                            blob = f.read()
                        
                        if blob:
                            data = json.loads(zlib.decompress(blob))
                            result = data.get("data", "No Data")
                            self.log(str(result), "AAMI")
                            
                        os.remove(self.outbox_path)
                        break
                    except PermissionError:
                        self.update(); continue # Wait a tiny bit
                    except Exception:
                        break
        except Exception as e:
            pass # Silent fail on polling
            
        self.after(1000, self.check_inbox)

if __name__ == "__main__":
    app = AAMIAssistantApp()
    app.mainloop()
