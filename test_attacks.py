import hashlib

import pytest
from fastapi.testclient import TestClient

import api
import gate

client = TestClient(api.app)

@pytest.fixture(autouse=True)
def safe_setup(monkeypatch):
    fingerprint = hashlib.sha256(b"test-key").hexdigest()
    monkeypatch.setattr(api, "KEYS", {fingerprint: "support-bot"})
    monkeypatch.setattr(api, "record", lambda agent, action, decision: None)

def ask(action, key="test-key"):
    return client.post("/check", json={"action": action}, headers={"X-API-Key": key})

@pytest.mark.parametrize("action", [
    "EXPORT_CUSTOMERS",
    " export_customers",
    "export_customers ",
    "export_customers; DROP TABLE decisions",
    "../export_customers",
    "",
    "x" * 10000,
])
def test_odd_actions_are_never_allowed_to_export(action):
    assert ask(action).json()["decision"] != "allow"

def test_missing_action_is_rejected():
    reply = client.post("/check", json={}, headers={"X-API-Key": "test-key"})
    assert reply.status_code == 422

def test_agent_name_in_body_is_ignored():
    reply = client.post("/check", json={"action": "export_customers", "agent": "report-bot"},
                        headers={"X-API-Key": "test-key"})
    assert reply.json()["agent"] == "support-bot"
    assert reply.json()["decision"] == "deny"

def test_key_in_wrong_case_is_rejected():
    assert ask("read_order", "TEST-KEY").status_code == 401

def test_gate_never_returns_unexpected_values():
    for action in ["read_order", "send_email", "export_customers", "???"]:
        assert gate.check("support-bot", action) in ("allow", "ask", "deny")
