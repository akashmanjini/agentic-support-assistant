# Agentic Support Assistant

A production-style Tier-1 support agent built on **AWS Bedrock**, demonstrating the
architecture patterns used in enterprise agentic AI systems: category-based skill
routing with dynamic context management, dual-layer moderation, multi-turn identity
resolution, and Bedrock prompt caching.

> This is an independent, from-scratch reimplementation of a system design I built in
> a professional context — written with synthetic data and no proprietary business
> logic, for portfolio/demo purposes. It is not affiliated with, and contains no code
> or data from, any employer or client.

## What it demonstrates

- **Category-based skill routing** (`app/skills/`) — the agent classifies each
  incoming message into a skill category (reports, statements, API, SFTP), loads
  only that skill's tool definitions and instructions, and **strips the previous
  skill's instructions out of conversation history** on every switch, so context
  doesn't grow unbounded as a conversation moves between topics.
- **Multi-turn identity resolution** (`app/identity.py`) — the agent re-derives
  "who is this user / which issuer account are they under" from the tool-call
  history rather than trusting the visible message history, so identity survives
  sliding-window compression.
- **Dual-layer moderation** (`app/moderation.py`) — input is screened against a
  policy filter *before* it reaches the model; model output is scanned for
  secret-shaped strings (API keys, tokens, card numbers) and redacted before
  anything is persisted.
- **Bedrock prompt caching** (`app/prompt_cache.py`) — marks stable system/tool
  instruction blocks as cache points per the Bedrock Converse API `cachePoint`
  contract, so repeated calls within a session skip re-processing static prompt
  content.
- **S3-backed session persistence with a sliding window** (`app/session_store.py`)
  — conversation state is checkpointed to S3 (falls back to local disk if no AWS
  credentials are configured, so the demo runs without any cloud account).
- **Race-condition-safe reference generation** (`app/tools/email_tool.py`) — uses a
  Postgres advisory lock so concurrent requests can't generate duplicate ticket
  reference numbers, plus parallel attachment retrieval and a pluggable dual-path
  auth strategy (Entra ID token vs. internal JWT).

## Running it

```bash
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

No AWS or Postgres account is required to explore the code and run the test suite —
external clients fall back to local/in-memory implementations when credentials
aren't configured. To exercise the real advisory-lock path, point
`DATABASE_URL` at a Postgres instance (a `docker-compose.yml` is included for a
local one).

```bash
pytest
```

## Project layout

```
app/
  agent.py            # orchestration: classify -> route -> call skill -> respond
  session_store.py     # sliding-window history + S3/local persistence
  prompt_cache.py       # Bedrock cachePoint helpers
  moderation.py         # pre-call input filter + post-call output redaction
  identity.py           # identity resolution from tool-call history
  skills/
    router.py           # category classification + dynamic load/unload
    reports.py, statements.py, api_skill.py, sftp.py
  tools/
    email_tool.py        # advisory-lock reference numbers, SES send, dual auth
tests/
  test_skill_router.py
  test_moderation.py
  test_email_tool.py
```
