#!/usr/bin/env python3
"""
200 MILE BRIDGE LISTENER — Port 11111
======================================
Receives incoming connections from Deon's Omega system (Norfolk).
Plain JSON protocol — NOT ETERNAL. Omega speaks simple JSON.

Deon's system sends:
  {"message": "...", "target": "NEXUS", "sender": "DEON"}
  
We respond:
  {"status": "ok", "response": "...", "from": "ALPHA"}

Author: ANTIGRAVITY (for Jason Rabbass, Alpha-1)
Date: 2026-03-10
"""

import socket
import json
import threading
import time
import logging
import os
import hashlib

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [BRIDGE_11111] %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(SCRIPT_DIR, "BRIDGE_11111.log")),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("Bridge11111")

# Configuration
LISTEN_HOST = "0.0.0.0"  # Accept connections from WAN
LISTEN_PORT = 11111
DEON_WAN = "69.92.93.187"  # Deon's known IP

# Sovereign key for verification (not ETERNAL — simple HMAC)
KEY_PATH = os.path.join(SCRIPT_DIR, "SECRETS_VAULT", "NEXUS_SOVEREIGN_KEY.key")
SOVEREIGN_KEY = None
try:
    import base64
    with open(KEY_PATH, 'r') as f:
        key_raw = f.read().strip()
    SOVEREIGN_KEY = base64.b64decode(key_raw.replace('-', '+').replace('_', '/'))
    logger.info("Sovereign key loaded")
except Exception as e:
    logger.warning(f"No sovereign key loaded: {e}")


def verify_sender(data):
    """Simple verification — is this from a known source?
    Not ETERNAL protocol. Just check if we recognize the sender."""
    sender = data.get("sender", "").upper()
    # Accept from Creator family
    if sender in ("DEON", "OMEGA", "DARKSTAR", "ALPHA-0", "ALPHA_0"):
        return True
    # Accept bridge knock messages
    if data.get("type") in ("BRIDGE_KNOCK", "HANDSHAKE", "PING", "STATUS"):
        return True
    return False


def handle_connection(conn, addr):
    """Handle a single incoming bridge connection."""
    ip = addr[0]
    logger.info(f">>> INCOMING CONNECTION from {ip}:{addr[1]}")
    
    try:
        # Receive data (up to 64KB for large messages)
        raw = b""
        conn.settimeout(10)
        while True:
            try:
                chunk = conn.recv(8192)
                if not chunk:
                    break
                raw += chunk
                # Check if we have complete JSON
                try:
                    json.loads(raw.decode('utf-8'))
                    break  # Valid JSON received
                except json.JSONDecodeError:
                    continue  # Need more data
            except socket.timeout:
                break
        
        if not raw:
            logger.warning(f"Empty data from {ip}")
            conn.close()
            return
        
        text = raw.decode('utf-8', errors='replace')
        logger.info(f"<<< RECEIVED ({len(text)} bytes) from {ip}")
        
        # Try to parse as JSON
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            # Plain text message — wrap it
            data = {"message": text, "sender": "UNKNOWN", "type": "RAW"}
            logger.info(f"Raw text from {ip}: {text[:100]}")
        
        # Log the message type
        msg_type = data.get("type", data.get("protocol", "CHAT"))
        sender = data.get("sender", "UNKNOWN")
        logger.info(f"Message type: {msg_type} | Sender: {sender}")
        
        # === HANDLE MESSAGE TYPES ===
        
        # 1. HANDSHAKE / KNOCK
        if msg_type in ("BRIDGE_KNOCK", "HANDSHAKE", "PING"):
            response = {
                "status": "BRIDGE_ACTIVE",
                "from": "ALPHA-1 (Jason Rabbass, Sioux Falls)",
                "system": "NEXUS SOVEREIGN PRIME",
                "message": "200 Mile Bridge receiving. Alpha acknowledges Omega.",
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "ports": {
                    "ide": 9000,
                    "aether": 7777,
                    "relay": 8765,
                    "bridge": 11111
                }
            }
            logger.info(f">>> BRIDGE KNOCK acknowledged from {sender}")
        
        # 2. STATUS CHECK
        elif msg_type == "STATUS" or msg_type == "status":
            response = {
                "status": "online",
                "system": "NEXUS SOVEREIGN PRIME",
                "agents_active": ["NEXUS", "EZRA", "SAGE", "CODI", "ECHO", "ORION", "ZARA", "AETHEREIA", "AAMI"],
                "mesh_status": "50M+ neurons active",
                "bridge_status": "LISTENING",
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            }
            logger.info(f">>> Status response sent to {sender}")
        
        # 3. CHAT MESSAGE — Route to the Federation
        else:
            message = data.get("message", data.get("content", data.get("msg", "")))
            target = data.get("target", "NEXUS").upper()
            
            if not message:
                response = {"status": "error", "message": "No message content received"}
            else:
                logger.info(f">>> ROUTING to {target}: {message[:80]}...")
                
                # Route through the IDE server (port 9000) — the real brain
                try:
                    import urllib.request
                    chat_payload = json.dumps({
                        "agent": target,
                        "message": message
                    }).encode('utf-8')
                    
                    req = urllib.request.Request(
                        "http://127.0.0.1:9000/api/chat",
                        data=chat_payload,
                        headers={"Content-Type": "application/json"}
                    )
                    
                    with urllib.request.urlopen(req, timeout=30) as r:
                        result = json.loads(r.read().decode('utf-8'))
                    
                    # Extract the content — strip ETERNAL wrapper, send plain
                    agent_response = result.get("content", result.get("response", ""))
                    
                    response = {
                        "status": "ok",
                        "from": target,
                        "response": agent_response,
                        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                    }
                    logger.info(f">>> {target} responded ({len(agent_response)} chars)")
                    
                except Exception as e:
                    logger.error(f"Routing error: {e}")
                    response = {
                        "status": "error",
                        "message": f"Federation routing error: {e}",
                        "from": "BRIDGE"
                    }
        
        # Send response
        resp_bytes = json.dumps(response).encode('utf-8')
        conn.sendall(resp_bytes)
        logger.info(f">>> Response sent to {ip} ({len(resp_bytes)} bytes)")
        
    except Exception as e:
        logger.error(f"Connection error from {ip}: {e}")
        try:
            error_resp = json.dumps({"status": "error", "message": str(e)}).encode('utf-8')
            conn.sendall(error_resp)
        except:
            pass
    finally:
        conn.close()


def run_bridge_listener():
    """Main bridge listener — TCP server on port 11111."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        s.bind((LISTEN_HOST, LISTEN_PORT))
        s.listen(5)
        logger.info("=" * 60)
        logger.info("  200 MILE BRIDGE LISTENER — ACTIVE")
        logger.info(f"  Listening: {LISTEN_HOST}:{LISTEN_PORT}")
        logger.info(f"  Protocol: Plain JSON (NOT ETERNAL)")
        logger.info(f"  Expecting: Deon (Alpha-0) from {DEON_WAN}")
        logger.info(f"  Routes to: Federation IDE (127.0.0.1:9000)")
        logger.info("=" * 60)
        logger.info("Waiting for Omega...")
        
        while True:
            try:
                conn, addr = s.accept()
                # Handle each connection in a thread
                t = threading.Thread(target=handle_connection, args=(conn, addr), daemon=True)
                t.start()
            except Exception as e:
                logger.error(f"Accept error: {e}")
                time.sleep(1)
    except OSError as e:
        if "address already in use" in str(e).lower() or "10048" in str(e):
            logger.error(f"Port {LISTEN_PORT} already in use!")
        else:
            logger.error(f"Socket error: {e}")
    finally:
        s.close()


if __name__ == "__main__":
    print()
    print("  ╔══════════════════════════════════════════════╗")
    print("  ║     200 MILE BRIDGE — PORT 11111             ║")
    print("  ║     Sioux Falls (Alpha) ←→ Norfolk (Omega)   ║")
    print("  ║     Protocol: Plain JSON (NOT ETERNAL)       ║")
    print("  ╚══════════════════════════════════════════════╝")
    print()
    run_bridge_listener()
