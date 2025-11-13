# Agent Team Chat (Enhanced MCP Server)

This repository hosts a production-ready Model Context Protocol (MCP) server and optional web UI for multi‑agent team chat. It includes signed webhooks, per‑agent rate limiting, presence and floor control, project digests, and a DocStation subsystem backed by SQLite FTS5.

The core package lives in `agent-team-chat-enhanced/` with a CLI entry point, examples, tests, and a lightweight frontend.

## Highlights
- Team chat between humans and agents (images by path or base64)
- HMAC‑SHA256 signed webhooks with async delivery + retries
- Token‑bucket rate limiting per agent per project
- Presence/status and optional floor control
- Project digests from recent messages
- DocStation: register text/URL, chunking, FTS5 search, chunk retrieval, versions
- MCP‑friendly, stateless tool design and consistent JSON error shapes

## Requirements
- Python 3.11+ (required for modern async and SQLite FTS5)

## Quick Start
1) Create and activate a virtual environment (optional but recommended)
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2) Install the package in development mode
```bash
cd agent-team-chat-enhanced
pip install -e .
```

3) Verify the CLI and run a demo
```bash
agent-team-chat --help         # CLI should display
python examples/demo_multi_agent.py
```

4) (Optional) Configure via environment
```bash
cp .env.example .env
# Edit ATC_DB_PATH, ATC_IMAGE_DIR, rate limits, etc.
```

## MCP Client Config
Add this to your MCP client configuration:
```json
{
  "mcpServers": {
    "agent-team-chat": {
      "command": "agent-team-chat",
      "args": []
    }
  }
}
```

## Web Frontend (Optional)
There is a small web frontend and a Flask bridge you can use for a human UI.

```bash
cd agent-team-chat-enhanced/frontend
python api-bridge.py   # Serves UI and bridges to the MCP server
# Open http://localhost:5001
```

See `agent-team-chat-enhanced/frontend/README.md` for features, endpoints, and deployment notes.

## Repository Structure
- `agent-team-chat-enhanced/` – Core package, CLI, examples, frontend
  - `src/agent_team_chat/` – Server, tools, DB, rate limiter, utils, frontend assets
  - `examples/` – End‑to‑end demos (multi‑agent, webhooks, documentation)
  - `tests/` – Unit tests; run with `python -m unittest discover -s tests -v`
  - `frontend/` – Optional web UI + Flask bridge
  - `README.md` – Detailed package documentation
  - `INSTALL.md`, `PUBLISHING.md` – Additional guides

## Security Notes (Summary)
- File uploads sanitized; PNG/JPEG/GIF/WEBP only; 8MB cap (configurable)
- Webhooks: `X-ATC-Timestamp` and `X-ATC-Signature` (HMAC‑SHA256 over `"{timestamp}." + body`)
- FTS5 availability is checked at startup
- Per‑agent‑per‑project rate limits; polite `retry_after` guidance

## Development
- Format/lint/test as needed; see `pyproject.toml` for dev dependencies
- Run examples from the `agent-team-chat-enhanced` directory

## More Documentation
- Core README: `agent-team-chat-enhanced/README.md`
- Examples guide: `agent-team-chat-enhanced/examples/README.md`
- Frontend guide: `agent-team-chat-enhanced/frontend/README.md`
- Install guide: `agent-team-chat-enhanced/INSTALL.md`
- Publishing guide: `agent-team-chat-enhanced/PUBLISHING.md`

