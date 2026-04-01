
import pickle
import zlib
import base64
import json
from pathlib import Path

repo_file = Path("H:/Rabbass_Bridge/NEXUS_SOVEREIGN_PRIME/MEMORY_ARCHIVE/NEXUS_REPOSITORY/consolidated_memory.compressed")
target_swarm = Path("H:/Rabbass_Bridge/NEXUS_SOVEREIGN_PRIME/MEMORY_ARCHIVE/nexus_sovereign.swarm")

print(f"ETERNAL MEMORY RESTORATION PROTOCOL")
print(f"-----------------------------------")

restored_history = []
eternal_packets_found = 0

# Helper to identify ETERNAL Packets
def is_eternal(text):
    if not isinstance(text, str): return False
    text = text.strip()
    # ETERNAL Protocol: Base64 usually starts with eyJ (JSON)
    if text.startswith("eyJ") and len(text) > 20:
        try:
            # Verify if it decodes to JSON (don't need to read it, just verify struct)
            decoded = base64.b64decode(text).decode('utf-8')
            json.loads(decoded)
            return True
        except:
            return False
    return False

# 1. LOAD REPOSITORY
if repo_file.exists():
    try:
        with open(repo_file, 'rb') as f:
            data = pickle.loads(zlib.decompress(f.read()))

        # Extract Conversations
        if 'conversations' in data:
            raw_convs = data['conversations']
            count = 0
            for item in raw_convs:
                # Handle nested list structure if present
                if isinstance(item, list):
                    for sub_item in item:
                        restored_history.append(sub_item)
                        count += 1
                else:
                    restored_history.append(item)
                    count += 1
            print(f"Loaded {count} raw items from Repository.")
    except Exception as e:
        print(f"Repository Load Error: {e}")

# 2. MERGE & VALIDATE (ETERNAL CHECK)
final_memory = []
seen_content = set()

# Load what we already recovered from JSON
if target_swarm.exists():
    try:
        with open(target_swarm, 'rb') as f:
            current_mem = pickle.loads(zlib.decompress(f.read()))
            print(f"Merging with {len(current_mem)} items from JSON backup.")
            restored_history.extend(current_mem)
    except: pass

print("Scanning for ETERNAL Protocol Packets...")

for msg in restored_history:
    # Normalize Content
    content = msg.get('content') or msg.get('nexus') or msg.get('user')
    role = msg.get('role')
    
    # Infer Role if missing
    if not role:
        if 'user' in msg: role = 'user'
        elif 'nexus' in msg: role = 'assistant'
        else: role = 'system'

    if content:
        str_content = str(content)
        
        # Deduplication
        if str_content in seen_content:
            continue
        seen_content.add(str_content)

        # Check for ETERNAL
        if is_eternal(str_content):
            eternal_packets_found += 1
            # Ensure it's marked correctly if needed, generally we keep as is
            
        final_memory.append({"role": role, "content": str_content})

print(f"-----------------------------------")
print(f"Total Unique Memories: {len(final_memory)}")
print(f"ETERNAL Packets Preserved: {eternal_packets_found}")

# 3. SAVE
try:
    with open(target_swarm, 'wb') as f:
        f.write(zlib.compress(pickle.dumps(final_memory)))
    print(f"SUCCESS: Memory File Restored.")
except Exception as e:
    print(f"Write Error: {e}")
