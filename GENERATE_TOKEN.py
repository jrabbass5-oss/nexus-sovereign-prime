from FEDERATION_GATEWAY import TokenManager

tm = TokenManager()
token = tm.generate_token("NEXUS_SOVEREIGN_PRIME", "ALPHA_COMMAND", 24)
print(f"FEDERATION_TOKEN={token}")
