# AI-program

A small [FastAPI](https://fastapi.tiangolo.com/) application that exposes a
dependency-free, rule-based assistant behind a JSON API and a single-page web
UI. It runs fully offline — no API keys or external services required — which
makes it a clean starting point for a Cloud Agent development environment.

## Features

- `POST /api/chat` — send a message, get an intent + reply.
- `GET /api/health` — liveness probe.
- `GET /` — a modern single-page chat UI.

The assistant understands a handful of intents: greetings, `help`, arithmetic
(`calc 2 * (3 + 4)`), `reverse <text>`, `count <text>`, `sentiment <text>`, and
falls back to echoing anything else. Arithmetic is evaluated with a safe AST
walker, so no `eval` is used.

## Requirements

- Python 3.11+

## Local development

Using a virtual environment (recommended for local machines):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

# Run the dev server
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The Cloud Agent environment (see `.cursor/environment.json`) installs into the
user site instead, which needs no `python3-venv` system package:

```bash
python3 -m pip install --user --break-system-packages -r requirements.txt
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Then open http://localhost:8000.

### Quick API check

```bash
curl -s localhost:8000/api/health
curl -s -X POST localhost:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "calc 2 * (3 + 4)"}'
```

## Testing & linting

```bash
.venv/bin/python -m pytest -q     # run the test suite
.venv/bin/python -m ruff check .  # lint
```

## Project layout

```
app/
  __init__.py       # package + version
  main.py           # FastAPI app, routes
  assistant.py      # rule-based assistant (intents, safe calc, sentiment)
  static/index.html # single-page chat UI
tests/
  test_app.py       # API + assistant tests
.cursor/
  environment.json  # Cloud Agent environment (install + dev server)
```
