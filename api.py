import hashlib
import json
import sqlite3

from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel

from gate import check, record
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from tools import TOOLS

with open("keys.json") as file:
    KEYS = json.load(file)

app = FastAPI()

DECISIONS = Counter("agentgate_decisions", "Gate decisions", ["decision"])

class Request(BaseModel):
    action: str

class RunRequest(BaseModel):
    action: str
    arguments: dict = {}

@app.post("/check")
def check_request(request: Request, x_api_key: str = Header(default="")):
    fingerprint = hashlib.sha256(x_api_key.encode()).hexdigest()
    agent = KEYS.get(fingerprint)
    if agent is None:
        raise HTTPException(status_code=401, detail="Unknown or missing API key")
    decision = check(agent, request.action)
    record(agent, request.action, decision)
    DECISIONS.labels(decision).inc()
    return {"agent": agent, "decision": decision}


@app.post("/run")
def run_request(request: RunRequest, x_api_key: str = Header(default="")):
    fingerprint = hashlib.sha256(x_api_key.encode()).hexdigest()
    agent = KEYS.get(fingerprint)
    if agent is None:
        raise HTTPException(status_code=401, detail="Unknown or missing API key")
    decision = check(agent, request.action)
    record(agent, request.action, decision)
    DECISIONS.labels(decision).inc()
    if decision != "allow" or request.action not in TOOLS:
        return {"decision": decision, "ran": False}
    try:
        result = TOOLS[request.action](**request.arguments)
    except TypeError:
        raise HTTPException(status_code=400, detail="Wrong arguments for this tool")
    return {"decision": decision, "ran": True, "result": result}


@app.get("/decisions")
def list_decisions(x_api_key: str = Header(default="")):
    fingerprint = hashlib.sha256(x_api_key.encode()).hexdigest()
    agent = KEYS.get(fingerprint)
    if agent is None:
        raise HTTPException(status_code=401, detail="Unknown or missing API key")
    if agent != "admin":
        raise HTTPException(status_code=403, detail="Admin key required")
    db = sqlite3.connect("decisions.db")
    db.execute("CREATE TABLE IF NOT EXISTS decisions (time, agent, action, decision)")
    rows = db.execute(
        "SELECT time, agent, action, decision FROM decisions ORDER BY time DESC LIMIT 50"
    ).fetchall()
    counts = dict(db.execute("SELECT decision, COUNT(*) FROM decisions GROUP BY decision").fetchall())
    db.close()
    return {
        "counts": counts,
        "recent": [{"time": r[0], "agent": r[1], "action": r[2], "decision": r[3]} for r in rows],
    }


@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
