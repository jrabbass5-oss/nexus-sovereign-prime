import os
import datetime
import json

# CONFIG
SCAN_TARGETS = [
    r"C:\NEXUS_REPOSITORY", # PRIMARY
    r"H:\NEXUS_REPOSITORY", # SECONDARY
    r"H:\Rabbass_Bridge",
    r"C:\NEXUS_WORKSPACE"
]

MEMORY_FILE = r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\MEMORY_ARCHIVE\nexus_sovereign.swarm"

def scan_directory(path):
    structure = []
    if not os.path.exists(path):
        return [f"[MISSING] {path}"]
    
    for root, dirs, files in os.walk(path):
        level = root.replace(path, '').count(os.sep)
        indent = ' ' * 4 * (level)
        sub_path = os.path.basename(root)
        if level == 0: sub_path = path
        
        structure.append(f"{indent}[DIR] {sub_path}/")
        for f in files:
            if f.endswith('.py') or f.endswith('.md') or f.endswith('.txt') or f.endswith('.html'):
                structure.append(f"{indent}    - {f}")
    return structure

def main():
    print("NEXUS MEMORY RE-INDEXING PROTOCOL")
    print("=================================")
    
    full_map = []
    full_map.append(f"SYSTEM INDEX DATE: {datetime.datetime.now().isoformat()}")
    full_map.append("=================================")
    
    for target in SCAN_TARGETS:
        print(f"Scanning: {target}...")
        results = scan_directory(target)
        full_map.extend(results)
        full_map.append("") # Spacer
        
    # Append to Memory File
    try:
        # Check if memory exists
        current_content = ""
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, 'rb') as f:
                current_content = f.read().decode('utf-8', errors='ignore')
        
        # Create new memory block
        new_memory_block = "\n\n[SYSTEM ACTION: RE-INDEX COMPLETE]\n" + "\n".join(full_map[0:500]) # Cap at 500 lines to avoid bloat
        if len(full_map) > 500:
            new_memory_block += "\n...[Index Truncated]..."
            
        final_content = current_content + new_memory_block
        
        with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
            f.write(final_content)
            
        print("✔ SUCCESS: File System Map injected into Sovereign Memory.")
        print(f"✔ Location: {MEMORY_FILE}")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    main()
