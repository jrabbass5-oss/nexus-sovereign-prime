"""
Purge bad speech neurons from all agent speech databases.
Removes neurons containing Broca template phrases, Wikipedia content,
and session buffer echoes that caused the feedback loop.
"""
import sqlite3, os, glob

MESH_DIR = r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\MESH_MEMORY'

BAD_PATTERNS = [
    'oh, picking up from before',
    'going deeper on this',
    "what i've discovered is",
    "what i've found is that",
    'to make it better:',
    "here's how it works:",
    'this is fascinating to analyze',
    'let me explore this with you',
    "there's always more to explore",
    'building on our conversation',
    'as we were discussing',
    '[thought:',
    'user: ',
    '| agent:',
    'archived from the original',
    'callable is passed',
    'lists are mutable',
    'collate_reverse',
    'is passed two string',
    'string1 , string2',
    'def collate',
    'return an integer',
    'going deeper on',
    'adding to the picture',
    'and critically,',
    'one more piece:',
    'also worth noting:',
    'tying it together:',
    'on a related note,',
    "there's another dimension:",
    'let me walk you through this',
]

total_deleted = 0
speech_dbs = glob.glob(os.path.join(MESH_DIR, '*_speech.db'))
print(f'Found {len(speech_dbs)} speech databases')

for db_path in speech_dbs:
    agent = os.path.basename(db_path).replace('_speech.db', '')
    try:
        conn = sqlite3.connect(db_path)
        deleted = 0
        for pattern in BAD_PATTERNS:
            cur = conn.execute(
                'DELETE FROM speech_neurons WHERE LOWER(directive) LIKE ?',
                (f'%{pattern}%',)
            )
            deleted += cur.rowcount
        conn.commit()
        try:
            remaining = conn.execute('SELECT COUNT(*) FROM speech_neurons').fetchone()[0]
        except Exception:
            remaining = '?'
        conn.close()
        print(f'  {agent}: removed {deleted} bad neurons, {remaining} remain')
        total_deleted += deleted
    except Exception as e:
        print(f'  {agent}: No speech_neurons table or error: {e}')

print(f'\nTotal bad neurons purged: {total_deleted}')
print('Speech databases are clean. Restart SOVEREIGN_IDE_SERVER.py to apply.')
