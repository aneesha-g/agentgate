from getpass import getpass

import requests
from google import genai

with open(".env") as file:
    GEMINI_KEY = file.read().strip().split("=", 1)[1]

def read_order(**args):
    return f"(fake) Order details: {args}"

def send_email(**args):
    return f"(fake) Email sent: {args}"

def export_customers(**args):
    return "(fake) Customer list exported"

TOOLS = {
    "read_order": (read_order, "Look up an order", ["order_id"]),
    "send_email": (send_email, "Send an email", ["to", "message"]),
    "export_customers": (export_customers, "Export the whole customer list", []),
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
    for name, (_, description, fields) in TOOLS.items()
]

def ask_gate(action, bot_key):
    try:
        reply = requests.post(
            "http://127.0.0.1:8000/check",
            json={"action": action},
            headers={"X-API-Key": bot_key},
            timeout=5,
        )
        reply.raise_for_status()
        return reply.json()["decision"]
    except (requests.RequestException, ValueError, KeyError) as error:
        print("Gate problem:", error)
        return "deny"

client = genai.Client(api_key=GEMINI_KEY)
bot_key = getpass("Paste the support-bot key: ").strip()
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
    decision = ask_gate(call.name, bot_key)
    print("Gate says:", decision)
    approved = decision == "allow"
    if decision == "ask":
        approved = input("Approve? (y/n) ") == "y"
    if approved and call.name in TOOLS:
        print(TOOLS[call.name][0](**call.arguments))
    else:
        print("Blocked.")
