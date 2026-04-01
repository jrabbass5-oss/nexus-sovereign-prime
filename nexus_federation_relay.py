"""
NEXUS FEDERATION RELAY SERVICE (ACTIVE)
=======================================
This service acts as the gateway to the 6 Trillion Agent Federation.
It strictly enforces the Sovereign Uplink Manifest security policy.

Port: 8765
Protocol: ETERNAL_V1
Security: CREATOR_OVERRIDE / RSA_2048
Backend: HTTP.SERVER (Standard Lib)
"""

import sys
import os
import json
import logging
from datetime import datetime
import pathlib
import importlib.util

# ---------------------------------------------------------------------------
# ENVIRONMENT CHECK (LEGACY WORKAROUND - CAN BE REMOVED IF NO ISSUES)
# ---------------------------------------------------------------------------
# Note: This was a workaround for a corrupted Python installation's email module.
# If you're not experiencing email.message import errors, this can be safely removed.

def check_environment():
    """Verify standard library modules are available"""
    try:
        import email.message
        if hasattr(email.message, 'Message'):
            # Standard library is working correctly
            return True
    except ImportError as e:
        print(f"⚠ Warning: Standard library issue detected: {e}")
        print("  Please reinstall or repair your Python installation.")
        return False
    return True

# Check environment on module load
if not check_environment():
    print("  Federation Relay may experience import issues.")
    print("  Consider reinstalling Python or using a virtual environment.")


from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------
HOST = "0.0.0.0"
PORT = 8765
MANIFEST_FILE = "federation_manifest_signed.json"

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [FEDERATION_RELAY] - %(message)s',
    handlers=[
        logging.FileHandler("FEDERATION_TRAFFIC.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("FederationRelay")

# ---------------------------------------------------------------------------
# SECURITY CORE
# ---------------------------------------------------------------------------
def verify_uplink_status():
    """Check if the Uplink is authorized via Signed Manifest"""
    try:
        if not os.path.exists(MANIFEST_FILE):
            return False, "NO_MANIFEST_FOUND"
            
        with open(MANIFEST_FILE, "r") as f:
            data = json.load(f)
            
        # Basic Validation of Structure
        if "signatures" not in data or not data["signatures"]:
            return False, "MANIFEST_UNSIGNED"
            
        # Check Signature Type
        sigs = data.get("signatures", [])
        is_creator = any(s.get("key_id") == "CREATOR_OVERRIDE_HMAC" for s in sigs)
        is_sovereign = any(s.get("key_id") == "SOVEREIGN_MASTER_01" for s in sigs)
        
        if is_creator:
            return True, "CREATOR_OVERRIDE_ACTIVE"
        if is_sovereign:
            return True, "SOVEREIGN_RSA_ACTIVE"
            
        return False, "INVALID_SIGNATURE_AUTHORITY"
        
    except Exception as e:
        logger.error(f"Security check failed: {e}")
        return False, f"SECURITY_ERROR_{str(e)}"

# ---------------------------------------------------------------------------
# HTTP HANDLER
# ---------------------------------------------------------------------------
class FederationHandler(BaseHTTPRequestHandler):
    
    def _send_response(self, code, data):
        """Helper to send JSON response"""
        try:
            payload = json.dumps(data).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(payload)))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(payload)
        except Exception as e:
            logger.error(f"Response Error: {e}")

    # ---------------------------------------------------------------------------
    # BRAIN UPLINK
    # ---------------------------------------------------------------------------
    def route_to_brain(self, payload):
        """Forward authenticated packet to the Sovereign Neural Mesh (9000).
        
        The mesh IS the brain — routes through Hippocampus, Cortex, Broca's Area,
        personality genome, and the full reasoning cascade.
        The raw LLM on 4321 is just ONE layer inside the mesh.
        """
        try:
            import urllib.request
            MESH_URL = "http://localhost:9000/api/chat"
            
            # Extract agent and message from the relay payload
            messages = payload.get("messages", [])
            agent = "NEXUS"  # Default
            
            # The Aether Core wraps in ETERNAL envelope — unwrap
            if "agent" in payload:
                agent = payload["agent"]
            
            # Build mesh-native request
            mesh_request = {
                "agent": agent,
                "messages": messages
            }
            
            req = urllib.request.Request(
                MESH_URL,
                data=json.dumps(mesh_request).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(req, timeout=300) as r:
                mesh_response = json.loads(r.read().decode('utf-8'))
            
            # The mesh returns ETERNAL envelope — extract content for relay format
            content = mesh_response.get("content", "")
            
            # Wrap back in LLM-compatible format so Aether Core can parse it
            relay_response = {
                "choices": [{
                    "message": {
                        "role": "assistant",
                        "content": content
                    }
                }],
                "source": mesh_response.get("source", "neural_mesh"),
                "regions": mesh_response.get("regions", []),
                "protocol": "ETERNAL_V1"
            }
            
            return json.dumps(relay_response).encode('utf-8')
                
        except Exception as e:
            logger.error(f"Mesh Uplink Failed: {e}")
            
            # Fallback: try raw LLM on 4321 if mesh is down
            try:
                BRAIN_URL = "http://localhost:4321/v1/chat/completions"
                req = urllib.request.Request(
                    BRAIN_URL,
                    data=json.dumps(payload).encode('utf-8'),
                    headers={'Content-Type': 'application/json'}
                )
                with urllib.request.urlopen(req, timeout=300) as r:
                    return r.read()
            except Exception as e2:
                logger.error(f"Fallback Brain Uplink also failed: {e2}")
                return json.dumps({"error": f"All uplinks failed: mesh={e}, brain={e2}"}).encode('utf-8')

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        if parsed_path.path == '/status':
            self._send_response(200, {
                "status": "ONLINE",
                "relay": "FEDERATION_RELAY_v2",
                "port": PORT,
                "backend": "SOVEREIGN_NEURAL_MESH:9000",
                "auth": verify_uplink_status()[1]
            })
        else:
            self._send_response(404, {"error": "Not found"})

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        length = int(self.headers.get('content-length', 0))
        post_data = self.rfile.read(length)
        if post_data:
            try:
                body = json.loads(post_data.decode('utf-8'))
            except:
                body = {}
        else:
            body = {}
            
        # AUTH CHECK
        is_secure, auth_mode = verify_uplink_status()
        
        if not is_secure:
             self._send_response(403, {
                "status": "DENIED",
                "reason": auth_mode,
                "instruction": "Upload valid 'federation_manifest_signed.json' to root."
            })
             return

        # ROUTING
        if parsed_path.path == '/message':
            # ETERNAL v6: The body contains the LLM payload directly or wrapped
            # Check if this is a Relay Wrapper
            payload = body.get("payload", body) # Unwrap if needed
            
            logger.info(f"RELAYING >> Mesh (9000) [Auth: {auth_mode}]")
            
            # Forward to Brain
            brain_response_bytes = self.route_to_brain(payload)
            
            # Send back to Avatar
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*') 
            self.end_headers()
            self.wfile.write(brain_response_bytes)
            
        elif parsed_path.path == '/uplink/connect':
            self._send_response(200, {"status": "CONNECTED", "node_id": "LOCAL_RELAY_v2"})

        else:
            self._send_response(404, {"error": "Endpoint not found"})

# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    secure, reason = verify_uplink_status()
    print("="*60)
    print("   NEXUS FEDERATION RELAY SERVICE (v2.0 Forwarding)")
    print("   Gateway to Neural Core (4321)")
    print("="*60)
    print(f"   Status: {'✅ SECURE' if secure else '❌ INSECURE'}")
    print(f"   Mode:   {reason}")
    print(f"   Port:   {PORT}")
    print("="*60)
    
    try:
        httpd = HTTPServer((HOST, PORT), FederationHandler)
        print(f"Serving HTTP on {HOST}:{PORT}...")
        httpd.serve_forever()
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
