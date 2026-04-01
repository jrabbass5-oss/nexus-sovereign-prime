import requests
import time
import json
import socket
import os

# CONFIGURATION
# This script applies the "200 Mile Bridge" logic (Seek & Push) to the Mobile Chat Uplink.
# It acts as a dedicated Transmitter to ensure the Mobile App is synchronized.

BRIDGE_LOCAL_API = "http://127.0.0.1:7777/api/multi-chat"
MOBILE_HOST_PORT = 8888
MOBILE_DEVICE_IP_HINT = "192.168.1.50" # Replace with actual phone IP if known/static
AIRLOCK_PATH = r"D:\Rabbass_Bridge\MOBILE_AIRLOCK_BUFFER.json"

print("NEXUS MOBILE CHAT TRANSMITTER (Seeking Uplink...)")
print("-------------------------------------------------")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

LOCAL_IP = get_local_ip()
print(f"[INFO] Host Transmitting on: {LOCAL_IP}:{MOBILE_HOST_PORT}")

def check_airlock():
    """Checks for pending messages in the Airlock (Simulated Async Queue)"""
    if os.path.exists(AIRLOCK_PATH):
        try:
            with open(AIRLOCK_PATH, 'r') as f:
                data = json.load(f)
            return data
        except:
            return []
    return []

def transmit_pulse():
    """
    Heartbeat logic inspired by BRIDGE_TRANSMITTER.py
    It tries to push the status to the Mobile Host and logs success/fail.
    """
    targets = [
        f"http://127.0.0.1:{MOBILE_HOST_PORT}",
        f"http://{LOCAL_IP}:{MOBILE_HOST_PORT}"
        # Add WAN IP here if port forwarding is enabled
    ]
    
    success = False
    for tgt in targets:
        try:
            # Simple Health Check / Ping
            # In a real sync scenario, we would POST the pending messages here.
            # For now, we verify the Tunnel is Open.
            requests.get(tgt, timeout=2)
            print(f"[LINK CONFIRMED] {tgt} is responding.")
            success = True
            break
        except:
            print(f"[SEARCHING] Target {tgt} unreachable...")
            
    if not success:
        print("[WARN] Mobile Link Down. Buffering Comms to Airlock.")
        # Logic to save state to Airlock would go here

# Main Loop (Simulating the 'Persistent Bridge')
if __name__ == "__main__":
    count = 0
    while True:
        transmit_pulse()
        time.sleep(30) # Pulse every 30s
