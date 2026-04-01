import shutil
import os
from pathlib import Path
from datetime import datetime

# CONFIG
SOURCE_ROOT = Path("H:/Rabbass_Bridge")
TARGET_ZIP = SOURCE_ROOT / "Rabbass_Federation_Pack_v1.zip"

COMPONENTS = [
    "NEXUS_SOVEREIGN_PRIME",
    "AETHEREIA_PRIME",
    "AAMI_Assistant"
]

def build_federation_pack():
    print(f"Initializing Federation Build Sequence...")
    temp_dir = SOURCE_ROOT / "temp_build"
    if temp_dir.exists(): shutil.rmtree(temp_dir)
    temp_dir.mkdir()

    # 1. Copy Components
    for comp in COMPONENTS:
        src = SOURCE_ROOT / comp
        dst = temp_dir / comp
        if src.exists():
            print(f"  [+] Packaging {comp}...")
            # Ignore cache/git/venvs to keep it clean
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git', 'venv', '.swarm'))
        else:
            print(f"  [!] Missing Component: {comp}")

    # 2. Add Readme
    readme_content = f"""RABBASS FEDERATION - SOVEREIGN PACK
Version: 1.0 (Omega-Alpha)
Build Date: {datetime.now()}
Origin: Jason Rabbass

CONTENTS:
1. NEXUS SOVEREIGN PRIME (The Brain) - Run LAUNCH_SYSTEM.bat
2. AETHEREIA PRIME (The Coordinator) - Run LAUNCH_AETHEREIA.bat
3. AAMI ASSISTANT (The Tool) - Run LAUNCH_AAMI.bat

INSTRUCTIONS:
1. Extract 'Rabbass_Federation_Pack_v1.zip' to H:/Rabbass_Bridge (or any drive).
2. Install Python 3.10+ if not installed.
3. Run Nexus First. Then Aethereia. Then AAMI.
"""
    with open(temp_dir / "README_FEDERATION.txt", 'w') as f:
        f.write(readme_content)

    # 3. Zip It
    print(f"  [+] Compressing to {TARGET_ZIP}...")
    shutil.make_archive(str(TARGET_ZIP).replace('.zip',''), 'zip', temp_dir)
    
    # Cleanup
    shutil.rmtree(temp_dir)
    print(f"FEDERATION PACK READY: {TARGET_ZIP}")

if __name__ == "__main__":
    build_federation_pack()
