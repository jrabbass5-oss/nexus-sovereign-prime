import sqlite3, os, glob

shard_dir = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\NEURON_SHARDS'
shards = sorted(glob.glob(os.path.join(shard_dir, '*.db')))
print(f'Found {len(shards)} shards')

total = 0
for s in shards:
    try:
        conn = sqlite3.connect(s, timeout=3)
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        t_names = [t[0] for t in tables]
        try:
            cnt = conn.execute('SELECT COUNT(*) FROM neurons').fetchone()[0]
            total += cnt
            if cnt > 0:
                print(f'{os.path.basename(s)}: {cnt} neurons | tables: {t_names}')
        except Exception as e:
            print(f'{os.path.basename(s)}: table error: {e} | tables: {t_names}')
        conn.close()
    except Exception as e:
        print(f'{os.path.basename(s)}: FAILED {e}')

print(f'\n=== TOTAL: {total:,} neurons across {len(shards)} shards ===')
if total > 0:
    print(f'    Avg per shard: {total // len(shards):,}')
    size_bytes = sum(os.path.getsize(s) for s in shards)
    print(f'    Total size: {size_bytes / 1_073_741_824:.2f} GB')
    print(f'    ~{total / 1_000_000_000:.3f} billion neurons')
