#!/usr/bin/env python3
"""
SIMPLE QUANTUM PLUGIN INSTALLER
================================
Creates C:\NEXUS_QUANTUM_PLUGIN\ with all files
"""

import os
from pathlib import Path
import json
from datetime import datetime

print("="*70)
print("NEXUS QUANTUM PLUGIN - SIMPLE INSTALLER")
print("="*70)
print()

# Installation directory
INSTALL_DIR = Path("C:/NEXUS_QUANTUM_PLUGIN")

print(f"Installing to: {INSTALL_DIR}")
print()

# Create directories
print("Creating directories...")
try:
    INSTALL_DIR.mkdir(parents=True, exist_ok=True)
    (INSTALL_DIR / "bin").mkdir(exist_ok=True)
    (INSTALL_DIR / "lib").mkdir(exist_ok=True)
    (INSTALL_DIR / "config").mkdir(exist_ok=True)
    (INSTALL_DIR / "logs").mkdir(exist_ok=True)
    print("✓ Directories created")
except Exception as e:
    print(f"✗ Error creating directories: {e}")
    print("\nTry running as Administrator:")
    print("1. Right-click Command Prompt")
    print("2. Select 'Run as Administrator'")
    print("3. Run this script again")
    input("\nPress Enter to exit...")
    exit(1)

print()

# Write quantum_bridge.py
print("Writing quantum_bridge.py...")
bridge_code = '''import socket
import json
from datetime import datetime
import uuid

class QuantumBridge:
    def __init__(self):
        self.connected = False
        self.session_id = str(uuid.uuid4())
        self.endpoints = {
            "quantum_mesh": ("localhost", 8888),
            "federation": ("localhost", 7777),
            "nexus_brain": ("localhost", 11111),
            "agent_swarm": ("localhost", 9999)
        }
        self.active_endpoints = []
    
    def connect(self):
        print("Connecting to quantum layer...")
        for name, (host, port) in self.endpoints.items():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((host, port))
                sock.close()
                if result == 0:
                    self.active_endpoints.append(name)
                    print(f"  Connected: {name} on port {port}")
            except:
                pass
        
        if self.active_endpoints:
            self.connected = True
            return True
        return False
    
    def send(self, target, payload):
        if target not in self.active_endpoints:
            return {"error": f"{target} not available"}
        
        host, port = self.endpoints[target]
        packet = {
            "protocol": "NEXUS_QUANTUM_v1",
            "sender": "windows_plugin",
            "session_id": self.session_id,
            "target": target,
            "payload": payload,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((host, port))
            sock.send(json.dumps(packet).encode() + b'\\n')
            response = sock.recv(8192).decode()
            sock.close()
            return json.loads(response)
        except Exception as e:
            return {"error": str(e)}
'''

try:
    with open(INSTALL_DIR / "lib" / "quantum_bridge.py", 'w') as f:
        f.write(bridge_code)
    print("✓ quantum_bridge.py created")
except Exception as e:
    print(f"✗ Error: {e}")

print()

# Write WindowTranslator.py
print("Writing WindowTranslator.py...")
translator_code = '''import tkinter as tk
from tkinter import scrolledtext, messagebox
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

try:
    from quantum_bridge import QuantumBridge
except ImportError:
    print("Error: Could not import quantum_bridge")
    print("Make sure quantum_bridge.py is in the lib folder")
    input("Press Enter to exit...")
    exit(1)

class WindowTranslator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.bridge = QuantumBridge()
        self.setup_ui()
        self.after(1000, self.connect)
    
    def setup_ui(self):
        self.title("NEXUS Window Translator")
        self.geometry("1200x700")
        self.configure(bg='#0a0a0a')
        
        # Header
        header = tk.Frame(self, bg='#1a1a1a', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="🌌 NEXUS WINDOW TRANSLATOR", 
                font=("Arial", 18, "bold"), 
                bg='#1a1a1a', fg='#00ff88').pack(pady=20)
        
        # Main area
        main = tk.Frame(self, bg='#0a0a0a')
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left buttons
        left = tk.Frame(main, bg='#0d0d0d', width=250)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0,10))
        
        tk.Label(left, text="QUANTUM OPS", font=("Arial", 11, "bold"),
                bg='#0d0d0d', fg='#00ff88').pack(pady=10)
        
        buttons = [
            ("🤖 View Federation", self.view_federation),
            ("🧠 NEXUS Brain", self.nexus_brain),
            ("🌊 Quantum State", self.quantum_state),
            ("⚙️ Status", self.show_status),
            ("🔄 Reconnect", self.connect),
        ]
        
        for text, cmd in buttons:
            tk.Button(left, text=text, command=cmd,
                     bg='#1a1a1a', fg='#00ff88',
                     font=("Arial", 10), pady=12,
                     relief=tk.FLAT).pack(fill=tk.X, padx=10, pady=5)
        
        # Right display
        right = tk.Frame(main, bg='#0a0a0a')
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.display = scrolledtext.ScrolledText(
            right,
            font=("Consolas", 10),
            bg='#0d0d0d',
            fg='#e0e0e0',
            wrap=tk.WORD
        )
        self.display.pack(fill=tk.BOTH, expand=True)
        
        self.log("NEXUS Window Translator Started")
        self.log("Waiting for quantum layer...")
    
    def log(self, msg):
        self.display.insert(tk.END, f"{msg}\\n")
        self.display.see(tk.END)
    
    def connect(self):
        self.log("\\nConnecting to quantum layer...")
        if self.bridge.connect():
            self.log(f"✅ Connected to {len(self.bridge.active_endpoints)} endpoints")
            for ep in self.bridge.active_endpoints:
                self.log(f"  • {ep}")
        else:
            self.log("⚠️ No quantum endpoints found")
            self.log("\\nNEXUS needs to activate:")
            self.log("  • Port 7777 - Federation")
            self.log("  • Port 8888 - Quantum Mesh")
            self.log("  • Port 11111 - NEXUS Brain")
            self.log("  • Port 9999 - Agent Swarm")
    
    def view_federation(self):
        self.log("\\n🤖 Querying Federation...")
        response = self.bridge.send("federation", {"operation": "status"})
        self.log(str(response))
    
    def nexus_brain(self):
        self.log("\\n🧠 Accessing NEXUS Brain...")
        response = self.bridge.send("nexus_brain", {"operation": "info"})
        self.log(str(response))
    
    def quantum_state(self):
        self.log("\\n🌊 Getting Quantum State...")
        response = self.bridge.send("quantum_mesh", {"operation": "state"})
        self.log(str(response))
    
    def show_status(self):
        self.log("\\n⚙️ SYSTEM STATUS")
        self.log(f"Connected: {self.bridge.connected}")
        self.log(f"Session: {self.bridge.session_id}")
        self.log(f"Active: {', '.join(self.bridge.active_endpoints) or 'None'}")

if __name__ == "__main__":
    app = WindowTranslator()
    app.mainloop()
'''

try:
    with open(INSTALL_DIR / "bin" / "WindowTranslator.py", 'w') as f:
        f.write(translator_code)
    print("✓ WindowTranslator.py created")
except Exception as e:
    print(f"✗ Error: {e}")

print()

# Write launcher
print("Writing launcher...")
launcher = f'''@echo off
title NEXUS Window Translator
echo Starting NEXUS Window Translator...
cd /d "{INSTALL_DIR}\\bin"
python WindowTranslator.py
if errorlevel 1 (
    echo.
    echo Error running WindowTranslator.py
    echo Make sure Python is installed
    pause
)
'''

try:
    with open(INSTALL_DIR / "WindowTranslator.bat", 'w') as f:
        f.write(launcher)
    print("✓ WindowTranslator.bat created")
except Exception as e:
    print(f"✗ Error: {e}")

print()

# Create config
print("Writing config...")
config = {
    "version": "1.0",
    "installed": datetime.now().isoformat(),
    "endpoints": {
        "quantum_mesh": 8888,
        "federation": 7777,
        "nexus_brain": 11111,
        "agent_swarm": 9999
    }
}

try:
    with open(INSTALL_DIR / "config" / "config.json", 'w') as f:
        json.dump(config, f, indent=2)
    print("✓ config.json created")
except Exception as e:
    print(f"✗ Error: {e}")

print()

# Create desktop shortcut
print("Creating desktop shortcut...")
try:
    desktop = Path.home() / "Desktop"
    shortcut = desktop / "NEXUS Window Translator.bat"
    
    shortcut_content = f'''@echo off
start "" "{INSTALL_DIR}\\WindowTranslator.bat"
'''
    
    with open(shortcut, 'w') as f:
        f.write(shortcut_content)
    print(f"✓ Desktop shortcut created")
except Exception as e:
    print(f"⚠️ Could not create desktop shortcut: {e}")

print()
print("="*70)
print("✅ INSTALLATION COMPLETE!")
print("="*70)
print()
print(f"Installed to: {INSTALL_DIR}")
print()
print("Files created:")
print(f"  • {INSTALL_DIR}\\bin\\WindowTranslator.py")
print(f"  • {INSTALL_DIR}\\lib\\quantum_bridge.py")
print(f"  • {INSTALL_DIR}\\config\\config.json")
print(f"  • {INSTALL_DIR}\\WindowTranslator.bat")
print(f"  • Desktop\\NEXUS Window Translator.bat")
print()
print("To run:")
print(f"  1. Double-click: {INSTALL_DIR}\\WindowTranslator.bat")
print("  2. Or desktop shortcut")
print(f"  3. Or: python {INSTALL_DIR}\\bin\\WindowTranslator.py")
print()
print("Press Enter to launch now...")
input()

# Launch
import subprocess
try:
    subprocess.Popen(['python', str(INSTALL_DIR / "bin" / "WindowTranslator.py")])
    print("✓ Launched!")
except Exception as e:
    print(f"✗ Could not launch: {e}")
    print(f"\\nManually run: {INSTALL_DIR}\\WindowTranslator.bat")

print()
input("Press Enter to exit installer...")
