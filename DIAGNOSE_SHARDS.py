"""
SHARD HEALTH DIAGNOSTIC — Identify corrupted neurons from DARKSTAR merge
Scans all neuron shards and classifies each neuron's directive as:
  - HEALTHY: readable text
  - COMPRESSED: zlib-compressed (can be decompressed = recoverable)
  - CORRUPTED: binary garbage (unrecoverable)
  - EMPTY: no directive
"""
import os
import sys
import sqlite3
import zlib
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SHARD_DIR = os.path.join(SCRIPT_DIR, "NEURON_SHARDS")

def is_readable(text):
    """Check if text is human-readable."""
    if not text or len(text) < 3:
        return False
    sample = text[:200]
    clean = sum(1 for c in sample if c.isalnum() or c in ' .,;:!?\'"()-_/\n\r\t[]{}=+<>@#$%&*~`|^:')
    ratio = clean / len(sample) if sample else 0
    if ratio < 0.80:
        return False
    nonascii = sum(1 for c in sample if ord(c) > 127 or (ord(c) < 32 and c not in '\n\r\t'))
    if len(sample) > 0 and nonascii / len(sample) > 0.15:
        return False
    return True

def classify_directive(val):
    """Classify a neuron's directive."""
    if val is None or (isinstance(val, str) and not val.strip()):
        return "EMPTY"
    if isinstance(val, bytes):
        # Try zlib decompress
        try:
            text = zlib.decompress(val).decode('utf-8')
            if is_readable(text):
                return "COMPRESSED_OK"  # Recoverable!
            else:
                return "COMPRESSED_GARBLED"
        except:
            pass
        # Try plain decode
        try:
            text = val.decode('utf-8', errors='replace')
            if is_readable(text):
                return "BYTES_READABLE"
            else:
                return "CORRUPTED"
        except:
            return "CORRUPTED"
    if isinstance(val, str):
        if val.startswith(("b'", 'b"')):
            return "STRINGIFIED_BYTES"
        if is_readable(val):
            return "HEALTHY"
        else:
            return "GARBLED_TEXT"
    return "UNKNOWN"

def scan_shard(shard_path):
    """Scan a single shard and return stats."""
    stats = {
        "HEALTHY": 0, "COMPRESSED_OK": 0, "COMPRESSED_GARBLED": 0,
        "BYTES_READABLE": 0, "CORRUPTED": 0, "STRINGIFIED_BYTES": 0,
        "GARBLED_TEXT": 0, "EMPTY": 0, "UNKNOWN": 0, "total": 0
    }
    try:
        conn = sqlite3.connect(shard_path, timeout=5)
        # Check if neurons table exists
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        table_names = [t[0] for t in tables]
        
        if 'neurons' not in table_names:
            conn.close()
            return stats
        
        # Sample 5000 neurons for speed (each shard has ~1M)
        cursor = conn.execute("SELECT directive FROM neurons LIMIT 5000")
        for (directive,) in cursor:
            classification = classify_directive(directive)
            stats[classification] += 1
            stats["total"] += 1
        
        conn.close()
    except Exception as e:
        print(f"  ERROR scanning {os.path.basename(shard_path)}: {e}")
    return stats

def main():
    if not os.path.exists(SHARD_DIR):
        print(f"SHARD_DIR not found: {SHARD_DIR}")
        return
    
    shards = sorted([f for f in os.listdir(SHARD_DIR) if f.endswith('.db') and 'neuron_shard' in f])
    print(f"\n{'='*70}")
    print(f"  NEURON SHARD HEALTH DIAGNOSTIC")
    print(f"  Shards found: {len(shards)}")
    print(f"  Sampling: 5000 neurons per shard")
    print(f"{'='*70}\n")
    
    totals = {
        "HEALTHY": 0, "COMPRESSED_OK": 0, "COMPRESSED_GARBLED": 0,
        "BYTES_READABLE": 0, "CORRUPTED": 0, "STRINGIFIED_BYTES": 0,
        "GARBLED_TEXT": 0, "EMPTY": 0, "UNKNOWN": 0, "total": 0
    }
    
    damaged_shards = []
    start = time.time()
    
    for i, shard_file in enumerate(shards):
        shard_path = os.path.join(SHARD_DIR, shard_file)
        size_mb = os.path.getsize(shard_path) / (1024 * 1024)
        
        stats = scan_shard(shard_path)
        
        for key in totals:
            totals[key] += stats[key]
        
        healthy = stats["HEALTHY"] + stats["COMPRESSED_OK"] + stats["BYTES_READABLE"]
        damaged = stats["CORRUPTED"] + stats["COMPRESSED_GARBLED"] + stats["STRINGIFIED_BYTES"] + stats["GARBLED_TEXT"]
        
        health_pct = (healthy / stats["total"] * 100) if stats["total"] > 0 else 0
        
        status = "✅" if health_pct > 80 else ("⚠️" if health_pct > 40 else "❌")
        
        if health_pct < 80 and stats["total"] > 0:
            damaged_shards.append((shard_file, health_pct, stats))
        
        print(f"  {status} {shard_file:25s} {size_mb:6.1f} MB | "
              f"H:{stats['HEALTHY']:4d} C:{stats['COMPRESSED_OK']:4d} "
              f"X:{damaged:4d} E:{stats['EMPTY']:4d} | "
              f"{health_pct:5.1f}% healthy")
    
    elapsed = time.time() - start
    
    # Summary
    total_healthy = totals["HEALTHY"] + totals["COMPRESSED_OK"] + totals["BYTES_READABLE"]
    total_damaged = totals["CORRUPTED"] + totals["COMPRESSED_GARBLED"] + totals["STRINGIFIED_BYTES"] + totals["GARBLED_TEXT"]
    total_empty = totals["EMPTY"]
    
    print(f"\n{'='*70}")
    print(f"  SUMMARY (scanned in {elapsed:.1f}s)")
    print(f"{'='*70}")
    print(f"  Total neurons sampled: {totals['total']:,}")
    print(f"  ✅ HEALTHY (readable text):    {totals['HEALTHY']:,}")
    print(f"  ✅ COMPRESSED_OK (recoverable): {totals['COMPRESSED_OK']:,}")
    print(f"  ✅ BYTES_READABLE:              {totals['BYTES_READABLE']:,}")
    print(f"  ❌ CORRUPTED (binary garbage):  {totals['CORRUPTED']:,}")
    print(f"  ❌ COMPRESSED_GARBLED:          {totals['COMPRESSED_GARBLED']:,}")
    print(f"  ❌ STRINGIFIED_BYTES:           {totals['STRINGIFIED_BYTES']:,}")
    print(f"  ❌ GARBLED_TEXT:                {totals['GARBLED_TEXT']:,}")
    print(f"  ⬜ EMPTY:                       {totals['EMPTY']:,}")
    print(f"")
    print(f"  Health rate: {total_healthy}/{totals['total']} = {total_healthy/totals['total']*100:.1f}%" if totals['total'] else "  No neurons found")
    print(f"  Damage rate: {total_damaged}/{totals['total']} = {total_damaged/totals['total']*100:.1f}%" if totals['total'] else "")
    print(f"  Empty rate:  {total_empty}/{totals['total']} = {total_empty/totals['total']*100:.1f}%" if totals['total'] else "")
    
    # Scale to full brain
    if totals['total'] > 0 and len(shards) > 0:
        avg_per_shard = totals['total'] / len(shards)
        scale = 1_000_000 / avg_per_shard if avg_per_shard > 0 else 1  # Each shard ~1M neurons
        est_total = int(totals['total'] * scale)
        est_healthy = int(total_healthy * scale)
        est_damaged = int(total_damaged * scale)
        print(f"\n  ESTIMATED FULL BRAIN ({len(shards)} shards × 1M neurons):")
        print(f"    Total neurons: ~{est_total:,}")
        print(f"    Healthy:       ~{est_healthy:,}")
        print(f"    Damaged:       ~{est_damaged:,}")
    
    if damaged_shards:
        print(f"\n  MOST DAMAGED SHARDS:")
        for shard, pct, s in sorted(damaged_shards, key=lambda x: x[1])[:10]:
            print(f"    ❌ {shard}: {pct:.1f}% healthy")
    
    print(f"\n{'='*70}\n")

    # Also scan memory databases
    print(f"  MEMORY DATABASE HEALTH")
    print(f"  {'='*40}")
    mem_dir = os.path.join(SCRIPT_DIR, "MESH_MEMORY")
    if os.path.exists(mem_dir):
        for mf in sorted(os.listdir(mem_dir)):
            if mf.endswith("_memory.db"):
                mpath = os.path.join(mem_dir, mf)
                try:
                    conn = sqlite3.connect(mpath, timeout=5)
                    total = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
                    
                    # Check content_shrunk column
                    healthy_mem = 0
                    corrupt_mem = 0
                    cursor = conn.execute("SELECT content_shrunk, content FROM memories LIMIT 200")
                    for shrunk, content in cursor:
                        if shrunk:
                            cls = classify_directive(shrunk)
                            if cls in ("COMPRESSED_OK", "HEALTHY", "BYTES_READABLE"):
                                healthy_mem += 1
                            else:
                                corrupt_mem += 1
                        elif content:
                            cls = classify_directive(content)
                            if cls in ("HEALTHY", "BYTES_READABLE"):
                                healthy_mem += 1
                            else:
                                corrupt_mem += 1
                    conn.close()
                    
                    sampled = healthy_mem + corrupt_mem
                    pct = (healthy_mem / sampled * 100) if sampled > 0 else 100
                    status = "✅" if pct > 80 else ("⚠️" if pct > 40 else "❌")
                    agent = mf.replace("_memory.db", "")
                    print(f"    {status} {agent:15s} {total:5d} memories | {pct:.0f}% healthy (sampled {sampled})")
                except Exception as e:
                    print(f"    ❌ {mf}: {e}")
    
    print()

if __name__ == "__main__":
    main()
