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

def count(decision):
    for line in client.get("/metrics").text.splitlines():
        if line.startswith(f'agentgate_decisions_total{{decision="{decision}"}}'):
            return float(line.split()[-1])
    return 0.0

def test_health_needs_no_key():
    assert client.get("/health").json() == {"status": "ok"}

def test_denied_request_is_counted():
    before = count("deny")
    client.post("/check", json={"action": "export_customers"}, headers={"X-API-Key": "test-key"})
    assert count("deny") == before + 1

def test_rejected_key_is_not_counted():
    before = count("deny")
    client.post("/check", json={"action": "export_customers"}, headers={"X-API-Key": "wrong"})
    assert count("deny") == before
