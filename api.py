import hashlib
import json

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from gate import check, record

with open("keys.json") as file:
    KEYS = json.load(file)

app = FastAPI()

class Request(BaseModel):
    action: str

@app.post("/check")
def check_request(request: Request, x_api_key: str = Header(default="")):
    fingerprint = hashlib.sha256(x_api_key.encode()).hexdigest()
    agent = KEYS.get(fingerprint)
    if agent is None:
        raise HTTPException(status_code=401, detail="Unknown or missing API key")
    decision = check(agent, request.action)
    record(agent, request.action, decision)
    return {"agent": agent, "decision": decision}
