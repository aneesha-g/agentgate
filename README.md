# AgentGate

[![tests](https://github.com/aneesha-g/agentgate/actions/workflows/tests.yml/badge.svg)](https://github.com/aneesha-g/agentgate/actions)

A small policy gateway for AI agent tool calls. An agent asks before it acts, and the gate answers allow, ask or deny.

## What works so far

- Separate permissions for each agent, set in `policy.json`
- Deny by default for unknown agents and actions
- API key authentication (only key hashes are stored)
- Every decision recorded in SQLite
- Refuses to start if the policy file is missing or invalid JSON

- A Gemini agent that can only ask: the gate runs the (fake) tools, and only when the policy allows
- 33 automated tests, including attack cases, run on every push by GitHub Actions

## Known limitations

- Human approval for `ask` decisions is not built yet, so those actions simply do not run
- Human approvals are not recorded
- The agent also needs a Gemini API key in a `.env` file: `GEMINI_API_KEY=your_key`

## Run it

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 make_keys.py
uvicorn api:app
```

Save the keys that `make_keys.py` prints. Then, from another terminal:

```
curl -X POST http://127.0.0.1:8000/check \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_KEY" \
  -d '{"action":"read_order"}'
```

## Planned

An approval flow for `ask` decisions, and a test that tries real prompt injection on the AI.

## Running in Docker

Build and run (keys and the decision log stay outside the image):

    docker build -t agentgate .
    docker run --rm -p 8000:8000 \
      -v "$PWD/keys.json:/app/keys.json:ro" \
      -v "$PWD/decisions.db:/app/decisions.db" agentgate

The container runs as a non-root user and has a Docker health check.

## Health and metrics

- `GET /health` returns `{"status": "ok"}` and needs no key.
- `GET /metrics` exposes Prometheus counters, such as `agentgate_decisions_total{decision="deny"}`. It shows counts only, no secrets, but it is open to anyone who can reach the server. In production it would sit behind a private network or a proxy.
