
import os
import zlib
import json
import logging
from pathlib import Path
from datetime import datetime

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [EZRA_SHRINK] - %(message)s')
logger = logging.getLogger("EZRA_SHRINK")

class EzraFileShrink:
    """
    EZRA FILE SHRINK TECHNOLOGY (Restored)
    ======================================
    Advanced Compression for Sovereign Memory (Long-Term RAM).
    Uses ZLIB + JSON serialization to achieve ~10x reduction for conversation logs.
    """
    
    def __init__(self, storage_dir=None):
        self.storage_dir = Path(storage_dir) if storage_dir else Path("H:/Rabbass_Bridge/NEXUS_SOVEREIGN_PRIME/MEMORY_ARCHIVE")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
    def compress_memory(self, conversation_history, filename="nexus_memory.swarm"):
        """Compresses a list/dict of conversation history into a shrunken .swarm file"""
        try:
            target_file = self.storage_dir / filename
            
            # 1. Serialize (JSON)
            raw_data = json.dumps(conversation_history).encode('utf-8')
            
            # 2. Compress (Zlib Level 9 - Max)
            compressed_data = zlib.compress(raw_data, level=9)
            
            # 3. Write
            with open(target_file, 'wb') as f:
                f.write(compressed_data)
                
            # Stats
            original_size = len(raw_data)
            shrunken_size = len(compressed_data)
            saving = (1 - (shrunken_size / original_size)) * 100
            
            logger.info(f"Memory Compressed: {filename}")
            logger.info(f"Original: {original_size} bytes -> Shrunken: {shrunken_size} bytes ({saving:.1f}% Savings)")
            return True, target_file
            
        except Exception as e:
            logger.error(f"Compression Failed: {e}")
            return False, str(e)

    def decompress_memory(self, filepath):
        """Decompresses a .swarm or .compressed file back into Python object"""
        path = Path(filepath)
        if not path.exists():
            return None
            
        try:
            with open(path, 'rb') as f:
                content = f.read()
                
            # Try Decompression
            try:
                data = json.loads(zlib.decompress(content).decode('utf-8'))
            except zlib.error:
                # Fallback for uncompressed data
                data = json.loads(content.decode('utf-8'))
                
            logger.info(f"Memory Decompressed: {path.name}")
            return data
            
        except Exception as e:
            logger.error(f"Decompression Failed: {e}")
            return None

if __name__ == "__main__":
    # Test Routine
    print("Testing Ezra File Shrink...")
    ezra = EzraFileShrink()
    sample_data = [{"role": "user", "content": "Hello world " * 1000}]
    
    success, path = ezra.compress_memory(sample_data, "test_shrink.swarm")
    if success:
        loaded = ezra.decompress_memory(path)
        print(f"Verified Loaded Data Length: {len(loaded)}")
