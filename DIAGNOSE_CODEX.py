import urllib.request
import json
import socket
import sys

PORT = 5556
HOST = "127.0.0.1"
BASE_URL = f"http://{HOST}:{PORT}"

print(f"--- DIAGNOSTIC START: {BASE_URL} ---")

# 1. TCP Connection Check
print(f"\n[1] Checking TCP Connection to {HOST}:{PORT}...")
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(2)
result = sock.connect_ex((HOST, PORT))
if result == 0:
    print("SUCCESS: Port is open and accepting connections.")
else:
    print(f"FAILURE: Port is closed or unreachable (Code: {result}).")
    print("CHECK: Is llama-server.exe running? Check the launch window for errors.")
    sys.exit(1)
sock.close()

# 2. API Health Check (/v1/models)
print(f"\n[2] Checking API Health ({BASE_URL}/v1/models)...")
try:
    with urllib.request.urlopen(f"{BASE_URL}/v1/models", timeout=5) as response:
        print(f"SUCCESS: Server returned {response.status}")
        print(f"Response: {response.read().decode()}")
except urllib.error.HTTPError as e:
    print(f"FAILURE: HTTP {e.code} - {e.reason}")
    print(e.read().decode())
except Exception as e:
    print(f"FAILURE: {e}")

# 3. Chat Completion Test (Simple)
print(f"\n[3] Testing Simple Chat Completion...")
payload = {
    "model": "phi-3",
    "messages": [
        {"role": "system", "content": "You are a test."},
        {"role": "user", "content": "Ping."}
    ],
    "stream": False
}

try:
    req = urllib.request.Request(
        f"{BASE_URL}/v1/chat/completions",
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        print(f"SUCCESS: Server returned {response.status}")
        content = json.loads(response.read().decode())
        print(f"Content: {content['choices'][0]['message']['content']}")
except urllib.error.HTTPError as e:
    print(f"FAILURE: HTTP {e.code} - {e.reason}")
    print(f"Body: {e.read().decode()}")
except Exception as e:
    print(f"FAILURE: {e}")

print("\n--- DIAGNOSTIC END ---")
