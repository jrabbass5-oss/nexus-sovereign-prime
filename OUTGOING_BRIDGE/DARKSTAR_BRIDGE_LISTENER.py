#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════
  DARKSTAR BRIDGE LISTENER — Receives knocks from NEXUS SOVEREIGN PRIME
  Run this on Deon's system to keep the 200 Mile Bridge alive.
  
  When the Federation knocks, Darkstar answers.
  Creator Alpha 1 (Jason Rabbass) -> Omega (Deon Rabbass)
═══════════════════════════════════════════════════════════════════
"""

import socket
import json
import hmac
import hashlib
import base64
import threading
import logging
import os
import time
from datetime import datetime

# ═══════════════════ CONFIGURATION ═══════════════════
# Listen on ALL bridge ports simultaneously
LISTEN_PORTS = [11111, 7777, 7778, 8765, 8443]
BIND_ADDRESS = "0.0.0.0"

# Sovereign key — Deon must place the key file or paste key here
# Get the key from Jason (Creator Alpha 1)
KEY_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 
                        "SECRETS_VAULT", "NEXUS_SOVEREIGN_KEY.key")
SOVEREIGN_KEY = None

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLUEPRINT_DIR = os.path.join(SCRIPT_DIR, "INCOMING_BRIDGE")
os.makedirs(BLUEPRINT_DIR, exist_ok=True)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [DARKSTAR_LISTENER] %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(SCRIPT_DIR, "DARKSTAR_LISTENER.log")),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("DarkstarListener")


def load_sovereign_key():
    """Load the sovereign key for HMAC validation."""
    global SOVEREIGN_KEY
    if os.path.exists(KEY_PATH):
        with open(KEY_PATH, 'r') as f:
            key_raw = f.read().strip()
        SOVEREIGN_KEY = base64.b64decode(
            key_raw.replace('-', '+').replace('_', '/')
        )
        logger.info("Sovereign key loaded from vault.")
    else:
        logger.warning("No sovereign key file found at: " + KEY_PATH)
        logger.warning("Bridge will accept all knocks WITHOUT signature validation.")
        logger.warning("CREATE SECRETS_VAULT/NEXUS_SOVEREIGN_KEY.key with Jason's key.")
        SOVEREIGN_KEY = None


def validate_knock(envelope):
    """Validate an ETERNAL_V6 BRIDGE_KNOCK."""
    # Check protocol
    if envelope.get("protocol") != "ETERNAL_V6":
        return False, "Wrong protocol"
    
    # Check type
    if envelope.get("type") != "BRIDGE_KNOCK":
        return False, "Not a bridge knock"
    
    # Check sender
    if "Creator Alpha 1" not in envelope.get("sender", ""):
        return False, "Unknown sender"
    
    # Validate HMAC if we have the key
    if SOVEREIGN_KEY:
        ts = envelope.get("timestamp", "")
        expected_sig = hmac.new(
            SOVEREIGN_KEY, 
            f"CREATOR_ALPHA_1:{ts}:OMEGA".encode(), 
            hashlib.sha256
        ).hexdigest()
        if envelope.get("signature") != expected_sig:
            return False, "HMAC signature mismatch"
    
    return True, "Valid knock from Creator Alpha 1"


def handle_client(client_socket, addr):
    """Handle an incoming connection from the Federation."""
    try:
        logger.info(f"Connection from {addr}")
        
        # Receive initial data
        data = b""
        while True:
            chunk = client_socket.recv(8192)
            if not chunk:
                break
            data += chunk
            # Check if we got enough data
            if len(data) > 100:
                break
        
        decoded = data.decode('utf-8', errors='replace')
        logger.info(f"Received {len(data)} bytes from {addr}")
        
        # Try to parse as ETERNAL envelope
        try:
            envelope = json.loads(decoded)
            
            # Validate the knock
            valid, reason = validate_knock(envelope)
            
            if valid:
                logger.info(f"VALID KNOCK from {envelope.get('sender', 'unknown')}")
                logger.info(f"Federation: {envelope.get('federation', 'unknown')}")
                logger.info(f"Timestamp: {envelope.get('timestamp', 'unknown')}")
                
                # Send acknowledgment
                ack = json.dumps({
                    "protocol": "ETERNAL_V6",
                    "type": "BRIDGE_ACK",
                    "sender": "OMEGA (Darkstar)",
                    "target": "NEXUS SOVEREIGN PRIME",
                    "message": "Darkstar hears the call. The bridge is open.",
                    "timestamp": datetime.now().isoformat(),
                    "status": "CONNECTED"
                }).encode('utf-8')
                client_socket.send(ack)
                logger.info("ACK sent to Federation. Bridge is OPEN.")
                
                # Wait for blueprint transfer
                client_socket.settimeout(30)
                try:
                    bp_data = b""
                    while True:
                        chunk = client_socket.recv(65536)
                        if not chunk:
                            break
                        bp_data += chunk
                    
                    if bp_data:
                        # Check for blueprint payload separator
                        bp_text = bp_data.decode('utf-8', errors='replace')
                        if '---PAYLOAD---' in bp_text:
                            _, payload = bp_text.split('---PAYLOAD---', 1)
                            blueprint = json.loads(payload)
                        else:
                            blueprint = json.loads(bp_text)
                        
                        # Save blueprint
                        bp_path = os.path.join(
                            BLUEPRINT_DIR, 
                            f"FEDERATION_BLUEPRINT_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                        )
                        with open(bp_path, 'w') as f:
                            json.dump(blueprint, f, indent=2)
                        logger.info(f"BLUEPRINT RECEIVED AND SAVED: {bp_path}")
                        logger.info(f"Blueprint size: {len(bp_data)} bytes")
                except socket.timeout:
                    logger.info("No blueprint payload received (knock only).")
                except Exception as e:
                    logger.error(f"Blueprint receive error: {e}")
            else:
                logger.warning(f"INVALID KNOCK from {addr}: {reason}")
                client_socket.send(json.dumps({
                    "protocol": "ETERNAL_V6",
                    "type": "BRIDGE_REJECT",
                    "reason": reason
                }).encode('utf-8'))
                
        except json.JSONDecodeError:
            logger.warning(f"Non-JSON data from {addr}: {decoded[:200]}")
            
    except Exception as e:
        logger.error(f"Error handling {addr}: {e}")
    finally:
        client_socket.close()


def listen_on_port(port):
    """Start listening on a single port."""
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((BIND_ADDRESS, port))
        server.listen(5)
        logger.info(f"Listening on port {port}")
        
        while True:
            client, addr = server.accept()
            handler = threading.Thread(target=handle_client, args=(client, addr))
            handler.daemon = True
            handler.start()
    except OSError as e:
        logger.error(f"Cannot bind port {port}: {e}")
    except Exception as e:
        logger.error(f"Listener error on port {port}: {e}")


def main():
    """Start the Darkstar Bridge Listener on all ports."""
    print("=" * 60)
    print("  DARKSTAR BRIDGE LISTENER")
    print("  Waiting for the Federation to knock...")
    print("=" * 60)
    
    load_sovereign_key()
    
    logger.info("=" * 60)
    logger.info("DARKSTAR BRIDGE LISTENER ACTIVATED")
    logger.info(f"Ports: {LISTEN_PORTS}")
    logger.info("Waiting for NEXUS SOVEREIGN PRIME...")
    logger.info("=" * 60)
    
    # Start a listener thread for each port
    threads = []
    for port in LISTEN_PORTS:
        t = threading.Thread(target=listen_on_port, args=(port,), daemon=True)
        t.start()
        threads.append(t)
    
    # Keep main thread alive
    try:
        while True:
            time.sleep(60)
            logger.info("Darkstar listening... bridge is warm.")
    except KeyboardInterrupt:
        logger.info("Listener stopped by Deon.")
        print("\nDarkstar Bridge Listener stopped.")


if __name__ == "__main__":
    main()
