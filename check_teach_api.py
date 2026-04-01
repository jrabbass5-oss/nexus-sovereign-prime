import urllib.request, json

# Use the KNOWLEDGE INJECTION endpoint to teach them properly
# This writes to memory as a Creator teaching, not a code change
def inject_teaching(agent, content, importance=0.95):
    payload = json.dumps({
        "agent": agent,
        "content": content,
        "importance": importance,
        "source": "CREATOR_ALPHA_1",
        "keywords": "communication speech style direct plain language"
    }).encode()
    req = urllib.request.Request(
        "http://127.0.0.1:9000/api/teach",
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            result = json.loads(r.read().decode())
            print(f"  {agent}: {result}")
    except Exception as e:
        print(f"  {agent} inject failed: {e}")

# Check what teaching endpoints exist
req = urllib.request.Request("http://127.0.0.1:9000/status")
try:
    with urllib.request.urlopen(req, timeout=5) as r:
        print(r.read().decode()[:500])
except Exception as e:
    print(f"Status check: {e}")
