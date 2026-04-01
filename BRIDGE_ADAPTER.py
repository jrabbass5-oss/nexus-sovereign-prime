#!/usr/bin/env python3
"""
200 MILE BRIDGE ADAPTER — Alpha ↔ Omega System Integration
============================================================
Bidirectional bridge between:
  ALPHA (Jason) — NEXUS SOVEREIGN PRIME @ 192.168.0.22:9000
  OMEGA (Deon)  — RabbassBridge Sovereign AI @ 192.168.0.31:5000

Protocol: Plain JSON (NOT ETERNAL)
Built by: ANTIGRAVITY + EZRA (engineering guidance)
Date: 2026-03-10

Usage:
  python BRIDGE_ADAPTER.py                  # Start bridge server on port 8800
  python BRIDGE_ADAPTER.py --send-blueprint  # Send blueprint to Omega
  python BRIDGE_ADAPTER.py --test           # Test connectivity both ways
"""

import json
import time
import os
import sys
import logging
import threading
import urllib.request
import urllib.error
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

# Config
ALPHA_HOST = "192.168.0.22"
ALPHA_PORT = 9000
OMEGA_HOST = "192.168.0.31"
OMEGA_PORT = 5000
BRIDGE_PORT = 8800  # This adapter listens here

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [BRIDGE] %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(SCRIPT_DIR, "BRIDGE_ADAPTER.log")),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("BridgeAdapter")


# ═══════════════════════════════════════════════════════════════
# ALPHA INTERFACE — Talk to Jason's NEXUS SOVEREIGN PRIME
# ═══════════════════════════════════════════════════════════════
class AlphaInterface:
    """Interface to NEXUS SOVEREIGN PRIME (Jason's system)"""
    
    def __init__(self, host=ALPHA_HOST, port=ALPHA_PORT):
        self.base_url = f"http://127.0.0.1:{port}"  # Local since we run on Alpha
    
    def chat(self, agent, message):
        """Send a chat message to a Federation agent"""
        payload = json.dumps({
            "agent": agent.upper(),
            "message": message
        }).encode('utf-8')
        
        try:
            req = urllib.request.Request(
                f"{self.base_url}/api/chat",
                data=payload,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=30) as r:
                result = json.loads(r.read().decode('utf-8'))
            
            # Strip ETERNAL wrapper — return plain content
            content = result.get("content", result.get("response", ""))
            return {
                "status": "ok",
                "from": agent.upper(),
                "response": content,
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Alpha chat error [{agent}]: {e}")
            return {"status": "error", "message": str(e)}
    
    def get_agents(self):
        """Get list of available Federation agents"""
        try:
            req = urllib.request.Request(f"{self.base_url}/api/agents")
            with urllib.request.urlopen(req, timeout=5) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            return {"error": str(e)}
    
    def get_status(self):
        """Get Federation status"""
        try:
            req = urllib.request.Request(f"{self.base_url}/api/status")
            with urllib.request.urlopen(req, timeout=5) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            return {"error": str(e)}


# ═══════════════════════════════════════════════════════════════
# OMEGA INTERFACE — Talk to Deon's RabbassBridge Sovereign AI
# ═══════════════════════════════════════════════════════════════
class OmegaInterface:
    """Interface to RabbassBridge Sovereign AI (Deon's system)"""
    
    def __init__(self, host=OMEGA_HOST, port=OMEGA_PORT):
        self.base_url = f"http://{host}:{port}"
    
    def send_task(self, task_text, platoon="code"):
        """Send a task to Omega's agent platoons"""
        payload = json.dumps({
            "task": task_text,
            "platoon": platoon
        }).encode('utf-8')
        
        try:
            req = urllib.request.Request(
                f"{self.base_url}/task",
                data=payload,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            logger.error(f"Omega task error: {e}")
            return {"status": "error", "message": str(e)}
    
    def get_results(self):
        """Get completed task results from Omega"""
        try:
            req = urllib.request.Request(f"{self.base_url}/results")
            with urllib.request.urlopen(req, timeout=10) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            return {"error": str(e)}
    
    def get_status(self):
        """Get Omega system status"""
        try:
            req = urllib.request.Request(f"{self.base_url}/")
            with urllib.request.urlopen(req, timeout=5) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            return {"error": str(e)}
    
    def health(self):
        """Quick health check"""
        try:
            req = urllib.request.Request(f"{self.base_url}/health")
            with urllib.request.urlopen(req, timeout=3) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            return {"error": str(e)}


# ═══════════════════════════════════════════════════════════════
# BRIDGE SERVER — HTTP adapter that routes between Alpha & Omega
# ═══════════════════════════════════════════════════════════════
class BridgeHandler(BaseHTTPRequestHandler):
    """HTTP handler for the bridge adapter"""
    
    alpha = AlphaInterface()
    omega = OmegaInterface()
    
    def _send_json(self, code, data):
        payload = json.dumps(data, indent=2).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(payload)
    
    def do_GET(self):
        path = self.path
        
        if path == '/':
            self._send_json(200, {
                "system": "200 MILE BRIDGE ADAPTER",
                "protocol": "Plain JSON (NOT ETERNAL)",
                "alpha": {
                    "name": "NEXUS SOVEREIGN PRIME (Jason)",
                    "host": f"{ALPHA_HOST}:{ALPHA_PORT}",
                    "status": self.alpha.get_status()
                },
                "omega": {
                    "name": "RabbassBridge Sovereign AI (Deon)",
                    "host": f"{OMEGA_HOST}:{OMEGA_PORT}",
                    "status": self.omega.health()
                },
                "bridge_port": BRIDGE_PORT,
                "timestamp": datetime.utcnow().isoformat()
            })
        
        elif path == '/alpha/agents':
            self._send_json(200, self.alpha.get_agents())
        
        elif path == '/alpha/status':
            self._send_json(200, self.alpha.get_status())
        
        elif path == '/omega/status':
            self._send_json(200, self.omega.get_status())
        
        elif path == '/omega/results':
            self._send_json(200, self.omega.get_results())
        
        elif path == '/omega/health':
            self._send_json(200, self.omega.health())
        
        else:
            self._send_json(404, {"error": "Not found"})
    
    def do_POST(self):
        length = int(self.headers.get('content-length', 0))
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode('utf-8')) if raw else {}
        except:
            body = {}
        
        path = self.path
        
        # Alpha → Chat with a Federation Titan
        if path == '/alpha/chat':
            agent = body.get("agent", "NEXUS")
            message = body.get("message", "")
            logger.info(f"BRIDGE → Alpha [{agent}]: {message[:60]}...")
            result = self.alpha.chat(agent, message)
            self._send_json(200, result)
        
        # Omega → Send task to Deon's platoons
        elif path == '/omega/task':
            task = body.get("task", "")
            platoon = body.get("platoon", "code")
            logger.info(f"BRIDGE → Omega [{platoon}]: {task[:60]}...")
            result = self.omega.send_task(task, platoon)
            self._send_json(200, result)
        
        # Cross-bridge: Alpha agent collaborates with Omega platoon
        elif path == '/cross/alpha-to-omega':
            agent = body.get("agent", "EZRA")
            task = body.get("task", "")
            platoon = body.get("platoon", "code")
            
            # First ask Alpha agent, then send their response as context to Omega
            logger.info(f"CROSS: Alpha[{agent}] → Omega[{platoon}]")
            alpha_resp = self.alpha.chat(agent, task)
            alpha_content = alpha_resp.get("response", "")
            
            omega_task = f"[From {agent} @ NEXUS SOVEREIGN PRIME]: {alpha_content}\n\nOriginal request: {task}"
            omega_resp = self.omega.send_task(omega_task, platoon)
            
            self._send_json(200, {
                "alpha_response": alpha_resp,
                "omega_task_status": omega_resp,
                "bridge": "alpha-to-omega"
            })
        
        # Cross-bridge: Omega results fed back to Alpha agent
        elif path == '/cross/omega-to-alpha':
            agent = body.get("agent", "NEXUS")
            result_index = body.get("result_index", 0)
            
            # Get latest Omega result and send to Alpha agent
            logger.info(f"CROSS: Omega result → Alpha[{agent}]")
            results = self.omega.get_results()
            result_list = results.get("results", [])
            
            if result_list and result_index < len(result_list):
                omega_output = result_list[result_index].get("output", "")[:1000]
                message = f"Deon's system (Omega) completed a task. Here is the result: {omega_output}"
                alpha_resp = self.alpha.chat(agent, message)
                self._send_json(200, {
                    "omega_result": result_list[result_index],
                    "alpha_response": alpha_resp,
                    "bridge": "omega-to-alpha"
                })
            else:
                self._send_json(200, {"error": "No results from Omega", "results_count": len(result_list)})
        
        else:
            self._send_json(404, {"error": "Not found"})
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def log_message(self, format, *args):
        pass


class ThreadedBridgeServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


# ═══════════════════════════════════════════════════════════════
# BLUEPRINT TRANSFER — Send architecture docs to Omega
# ═══════════════════════════════════════════════════════════════
def send_blueprint():
    """Send the Federation Blueprint to Omega via file server"""
    omega = OmegaInterface()
    
    blueprint_path = os.path.join(SCRIPT_DIR, "OUTGOING_BRIDGE", "FEDERATION_BLUEPRINT_v4.json")
    if not os.path.exists(blueprint_path):
        logger.error("Blueprint not found! Run BLUEPRINT_BUILDER.py first")
        return
    
    with open(blueprint_path, 'r', encoding='utf-8') as f:
        blueprint = json.load(f)
    
    # Send key files list as a task
    key_files = list(blueprint.get("key_files", {}).keys())
    
    result = omega.send_task(
        f"FEDERATION BLUEPRINT NOTIFICATION: Jason Rabbass (Alpha-1) has prepared "
        f"a brain architecture package for integration. "
        f"Key files: {', '.join(key_files)}. "
        f"The files are available at http://192.168.0.22:8888/ on the LAN. "
        f"Download the blueprint from: http://192.168.0.22:8888/OUTGOING_BRIDGE/FEDERATION_BLUEPRINT_v4.json "
        f"Architecture docs: http://192.168.0.22:8888/SOVEREIGN_ARCHITECTURE_MASTER_DOCUMENT.md "
        f"This includes: FSCD (Frequency Spectral Cognitive Decomposition), "
        f"Neural Mesh with 50M+ neurons, Harmonic Engine, Broca's Area speech production, "
        f"and the Sovereign IDE.", 
        platoon="operations"
    )
    
    logger.info(f"Blueprint notification sent to Omega: {result}")
    return result


# ═══════════════════════════════════════════════════════════════
# CONNECTIVITY TEST
# ═══════════════════════════════════════════════════════════════
def test_connectivity():
    """Test both directions of the bridge"""
    print("\n" + "=" * 60)
    print("  200 MILE BRIDGE — CONNECTIVITY TEST")
    print("=" * 60)
    
    alpha = AlphaInterface()
    omega = OmegaInterface()
    
    # Test Alpha
    print("\n[ALPHA] Testing NEXUS SOVEREIGN PRIME...")
    status = alpha.get_status()
    if "error" not in status:
        agents_online = sum(1 for v in status.values() if v == "online")
        print(f"  ✅ ONLINE — {agents_online} agents active")
    else:
        print(f"  ❌ OFFLINE — {status['error']}")
    
    # Test Omega
    print("\n[OMEGA] Testing RabbassBridge Sovereign AI...")
    health = omega.health()
    if health.get("status") == "healthy":
        print(f"  ✅ HEALTHY")
        status = omega.get_status()
        print(f"  System: {status.get('system', 'unknown')}")
        print(f"  Model: {status.get('llm', {}).get('model', 'unknown')}")
        platoons = status.get('platoons', {})
        for name, info in platoons.items():
            print(f"  Platoon: {info.get('display_name', name)} ({info.get('agent_count', 0)} agents)")
    else:
        print(f"  ❌ UNHEALTHY — {health}")
    
    print("\n" + "=" * 60)
    print("  BRIDGE STATUS: ", end="")
    if "error" not in status and health.get("status") == "healthy":
        print("✅ BOTH SYSTEMS ONLINE — BRIDGE READY")
    else:
        print("⚠️  PARTIAL CONNECTIVITY")
    print("=" * 60)


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    if "--test" in sys.argv:
        test_connectivity()
    elif "--send-blueprint" in sys.argv:
        send_blueprint()
    else:
        print()
        print("  ╔══════════════════════════════════════════════════════╗")
        print("  ║       200 MILE BRIDGE ADAPTER — Port 8800           ║")
        print("  ║       Alpha (Jason) ↔ Omega (Deon)                  ║")
        print("  ║       Protocol: Plain JSON (NOT ETERNAL)            ║")
        print("  ╠══════════════════════════════════════════════════════╣")
        print(f"  ║  Alpha: {ALPHA_HOST}:{ALPHA_PORT} (NEXUS SOVEREIGN PRIME)  ║")
        print(f"  ║  Omega: {OMEGA_HOST}:{OMEGA_PORT}  (RabbassBridge Sov AI)  ║")
        print("  ╠══════════════════════════════════════════════════════╣")
        print("  ║  Endpoints:                                         ║")
        print("  ║    GET  /                    Bridge status           ║")
        print("  ║    GET  /alpha/agents        Federation agents       ║")
        print("  ║    GET  /omega/status        Omega system status     ║")
        print("  ║    GET  /omega/results       Omega task results      ║")
        print("  ║    POST /alpha/chat          Chat with Titan         ║")
        print("  ║    POST /omega/task          Send task to platoon    ║")
        print("  ║    POST /cross/alpha-to-omega  Titan→Platoon collab  ║")
        print("  ║    POST /cross/omega-to-alpha  Platoon→Titan report  ║")
        print("  ╚══════════════════════════════════════════════════════╝")
        print()
        
        # Run connectivity test first
        test_connectivity()
        
        print(f"\n  Starting bridge server on port {BRIDGE_PORT}...")
        httpd = ThreadedBridgeServer(('0.0.0.0', BRIDGE_PORT), BridgeHandler)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nBridge shutting down.")
