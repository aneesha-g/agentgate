import hashlib
import json
import secrets

hashes = {}
for agent in ["support-bot", "report-bot", "admin"]:
    key = secrets.token_hex(16)
    hashes[hashlib.sha256(key.encode()).hexdigest()] = agent
    print(agent, key)

with open("keys.json", "w") as file:
    json.dump(hashes, file, indent=2)
