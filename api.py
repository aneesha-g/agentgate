from fastapi import FastAPI
from pydantic import BaseModel

from gate import check, record

app = FastAPI()

class Request(BaseModel):
    agent: str
    action: str

@app.post("/check")
def check_request(request: Request):
    decision = check(request.agent, request.action)
    record(request.agent, request.action, decision)
    return {"decision": decision}
