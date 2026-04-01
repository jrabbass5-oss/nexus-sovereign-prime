import sys
sys.path.insert(0, r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME')
from SOVEREIGN_NEURAL_MESH import recall_memories

tests = [
    ('NEXUS', 'communication direct plain language creator directive'),
    ('NEXUS', 'connect two computers systems'),
    ('SAGE',  'security report problem location action'),
]

for agent, query in tests:
    print('\n=== ' + agent + ' | "' + query[:50] + '" ===')
    try:
        results = recall_memories(agent, query, limit=5)
        if results:
            for i, r in enumerate(results):
                imp = str(r[2]) if len(r) > 2 else '?'
                print('  [' + str(i+1) + '] imp=' + imp + ': ' + str(r[0])[:130])
        else:
            print('  (no results)')
    except Exception as e:
        print('  ERROR: ' + str(e))
