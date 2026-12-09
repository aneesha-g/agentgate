import gate

def test_allowed_action():
    assert gate.check("support-bot", "read_order") == "allow"

def test_forbidden_action():
    assert gate.check("support-bot", "export_customers") == "deny"

def test_unknown_agent_is_denied():
    assert gate.check("hacker-bot", "read_order") == "deny"

def test_unknown_action_is_denied():
    assert gate.check("support-bot", "delete_everything") == "deny"

def test_typo_in_policy_is_denied(monkeypatch):
    monkeypatch.setattr(gate, "POLICY", {"support-bot": {"read_order": "alow"}})
    assert gate.check("support-bot", "read_order") == "deny"
