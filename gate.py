import json
from datetime import datetime, timezone

with open("policy.json") as file:
    POLICY = json.load(file)

def check(agent, action):
    agent_rules = POLICY.get(agent, {})
    return agent_rules.get(action, "deny")

def record(agent, action, decision):
    entry = {
        "time": datetime.now(timezone.utc).isoformat(),
        "agent": agent,
        "action": action,
        "decision": decision,
    }
    with open("decisions.jsonl", "a") as log:
        log.write(json.dumps(entry) + "\n")

while True:
    parts = input("agent action (or quit): ").split()
    if parts == ["quit"]:
        break
    if len(parts) != 2:
        print("Example: support-bot read_order")
        continue
    agent, action = parts
    decision = check(agent, action)
    record(agent, action, decision)
    print("Decision:", decision)
