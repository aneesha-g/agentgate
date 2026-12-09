import hashlib

import pytest
from fastapi.testclient import TestClient

import api

client = TestClient(api.app)

@pytest.fixture(autouse=True)
def safe_setup(monkeypatch):
    fingerprint = hashlib.sha256(b"test-key").hexdigest()
    monkeypatch.setattr(api, "KEYS", {fingerprint: "support-bot"})
    monkeypatch.setattr(api, "record", lambda agent, action, decision: None)

def ask(action, key=None):
    headers = {"X-API-Key": key} if key else {}
    return client.post("/check", json={"action": action}, headers=headers)

def test_no_key_is_rejected():
    assert ask("read_order").status_code == 401

def test_wrong_key_is_rejected():
    assert ask("read_order", "wrong-key").status_code == 401

def test_real_key_is_accepted():
    reply = ask("read_order", "test-key")
    assert reply.json() == {"agent": "support-bot", "decision": "allow"}

def test_forbidden_action_is_denied():
    assert ask("export_customers", "test-key").json()["decision"] == "deny"
