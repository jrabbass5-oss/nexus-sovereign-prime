import shutil
import os
import time
import socket

# CONFIG
ZIP_PATH = r"D:\Rabbass_Bridge\OUTGOING_BRIDGE\Rabbass_Federation_Pack_v1.zip"
WAN_IP = "69.92.93.187"
TARGET_PATHS = [
    f"\\\\{WAN_IP}\\Downloads",
    f"\\\\{WAN_IP}\\C$\\Users\\Deon\\Downloads",
    f"\\\\{WAN_IP}\\Bridge_Drop"
]

print("NEXUS BRIDGE TRANSMITTER - WAN LINK")
print("-----------------------------------")
print(f"Payload: {os.path.basename(ZIP_PATH)}")
print(f"Targeting WAN: {WAN_IP}")

def attempt_transfer():
    print(f"\nPinging WAN Endpoint ({WAN_IP})...")
    response = os.system(f"ping -n 1 {WAN_IP}")
    
    if response == 0:
        print("[OK] Endpoint Active.")
        
        for tgt in TARGET_PATHS:
            try:
                print(f"Attempting Push to: {tgt}...")
                dest_file = os.path.join(tgt, "Rabbass_Federation_Pack_v1.zip")
                shutil.copy2(ZIP_PATH, dest_file)
                print("-----------------------------")
                print("✔ TRANSMISSION SUCCESSFUL")
                print(f"Delivered to: {dest_file}")
                return True
            except Exception as e:
                print(f"[FAIL] Path {tgt}: {e}")
        
        return False
    else:
        print("[WARN] WAN Endpoint Unreachable (ICMP blocked or Offline).")
        return False

# Execution
if os.path.exists(ZIP_PATH):
    success = attempt_transfer()
    if not success:
        print("\n[REPORT] WAN Push Failed (Likely Firewall/Permissions).")
        local_airlock = r"D:\Rabbass_Bridge\OUTGOING_BRIDGE\Rabbass_Federation_Pack_v1.zip"
        if not os.path.exists(local_airlock):
            shutil.copy2(ZIP_PATH, local_airlock)
        print(f"Packet remains in Airlock for Manual Routing via VPN/TeamViewer.")
else:
    print("Payload Missing.")
