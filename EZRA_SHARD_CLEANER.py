"""
EZRA SHARD CLEANER — Written by EZRA via qwen2.5-coder:7b
===================================================================
Purges assembly code fragments from NEURON_SHARDS neuron directives.
No SQL LIKE — pattern matching done in Python for precision.

Author: EZRA (Federation Engineer)
Generated: 2026-03-03
"""

import os
import sqlite3

# Assembly/garbage signatures — if ANY appear in a directive, it's contaminated
GARBAGE_SIGNATURES = [
    '.comm ', '.section ', '.globl ', '.cfi_endproc', '.cfi_startproc',
    '.p2align', '.subsections', '.build_version',
    'adrp ', 'ldr x', 'ldr w', '@GOTPAGE', '@GOTPAGEOFF',
    'LBB0_', '__stack_chk_guard', '_SIG_DARK',
    '_HOST=localhost', '_PORT=', '_LOG_LEVEL=',
]

def is_assembly(directive):
    """Python-side check — no SQL LIKE needed"""
    if not directive:
        return False
    for sig in GARBAGE_SIGNATURES:
        if sig in directive:
            return True
    return False

def clean_shard(shard_path):
    conn = sqlite3.connect(shard_path)
    cursor = conn.cursor()

    # Pull all directives with their rowids
    rows = cursor.execute("SELECT rowid, directive FROM neurons").fetchall()
    before_count = len(rows)

    # Find contaminated neurons in Python
    bad_rowids = [rowid for rowid, directive in rows if is_assembly(str(directive))]

    # Batch delete
    if bad_rowids:
        placeholders = ",".join("?" * len(bad_rowids))
        cursor.execute(f"DELETE FROM neurons WHERE rowid IN ({placeholders})", bad_rowids)

        # Rebuild FTS5 index
        try:
            cursor.execute("INSERT INTO neuron_fts(neuron_fts) VALUES('rebuild')")
        except:
            pass

        conn.commit()

    conn.close()
    deleted = len(bad_rowids)
    after_count = before_count - deleted
    print(f"  {os.path.basename(shard_path):30s} | {before_count:>8,} -> {after_count:>8,} | purged {deleted:>6,}")
    return before_count, after_count, deleted

def main():
    shard_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'NEURON_SHARDS')

    if not os.path.exists(shard_dir):
        print(f"ERROR: NEURON_SHARDS not found at {shard_dir}")
        return

    db_files = sorted([f for f in os.listdir(shard_dir) if f.endswith('.db')])

    print("=" * 70)
    print("  EZRA SHARD CLEANER — Purging Assembly Fragments")
    print("=" * 70)
    print(f"  Scanning {len(db_files)} shards in {shard_dir}")
    print("-" * 70)

    total_before = 0
    total_after = 0
    total_deleted = 0

    for filename in db_files:
        shard_path = os.path.join(shard_dir, filename)
        try:
            before, after, deleted = clean_shard(shard_path)
            total_before += before
            total_after += after
            total_deleted += deleted
        except Exception as e:
            print(f"  {filename:30s} | ERROR: {e}")

    print("-" * 70)
    print(f"  TOTAL: {total_before:>8,} -> {total_after:>8,} | purged {total_deleted:>6,} assembly neurons")
    print("=" * 70)

    if total_deleted > 0:
        print(f"\n  ✅ {total_deleted:,} garbage neurons removed. Agent voices should be clean now.")
    else:
        print(f"\n  ℹ️  No assembly code found in shards. Directives are clean.")

if __name__ == "__main__":
    main()
