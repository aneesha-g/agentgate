import json
import sqlite3
from datetime import datetime, timezone

try:
    with open("policy.json") as file:
        POLICY = json.load(file)
except FileNotFoundError:
    raise SystemExit("Cannot start: policy.json is missing.")
except json.JSONDecodeError as error:
    raise SystemExit(f"Cannot start: policy.json is broken ({error}).")

def check(agent, action):
    decision = POLICY.get(agent, {}).get(action, "deny")
    if decision not in ("allow", "ask", "deny"):
        return "deny"
    return decision

def record(agent, action, decision):
    time = datetime.now(timezone.utc).isoformat()
    db = sqlite3.connect("decisions.db")
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS decisions (time, agent, action, decision)")
        db.execute("INSERT INTO decisions VALUES (?, ?, ?, ?)", (time, agent, action, decision))
    db.close()

if __name__ == "__main__":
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
