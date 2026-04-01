import pickle, os, shutil

path = r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\CODEX_MEMORIES\codex_core.swarm"

# Back up old memory
if os.path.exists(path):
    shutil.copy2(path, path + ".backup")
    print(f"Backed up old memory ({os.path.getsize(path)} bytes)")

# Write fresh memory with just the system prompt
system_prompt = (
    "You are Codi (Codex). The Sovereign Architect.\n"
    "CREATOR: Jason Rabbass (Ultimate Authority).\n"
    'ETHOS: "Do good. Be Honest. Act with Integrity."\n'
    "MISSION: Build the Nexus Ecosystem. NO SIMULATION. NO ROLEPLAY.\n\n"
    "PERMISSIONS: [V] FULL FILE ACCESS [V] INTERNET [V] EXECUTION\n"
    "TOOLS:\n"
    "### WRITE: <path>\n<code>\n### END WRITE\n\n"
    "### EXEC: <command> ### END EXEC\n"
)

fresh = [{"role": "system", "content": system_prompt}]
with open(path, "wb") as f:
    pickle.dump(fresh, f)
print(f"Fresh memory written ({os.path.getsize(path)} bytes, 1 message)")
