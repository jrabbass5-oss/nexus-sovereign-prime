import os
import zlib
import pickle
import json

files_to_convert = [
    r'C:\NEXUS_REPOSITORY\consolidated_memory.compressed',
    r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\MESH_MEMORY\consolidated_memory.compressed'
]

for fp in files_to_convert:
    if os.path.exists(fp):
        with open(fp, 'rb') as f:
            data = f.read()
        try:
            decomp = zlib.decompress(data)
            try:
                # Check if it's already json
                json.loads(decomp.decode('utf-8'))
                print(f"Already JSON: {fp}")
                continue
            except:
                pass
            obj = pickle.loads(decomp)
            new_data = zlib.compress(json.dumps(obj).encode('utf-8'))
            with open(fp, 'wb') as f:
                f.write(new_data)
            print(f"Successfully converted {fp} to JSON format.")
        except Exception as e:
            print(f"Error processing {fp}: {e}")
