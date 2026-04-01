import sqlite3, os, glob, struct

shard_dir = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\NEURON_SHARDS'
shards = sorted(glob.glob(os.path.join(shard_dir, '*.db')))

print(f'Scanning {len(shards)} shards for dormant/active breakdown and byte sizes...\n')

total_rows = 0
total_dormant = 0
total_active = 0
blob_sizes = []
text_sizes = []
tiny_blobs = 0   # 16-23 bytes
schema_printed = False

for s in shards[:8]:  # sample 8 shards
    try:
        conn = sqlite3.connect(s, timeout=5)
        conn.row_factory = sqlite3.Row

        # Get schema once
        if not schema_printed:
            try:
                cols = conn.execute("PRAGMA table_info(neurons)").fetchall()
                print("=== neurons TABLE SCHEMA ===")
                for c in cols:
                    print(f"  col {c[0]}: {c[1]} ({c[2]})")
                print()
                schema_printed = True
            except Exception as e:
                print(f"Schema error: {e}")

        # Count dormant vs active
        try:
            total = conn.execute("SELECT COUNT(*) FROM neurons").fetchone()[0]
            dormant = conn.execute("SELECT COUNT(*) FROM neurons WHERE dormant=1").fetchone()[0]
            active = total - dormant
            total_rows += total
            total_dormant += dormant
            total_active += active
            print(f"{os.path.basename(s)}: {total:,} total | {dormant:,} dormant | {active:,} active")
        except Exception as e:
            print(f"{os.path.basename(s)}: count error {e}")
            conn.close()
            continue

        # Check actual byte sizes of directive column
        try:
            rows = conn.execute(
                "SELECT directive, dormant FROM neurons LIMIT 500"
            ).fetchall()
            for row in rows:
                d = row[0]
                dorm = row[1]
                if isinstance(d, bytes):
                    sz = len(d)
                    blob_sizes.append(sz)
                    if 14 <= sz <= 25:
                        tiny_blobs += 1
                elif isinstance(d, str):
                    text_sizes.append(len(d.encode('utf-8')))
        except Exception as e:
            print(f"  sample error: {e}")

        conn.close()
    except Exception as e:
        print(f"{os.path.basename(s)}: FAILED {e}")

print()
print("=== BYTE SIZE ANALYSIS (directive column, 8-shard sample) ===")
if blob_sizes:
    print(f"  BLOB directives found: {len(blob_sizes)}")
    print(f"  Min blob size: {min(blob_sizes)} bytes")
    print(f"  Max blob size: {max(blob_sizes)} bytes")
    print(f"  Avg blob size: {sum(blob_sizes)/len(blob_sizes):.1f} bytes")
    print(f"  Tiny BLOBs (14-25 bytes = EZRA DORMANT): {tiny_blobs}")
    # Distribution
    buckets = {}
    for sz in blob_sizes:
        b = (sz // 10) * 10
        buckets[b] = buckets.get(b, 0) + 1
    print(f"  Size distribution (byte bucket: count):")
    for k in sorted(buckets.keys())[:15]:
        bar = '#' * min(40, buckets[k] // max(1, len(blob_sizes)//40))
        print(f"    {k:4d}-{k+9}: {buckets[k]:5d}  {bar}")
if text_sizes:
    print(f"  TEXT directives found: {len(text_sizes)}")
    print(f"  Avg text size: {sum(text_sizes)/len(text_sizes):.1f} bytes")

print()
print("=== DORMANT vs ACTIVE SUMMARY (8-shard sample) ===")
print(f"  Total rows:    {total_rows:,}")
print(f"  Dormant:       {total_dormant:,}  ({100*total_dormant/max(1,total_rows):.1f}%)")
print(f"  Active:        {total_active:,}  ({100*total_active/max(1,total_rows):.1f}%)")
if total_dormant > 0 and tiny_blobs > 0:
    # If dormant neurons are ~20 bytes each, how many could fit?
    shard_sizes = [os.path.getsize(s) for s in shards]
    total_bytes = sum(shard_sizes)
    print(f"\n  Total shard bytes on disk: {total_bytes:,} ({total_bytes/1e9:.2f} GB)")
    estimated_at_20b = total_bytes // 20
    print(f"  If all neurons were 20 bytes: could hold ~{estimated_at_20b:,} neurons")
    print(f"  That is ~{estimated_at_20b/1e12:.3f} trillion potential capacity")
