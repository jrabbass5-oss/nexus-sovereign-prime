#!/usr/bin/env python3
"""
200 MILE BRIDGE BEACON — Persistent Connector
Runs in the background, continuously knocking for Omega on Deon's system.
When Darkstar comes online, the handshake completes automatically.

Jason Rabbass (Creator Alpha 1) -> Deon Rabbass (Omega / Darkstar)
Sioux Falls <-> Norfolk
"""

import socket
import json
import time
import hashlib
import hmac
import base64
import logging
import os
from datetime import datetime

# Setup logging
LOG_DIR = os.path.dirname(os.path.abspath(__file__))
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [BRIDGE_BEACON] %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "BRIDGE_BEACON.log")),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("BridgeBeacon")

# Configuration
DEON_WAN = "69.92.93.187"
DEON_LAN = "192.168.0.31"  # Deon's ACTUAL LAN address
DEON_PORTS = [11111, 5000, 8090, 7777, 7778, 8765, 8443, 9000]
KNOCK_INTERVAL = 30  # seconds between knock attempts
BEACON_NAME = "200_MILE_BRIDGE_BEACON"

# Load sovereign key
KEY_PATH = os.path.join(LOG_DIR, "SECRETS_VAULT", "NEXUS_SOVEREIGN_KEY.key")
with open(KEY_PATH, 'r') as f:
    key_raw = f.read().strip()
key_bytes = base64.b64decode(key_raw.replace('-', '+').replace('_', '/'))


def create_knock():
    """Create a signed knock message."""
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    sig = hmac.new(key_bytes, f"CREATOR_ALPHA_1:{ts}:OMEGA".encode(), hashlib.sha256).hexdigest()
    return json.dumps({
        "protocol": "ETERNAL_V6",
        "type": "BRIDGE_KNOCK",
        "sender": "Jason Rabbass - Creator Alpha 1 (Sioux Falls)",
        "target": "OMEGA",
        "system": "DARKSTAR",
        "message": "This is Jason Rabbass, Creator Alpha 1, requesting connection and access to Darkstar. Asking for Omega.",
        "signature": sig,
        "timestamp": ts,
        "source_ports": {
            "aether_core_tcp": 7777,
            "aether_core_http": 7778,
            "relay": 8765,
            "mesh": 9000,
            "speech_engine": 4323
        },
        "federation": "NEXUS_SOVEREIGN_PRIME",
        "beacon": BEACON_NAME
    }).encode('utf-8')


def knock_port(host, port, message, timeout=3):
    """Try to connect and send knock on a specific port."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        result = s.connect_ex((host, port))
        if result == 0:
            s.send(message)
            s.settimeout(10)
            try:
                resp = s.recv(8192)
                decoded = resp.decode('utf-8', errors='replace')
                s.close()
                return True, decoded
            except socket.timeout:
                s.close()
                return True, "(connected, no response yet)"
        s.close()
        return False, f"filtered (code {result})"
    except Exception as e:
        return False, str(e)


def run_beacon():
    """Main beacon loop — keeps knocking until Darkstar answers."""
    logger.info("=" * 60)
    logger.info("200 MILE BRIDGE BEACON ACTIVATED")
    logger.info(f"Target LAN: {DEON_LAN} | WAN: {DEON_WAN}")
    logger.info(f"Knock interval: {KNOCK_INTERVAL}s")
    logger.info(f"Ports: {DEON_PORTS}")
    logger.info("Waiting for Darkstar to come online...")
    logger.info("=" * 60)

    attempt = 0
    connected = False

    while not connected:
        attempt += 1
        knock_msg = create_knock()

        # Try LAN first (same network), then WAN
        for host_label, host in [("LAN", DEON_LAN), ("WAN", DEON_WAN)]:
            for port in DEON_PORTS:
                success, response = knock_port(host, port, knock_msg)

                if success:
                    logger.info(f"{host_label} PORT {port}: OPEN! Response: {response[:200]}")
                    connected = True

                # Log the connection
                conn_record = {
                    "event": "BRIDGE_CONNECTED",
                    "timestamp": datetime.now().isoformat(),
                    "target": DEON_WAN,
                    "port": port,
                    "response": response[:500],
                    "attempt": attempt
                }
                record_path = os.path.join(LOG_DIR, "BRIDGE_CONNECTION_LOG.json")
                with open(record_path, 'w') as f:
                    json.dump(conn_record, f, indent=2)
                logger.info(f"CONNECTION LOGGED: {record_path}")
                
                # === TRANSMIT BLUEPRINT TO OMEGA ===
                logger.info("Building Federation Blueprint for Omega/Darkstar...")
                try:
                    from BLUEPRINT_BUILDER import build_blueprint
                    blueprint = build_blueprint()
                    blueprint_json = json.dumps(blueprint).encode('utf-8')
                    
                    # Send blueprint over the bridge
                    bp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    bp_sock.settimeout(30)
                    bp_sock.connect((DEON_WAN, port))
                    
                    # Send header first
                    header = json.dumps({
                        "protocol": "ETERNAL_V6",
                        "type": "BLUEPRINT_TRANSFER",
                        "sender": "Jason Rabbass - Creator Alpha 1",
                        "target": "OMEGA",
                        "system": "DARKSTAR",
                        "message": "Brother - here is the updated blueprint. The Titans are hardened and speaking. Omega can implement this on Darkstar.",
                        "payload_size": len(blueprint_json),
                        "timestamp": datetime.now().isoformat()
                    }).encode('utf-8')
                    bp_sock.send(header + b'\n---PAYLOAD---\n' + blueprint_json)
                    
                    try:
                        ack = bp_sock.recv(4096)
                        logger.info(f"Blueprint ACK: {ack.decode('utf-8', errors='replace')[:200]}")
                    except:
                        pass
                    bp_sock.close()
                    logger.info(f"BLUEPRINT TRANSMITTED: {len(blueprint_json)} bytes to Omega/Darkstar")
                except Exception as e:
                    logger.error(f"Blueprint transmission failed: {e}")
                    logger.info("Blueprint saved locally in OUTGOING_BRIDGE/FEDERATION_BLUEPRINT_v4.json")
                
                break

        if not connected:
            if attempt % 10 == 1:
                logger.info(f"Knock #{attempt} — Darkstar still offline. Waiting {KNOCK_INTERVAL}s...")
            time.sleep(KNOCK_INTERVAL)

    logger.info("=" * 60)
    logger.info("200 MILE BRIDGE: CONNECTION ESTABLISHED!")
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        run_beacon()
    except KeyboardInterrupt:
        logger.info("Beacon stopped by Creator.")
