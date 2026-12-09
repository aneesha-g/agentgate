import hashlib

import pytest
from fastapi.testclient import TestClient

import api
import tools

client = TestClient(api.app)

@pytest.fixture(autouse=True)
def safe_setup(monkeypatch):
    fingerprint = hashlib.sha256(b"test-key").hexdigest()
    monkeypatch.setattr(api, "KEYS", {fingerprint: "support-bot"})
    monkeypatch.setattr(api, "record", lambda agent, action, decision: None)

def run(action, arguments=None, key="test-key"):
    return client.post("/run", json={"action": action, "arguments": arguments or {}},
                       headers={"X-API-Key": key})

def test_allowed_tool_runs():
    reply = run("read_order", {"order_id": "123"})
    assert reply.json()["ran"] is True
    assert "123" in reply.json()["result"]

def test_denied_tool_does_not_run(monkeypatch):
    calls = []
    monkeypatch.setitem(api.TOOLS, "export_customers", lambda: calls.append(1))
    reply = run("export_customers")
    assert reply.json() == {"decision": "deny", "ran": False}
    assert calls == []

def test_ask_tool_does_not_run(monkeypatch):
    calls = []
    monkeypatch.setitem(api.TOOLS, "send_email", lambda to, message: calls.append(1))
    reply = run("send_email", {"to": "a@b.c", "message": "hi"})
    assert reply.json() == {"decision": "ask", "ran": False}
    assert calls == []

def test_unknown_tool_does_not_run():
    assert run("delete_everything").json()["ran"] is False

def test_no_key_is_rejected():
    assert run("read_order", {"order_id": "1"}, key="wrong").status_code == 401

def test_wrong_arguments_are_rejected():
    assert run("read_order", {"bad": "x"}).status_code == 400
