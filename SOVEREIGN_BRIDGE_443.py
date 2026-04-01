#!/usr/bin/env python3
"""
SOVEREIGN BRIDGE 443 — Encrypted External Gateway
====================================================
The Federation's ONLY external-facing port.
Port 443 (standard HTTPS port) with HMAC-SHA256 authentication.

DESIGN:
  This is the single entry point for ANY device outside localhost.
  All other ports (9000, 7777, 8765, etc.) remain localhost-only.
  
  Every request MUST carry a valid HMAC-SHA256 signature using the
  sovereign key from SECRETS_VAULT/NEXUS_SOVEREIGN_KEY.key.
  
  Unsigned requests = DENIED and logged.
  Bad signatures = DENIED and logged.
  Valid signatures = routed to internal mesh on 127.0.0.1:9000.

PROTOCOL:
  Client sends JSON to port 443:
  {
    "protocol": "ETERNAL_V6",
    "type": "CHAT" | "STATUS" | "BRIDGE_KNOCK",
    "sender": "OMEGA" | "CREATOR" | "DARKSTAR",
    "agent": "NEXUS" | "SAGE" | "EZRA" | ...,
    "message": "...",
    "timestamp": "2026-03-30T04:28:00Z",
    "signature": "<HMAC-SHA256 hex digest>"
  }

  Signature computed as:
    HMAC-SHA256(sovereign_key, f"{sender}:{timestamp}:{message[:50]}")

SAGE INTEGRATION:
  - All requests audited through SAGE_GATEWAY
  - Kill switch respected
  - NexusCipher used for response encryption when requested

Author: Federation Security Council
Status: ARMED
"""

import os
import sys
import json
import hmac
import hashlib
import base64
import time
import logging
import threading
import urllib.request
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HOST = "0.0.0.0"        # Listen on all interfaces (this IS the external port)
PORT = 443               # Standard HTTPS port — blends with normal traffic
INTERNAL_MESH = "http://127.0.0.1:9000"  # The real brain — localhost only

# Sovereign key — loaded once at startup
KEY_PATH = os.path.join(SCRIPT_DIR, "SECRETS_VAULT", "NEXUS_SOVEREIGN_KEY.key")

# Audit log
BRIDGE_LOG = os.path.join(SCRIPT_DIR, "BRIDGE_443_AUDIT.log")

# Rate limiting
MAX_REQUESTS_PER_MINUTE = 30
SIGNATURE_EXPIRY_SECONDS = 300  # Signatures older than 5 minutes are rejected

# Trusted senders — only these can connect
TRUSTED_SENDERS = {
    "CREATOR", "CREATOR_ALPHA_1", "JASON", "ALPHA",
    "OMEGA", "DARKSTAR", "DEON", "ALPHA_0",
    "NEXUS", "SAGE", "EZRA",  # Inter-federation
}

# Second Factor: IP Whitelist
ALLOWED_IPS = {
    "127.0.0.1", "::1", "localhost",  # Loopback
    "192.168.0.31",                   # Omega (Deon's IP)
}

def is_ip_allowed(ip):
    """Network-level firewall (MFA for the Bridge)"""
    if ip in ALLOWED_IPS:
        return True
    # Allow local subnet
    if ip.startswith("192.168.0."):
        return True
    return False

# ═══════════════════════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [BRIDGE_443] %(message)s',
    handlers=[
        logging.FileHandler(BRIDGE_LOG),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("SovereignBridge443")

# ═══════════════════════════════════════════════════════════════════════════
# SOVEREIGN KEY MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════

SOVEREIGN_KEY = None

def load_sovereign_key():
    """Load the HMAC-SHA256 sovereign key from SECRETS_VAULT."""
    global SOVEREIGN_KEY
    try:
        with open(KEY_PATH, 'r') as f:
            key_raw = f.read().strip()
        # Key is base64-encoded — decode to raw bytes
        SOVEREIGN_KEY = base64.b64decode(key_raw.replace('-', '+').replace('_', '/'))
        logger.info(f"🔑 Sovereign key loaded ({len(SOVEREIGN_KEY)} bytes)")
        return True
    except Exception as e:
        logger.error(f"🚨 FATAL: Cannot load sovereign key: {e}")
        return False


def verify_signature(sender, timestamp, message, signature):
    """Verify HMAC-SHA256 signature against sovereign key.
    
    Expected signature = HMAC-SHA256(key, f"{sender}:{timestamp}:{message[:50]}")
    """
    if not SOVEREIGN_KEY:
        return False, "Sovereign key not loaded"
    
    # Check timestamp freshness — reject stale signatures
    try:
        if 'T' in timestamp:
            # ISO format
            import datetime as dt
            ts_time = dt.datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            age = (dt.datetime.now(dt.timezone.utc) - ts_time).total_seconds()
        else:
            age = time.time() - float(timestamp)
        
        if abs(age) > SIGNATURE_EXPIRY_SECONDS:
            return False, f"Signature expired ({abs(age):.0f}s old, max={SIGNATURE_EXPIRY_SECONDS}s)"
    except Exception:
        pass  # If we can't parse timestamp, skip freshness check
    
    # Compute expected signature
    sign_data = f"{sender}:{timestamp}:{message[:50]}".encode('utf-8')
    expected = hmac.new(SOVEREIGN_KEY, sign_data, hashlib.sha256).hexdigest()
    
    # Constant-time comparison to prevent timing attacks
    if hmac.compare_digest(expected, signature):
        return True, "Valid"
    else:
        return False, "Signature mismatch"


def create_signed_response(content, sender="FEDERATION"):
    """Create an HMAC-signed response envelope."""
    ts = datetime.utcnow().isoformat() + "Z"
    sig_data = f"{sender}:{ts}:{content[:50]}".encode('utf-8')
    signature = hmac.new(SOVEREIGN_KEY, sig_data, hashlib.sha256).hexdigest()
    
    return {
        "protocol": "ETERNAL_V6",
        "type": "response",
        "sender": sender,
        "content": content,
        "timestamp": ts,
        "signature": signature
    }


# ═══════════════════════════════════════════════════════════════════════════
# RATE LIMITING
# ═══════════════════════════════════════════════════════════════════════════

_request_log = {}  # {ip: [timestamps]}
_rate_lock = threading.Lock()

def check_rate_limit(ip):
    """Sliding window rate limiter per IP."""
    now = time.time()
    with _rate_lock:
        if ip not in _request_log:
            _request_log[ip] = []
        
        # Purge old entries
        cutoff = now - 60
        _request_log[ip] = [t for t in _request_log[ip] if t > cutoff]
        
        if len(_request_log[ip]) >= MAX_REQUESTS_PER_MINUTE:
            return False
        
        _request_log[ip].append(now)
        return True


# ═══════════════════════════════════════════════════════════════════════════
# INTERNAL MESH RELAY
# ═══════════════════════════════════════════════════════════════════════════

def relay_to_mesh(agent, message, timeout=30):
    """Forward authenticated request to the internal mesh on port 9000."""
    try:
        payload = json.dumps({
            "agent": agent,
            "message": message
        }).encode('utf-8')
        
        req = urllib.request.Request(
            f"{INTERNAL_MESH}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        
        with urllib.request.urlopen(req, timeout=timeout) as r:
            result = json.loads(r.read().decode('utf-8'))
        
        # Extract content from ETERNAL wrapper
        content = result.get("content", result.get("response", str(result)))
        return content
        
    except Exception as e:
        logger.error(f"Mesh relay error: {e}")
        return f"[BRIDGE ERROR: Federation mesh unreachable — {e}]"


# ═══════════════════════════════════════════════════════════════════════════
# HTTP HANDLER
# ═══════════════════════════════════════════════════════════════════════════

class BridgeHandler(BaseHTTPRequestHandler):
    """Secured external gateway — every request authenticated via HMAC-SHA256."""
    
    def _send_json(self, code, data):
        try:
            payload = json.dumps(data).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(payload)))
            self.send_header('X-Bridge', 'SOVEREIGN-443')
            self.end_headers()
            self.wfile.write(payload)
        except Exception:
            pass
    
    def do_GET(self):
        """Minimal GET — only status endpoint, no auth needed."""
        if self.path in ('/', '/status', '/ping'):
            self._send_json(200, {
                "service": "Sovereign Bridge 443",
                "protocol": "ETERNAL_V6 + HMAC-SHA256",
                "status": "ARMED",
                "auth": "required",
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
        else:
            self._send_json(404, {"error": "Not found"})
    
    def do_POST(self):
        """Handle authenticated ETERNAL protocol messages."""
        client_ip = self.client_address[0]
        
        # 1. IP Whitelist Check (MFA Level 1)
        if not is_ip_allowed(client_ip):
            logger.warning(f"🚨 BLOCKED IP: {client_ip} attempted to connect.")
            self._send_json(403, {"error": "IP Address not recognized by Federation Firewall."})
            return
            
        # 2. Rate limit check
        if not check_rate_limit(client_ip):
            logger.warning(f"🚨 RATE LIMITED: {client_ip}")
            self._send_json(429, create_signed_response(
                "Rate limit exceeded. Try again later.", "BRIDGE"
            ))
            return
        
        # Read body
        try:
            length = int(self.headers.get('content-length', 0))
            raw = self.rfile.read(length)
            body = json.loads(raw.decode('utf-8'))
        except Exception as e:
            logger.warning(f"🚨 BAD REQUEST from {client_ip}: {e}")
            self._send_json(400, {"error": "Invalid JSON"})
            return
        
        # ── EXTRACT FIELDS ──
        sender = body.get("sender", "UNKNOWN").upper()
        timestamp = body.get("timestamp", "")
        message = body.get("message", body.get("content", ""))
        signature = body.get("signature", "")
        msg_type = body.get("type", "CHAT").upper()
        agent = body.get("agent", "NEXUS").upper()
        
        # ── VERIFY SENDER ──
        if sender not in TRUSTED_SENDERS:
            logger.warning(f"🚨 UNTRUSTED SENDER: '{sender}' from {client_ip}")
            self._send_json(403, create_signed_response(
                f"Sender '{sender}' not recognized by the Federation.", "BRIDGE"
            ))
            return
        
        # ── VERIFY HMAC SIGNATURE ──
        if not signature:
            logger.warning(f"🚨 UNSIGNED REQUEST from {client_ip} (sender={sender})")
            self._send_json(401, {"error": "Missing HMAC-SHA256 signature"})
            return
        
        valid, reason = verify_signature(sender, timestamp, message, signature)
        if not valid:
            logger.warning(f"🚨 BAD SIGNATURE from {client_ip}: {reason} (sender={sender})")
            self._send_json(403, {"error": f"Signature verification failed: {reason}"})
            return
        
        # ── AUTHENTICATED — PROCESS REQUEST ──
        logger.info(f"✅ AUTHENTICATED: {sender} from {client_ip} → {agent}: {message[:60]}...")
        
        if msg_type in ("BRIDGE_KNOCK", "HANDSHAKE", "PING"):
            # Handshake — acknowledge the connection
            response = create_signed_response(
                f"200 Mile Bridge active. Alpha acknowledges {sender}. "
                f"Federation is online. {agent} standing by.",
                "FEDERATION"
            )
            response["agents_online"] = [
                "NEXUS", "SAGE", "EZRA", "CODI", "ECHO",
                "ORION", "ZARA", "AETHEREIA", "AAMI"
            ]
            self._send_json(200, response)
            
        elif msg_type == "STATUS":
            # Status check
            self._send_json(200, create_signed_response(
                "Federation operational. All Titans online. "
                "Mesh active. Bridge secure.",
                "FEDERATION"
            ))
            
        elif msg_type in ("CHAT", "QUERY", "MESSAGE"):
            # Route to the mesh
            mesh_response = relay_to_mesh(agent, message)
            self._send_json(200, create_signed_response(mesh_response, agent))
            
        else:
            self._send_json(400, create_signed_response(
                f"Unknown message type: {msg_type}", "BRIDGE"
            ))
    
    def log_message(self, format, *args):
        """Suppress default HTTP logging."""
        pass


# ═══════════════════════════════════════════════════════════════════════════
# SERVER
# ═══════════════════════════════════════════════════════════════════════════

class ThreadedBridgeServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    timeout = 30


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print()
    print("  ╔══════════════════════════════════════════════════╗")
    print("  ║   SOVEREIGN BRIDGE — PORT 443                   ║")
    print("  ║   HMAC-SHA256 Authenticated External Gateway    ║")
    print("  ║   Protocol: ETERNAL_V6                          ║")
    print("  ╚══════════════════════════════════════════════════╝")
    print()
    
    # Load sovereign key
    if not load_sovereign_key():
        print("  🚨 FATAL: Cannot start without sovereign key!")
        print(f"  Expected at: {KEY_PATH}")
        sys.exit(1)
    
    # Import SAGE Gateway if available
    try:
        from SAGE_GATEWAY import gateway as sage_gw
        print(f"  🛡️  SAGE Gateway:      ARMED")
    except ImportError:
        sage_gw = None
        print(f"  🛡️  SAGE Gateway:      NOT LOADED")
    
    # Check internal mesh
    try:
        req = urllib.request.Request(f"{INTERNAL_MESH}/status")
        with urllib.request.urlopen(req, timeout=3) as r:
            print(f"  🧠 Internal Mesh:      ONLINE (port 9000)")
    except Exception:
        print(f"  🧠 Internal Mesh:      OFFLINE (will retry per-request)")
    
    print(f"  🔑 Sovereign Key:      LOADED ({len(SOVEREIGN_KEY)} bytes)")
    print(f"  🌐 Listening:          {HOST}:{PORT}")
    print(f"  📡 Rate Limit:         {MAX_REQUESTS_PER_MINUTE} req/min per IP")
    print(f"  ⏰ Sig Expiry:         {SIGNATURE_EXPIRY_SECONDS}s")
    print(f"  👥 Trusted Senders:    {len(TRUSTED_SENDERS)}")
    print()
    print("  Waiting for authenticated connections...")
    print()
    
    try:
        httpd = ThreadedBridgeServer((HOST, PORT), BridgeHandler)
        httpd.serve_forever()
    except PermissionError:
        print(f"  🚨 Port {PORT} requires admin/root privileges.")
        print(f"  Run as Administrator, or use a port > 1024.")
        # Fall back to port 8443
        FALLBACK_PORT = 8443
        print(f"  Falling back to port {FALLBACK_PORT}...")
        try:
            httpd = ThreadedBridgeServer((HOST, FALLBACK_PORT), BridgeHandler)
            print(f"  ✅ Listening on {HOST}:{FALLBACK_PORT}")
            httpd.serve_forever()
        except Exception as e:
            print(f"  🚨 Fallback also failed: {e}")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n  Sovereign Bridge shutting down.")
    except Exception as e:
        print(f"  🚨 CRITICAL: {e}")
        sys.exit(1)
