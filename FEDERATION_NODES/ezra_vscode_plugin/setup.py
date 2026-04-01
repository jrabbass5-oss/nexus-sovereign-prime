#!/usr/bin/env python3
"""
EZRA VS Code Plugin - Quick Setup
Installs dependencies and configures the plugin
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(cmd, description):
    """Run a command and report status"""
    print(f"\n📦 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"   ✓ Success")
            return True
        else:
            print(f"   ✗ Failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False

def main():
    print("""
╔════════════════════════════════════════════════════════════════╗
║           EZRA VS Code Direct Chat Plugin Setup               ║
║                  Quick Configuration Script                   ║
╚════════════════════════════════════════════════════════════════╝
""")
    
    plugin_dir = Path(__file__).parent
    os.chdir(plugin_dir)
    
    # Check prerequisites
    print("\n🔍 Checking prerequisites...")
    
    # Check Node.js
    if run_command("node --version", "Checking Node.js"):
        pass
    else:
        print("⚠️  Node.js not found. Please install from https://nodejs.org/")
    
    # Check Python
    if run_command("python --version", "Checking Python"):
        pass
    else:
        print("⚠️  Python not found. Please install from https://python.org/")
    
    # Install Node dependencies
    run_command("npm install", "Installing Node dependencies")
    
    # Install Python dependencies
    run_command("pip install flask flask-cors", "Installing Python dependencies")
    
    # Build TypeScript
    run_command("npm run esbuild", "Building extension (TypeScript → JavaScript)")
    
    print("""
╔════════════════════════════════════════════════════════════════╗
║                    SETUP COMPLETE!                            ║
╚════════════════════════════════════════════════════════════════╝

📋 NEXT STEPS:

1. Start the EZRA Backend Server:
   cd """ + str(plugin_dir) + """
   python server.py

2. In a new terminal, open VS Code with the plugin:
   code .

3. Press F5 to launch the extension in debug mode

4. In the new VS Code window:
   - Press Ctrl+Shift+E to open EZRA Chat
   - Start chatting!

📖 For detailed instructions, see README.md

🎯 Once running, you can:
   • Ask coding questions
   • Get debugging help
   • Request code reviews
   • Learn best practices
   • Discuss architecture

Happy coding! 🚀
""")

if __name__ == "__main__":
    main()
