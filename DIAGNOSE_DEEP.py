import urllib.request
import json
import time

PORT = 5556
HOST = "127.0.0.1"
BASE_URL = f"http://{HOST}:{PORT}"

print(f"--- DEEP DIAGNOSTIC: {BASE_URL} ---")

# 1. Get Model Name
print("\n[1] Fetching Model ID...")
model_id = "phi-3" # Fallback
try:
    with urllib.request.urlopen(f"{BASE_URL}/v1/models", timeout=5) as response:
        data = json.loads(response.read().decode())
        if 'data' in data and len(data['data']) > 0:
            model_id = data['data'][0]['id']
            print(f"SUCCESS: Found active model: '{model_id}'")
        else:
            print("WARNING: No models returned by server.")
except Exception as e:
    print(f"FAILURE attempting to fetch models: {e}")

# 2. Try Generation with CORRECT ID
print(f"\n[2] Testing Generation with model='{model_id}'...")
payload = {
    "model": model_id,
    "messages": [{"role": "user", "content": "Hello."}],
    "stream": False,
    "max_tokens": 10
}

start_t = time.time()
try:
    req = urllib.request.Request(
        f"{BASE_URL}/v1/chat/completions",
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        print(f"SUCCESS (Took {round(time.time()-start_t, 2)}s)")
        print(json.loads(response.read().decode()))
except Exception as e:
    print(f"FAILURE: {e}")
    
print("\n--- END ---")
