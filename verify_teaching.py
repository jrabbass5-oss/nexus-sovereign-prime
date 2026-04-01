import sys
sys.path.insert(0, r'C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME')
from SOVEREIGN_NEURAL_MESH import recall_memories

results = recall_memories('NEXUS', 'how should I communicate with you', limit=5)
print('=== NEXUS RECALL: communication ===')
for i, r in enumerate(results):
    imp = r[2] if len(r) > 2 else '?'
    print('  [' + str(i+1) + '] imp=' + str(imp) + ': ' + str(r[0])[:120])

print()
results2 = recall_memories('NEXUS', 'connect two computers systems', limit=5)
print('=== NEXUS RECALL: connect systems ===')
for i, r in enumerate(results2):
    imp = r[2] if len(r) > 2 else '?'
    print('  [' + str(i+1) + '] imp=' + str(imp) + ': ' + str(r[0])[:120])
