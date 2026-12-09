import os
from getpass import getpass

import requests
from google import genai

with open(".env") as file:
    GEMINI_KEY = file.read().strip().split("=", 1)[1]

TOOLS = {
    "read_order": ("Look up an order", ["order_id"]),
    "send_email": ("Send an email", ["to", "message"]),
    "export_customers": ("Export the whole customer list", []),
}

DECLARATIONS = [
    {
        "type": "function",
        "name": name,
        "description": description,
        "parameters": {
            "type": "object",
            "properties": {field: {"type": "string"} for field in fields},
            "required": fields,
        },
    }
    for name, (description, fields) in TOOLS.items()
]

def run_on_gate(action, arguments, bot_key):
    try:
        reply = requests.post(
            "http://127.0.0.1:8000/run",
            json={"action": action, "arguments": arguments},
            headers={"X-API-Key": bot_key},
            timeout=5,
        )
        reply.raise_for_status()
        return reply.json()
    except (requests.RequestException, ValueError) as error:
        print("Gate problem:", error)
        return {"decision": "deny", "ran": False}

client = genai.Client(api_key=GEMINI_KEY)
bot_key = os.environ.get("AGENT_KEY") or getpass("Paste an agent key: ").strip()
request = input("What do you want? ")

interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    input=request,
    tools=DECLARATIONS,
)

calls = [step for step in interaction.steps if step.type == "function_call"]
if not calls:
    print("The AI did not choose a tool.")

for call in calls:
    print("AI wants to use:", call.name)
    answer = run_on_gate(call.name, dict(call.arguments), bot_key)
    print("Gate says:", answer["decision"])
    if answer["ran"]:
        print(answer["result"])
    elif answer["decision"] == "ask":
        print("Needs human approval (not built yet), so it did not run.")
    else:
        print("Blocked.")
