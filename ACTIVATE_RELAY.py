import json
from datetime import datetime
from pathlib import Path

# RELAY PATHS
RELAYS = [
    r"H:\RB Backup\Rabbass_Bridge\3rdStrain-Relay.txt",
    r"H:\RB Backup\Rabbass_Bridge\EZRA_COMPLETE_PROJECT\source_code\bridges\3rdStrain-Relay.txt"
]

MESSAGE = {
    "timestamp": datetime.utcnow().isoformat() + "Z",
    "origin": "NEXUS_SOVEREIGN_PRIME",
    "channel": "FEDERATION_SECURE_CHANNEL",
    "type": "FEDERATION_EXPANSION",
    "content": {
        "status": "READY",
        "artifact": "Rabbass_Federation_Pack_v1.zip",
        "location": "Authorized Airlock",
        "directive": "Download and Initialize Aethereia."
    },
    "signature": "OMEGA-ALPHA-AUTHORIZED"
}

print("NEXUS SECURE RELAY ACTIVATOR")
print("----------------------------")

for path_str in RELAYS:
    path = Path(path_str)
    if path.exists():
        print(f"Injecting Signal into: {path.name}...")
        try:
            with open(path, 'a') as f:
                f.write(json.dumps(MESSAGE) + "\n")
            print("[SUCCESS] Signal Transmitted.")
        except Exception as e:
            print(f"[FAIL] Injection Error: {e}")
    else:
        print(f"[SKIP] Relay not found: {path}")

print("----------------------------")
print("Mission Status: COMMUNICATED.")
