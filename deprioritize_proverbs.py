import sqlite3, os, glob

PROVERBS = [
    "rigidity is the enemy",
    "systems that survive are the ones that bend",
    "good architecture isn't about making the right decisions",
    "fire the message, move on",
    "build for the failure case first",
    "happy path takes care of itself",
    "difference between 200ms and 50ms",
    "feels alive and one that feels like",
    "asynchronous communication is how real systems think",
    "same word = same frequency",
    "you build for the failure",
    "publish it, someone depends on it",
    "once you publish",
    "brain doesn't wait for every neuron",
    "decisions that are easy to change",
]

base = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\MESH_MEMORY'
dbs = glob.glob(os.path.join(base, '*.db'))
total_flagged = 0

for db_path in dbs:
    try:
        conn = sqlite3.connect(db_path)
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
        if 'speech_neurons' in tables:
            for p in PROVERBS:
                rows = conn.execute("SELECT rowid, directive FROM speech_neurons WHERE LOWER(directive) LIKE ?", (f'%{p.lower()}%',)).fetchall()
                for rowid, directive in rows:
                    conn.execute("UPDATE speech_neurons SET fire_count = 0, importance = 0.01 WHERE rowid = ?", (rowid,))
                    print(f"FLAGGED in {os.path.basename(db_path)}: {str(directive)[:80]}")
                    total_flagged += 1
            conn.commit()
        conn.close()
    except Exception as e:
        pass

print(f"\nTotal flagged: {total_flagged} neurons deprioritized.")
