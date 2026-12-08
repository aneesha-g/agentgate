rules = {
    "read_order": "allow",
    "send_email": "ask a human",
    "export_customers": "deny",
}

def check(action):
    return rules.get(action, "deny")

while True:
    action = input("What does the agent want to do? ")
    if action == "quit":
        break
    print("Decision:", check(action))
