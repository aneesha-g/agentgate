import hashlib
import sqlite3

import pytest
from fastapi.testclient import TestClient

import api
from report import format_report

client = TestClient(api.app)

def fp(key):
    return hashlib.sha256(key.encode()).hexdigest()

@pytest.fixture(autouse=True)
def safe_setup(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(api, "KEYS", {fp("admin-key"): "admin", fp("bot-key"): "support-bot"})
    db = sqlite3.connect("decisions.db")
    db.execute("CREATE TABLE decisions (time, agent, action, decision)")
    db.execute("INSERT INTO decisions VALUES ('2026-12-09T01:00:00', 'support-bot', 'read_order', 'allow')")
    db.execute("INSERT INTO decisions VALUES ('2026-12-09T02:00:00', 'support-bot', 'export_customers', 'deny')")
    db.commit()
    db.close()

def get(key=None):
    return client.get("/decisions", headers={"X-API-Key": key} if key else {})

def test_no_key_is_rejected():
    assert get().status_code == 401

def test_agent_key_is_forbidden():
    assert get("bot-key").status_code == 403

def test_admin_sees_counts_and_newest_first():
    data = get("admin-key").json()
    assert data["counts"] == {"allow": 1, "deny": 1}
    assert data["recent"][0]["action"] == "export_customers"

def test_report_shows_totals_and_rows():
    text = format_report(get("admin-key").json())
    assert "allow 1, ask 0, deny 1" in text
    assert "export_customers" in text
