from getpass import getpass

import requests

def format_report(data):
    counts = data["counts"]
    lines = ["Totals: " + ", ".join(f"{name} {counts.get(name, 0)}" for name in ("allow", "ask", "deny")), ""]
    for row in data["recent"][:15]:
        lines.append(f"{row['time'][:19]}  {row['agent']:<12} {row['action']:<18} {row['decision']}")
    return "\n".join(lines)

if __name__ == "__main__":
    admin_key = getpass("Paste the admin key: ").strip()
    try:
        reply = requests.get("http://127.0.0.1:8000/decisions", headers={"X-API-Key": admin_key}, timeout=5)
        reply.raise_for_status()
    except requests.RequestException as error:
        raise SystemExit(f"Could not get the report: {error}")
    print(format_report(reply.json()))
