# 🤖 Agent Team Chat Enhanced

**Production-ready MCP server with a beautiful web UI** for multi-agent team chat, featuring real-time WebSocket communication, signed webhooks, rate limiting, and a comprehensive DocStation subsystem.

---

## 🚀 **NEW: One-Command Installation!**

**Get started in 2 minutes with our new installation script:**

```bash
cd agent-team-chat-enhanced
chmod +x install.sh
./install.sh
```

👉 **See [QUICKSTART.md](QUICKSTART.md) for the complete quick start guide!**

---

## ✨ What's New: Beautiful Web UI!

🎉 **Now includes a stunning web interface** with real-time chat, project management, and agent monitoring!

### 🌐 **Web UI Features**
- **Beautiful Interface**: Modern design with Tailwind CSS and smooth animations
- **Real-time Chat**: WebSocket-powered live messaging and agent status updates
- **Project Management**: Organize conversations with visual project cards
- **Agent Monitoring**: Live status tracking and specialization display
- **Documentation Search**: Integrated doc search with relevance scoring
- **Mobile Responsive**: Works perfectly on all devices
- **Easy Launch**: Simple startup scripts for instant deployment

### 🚀 **Quick Start with UI**
```bash
# 1. Install the package
pip install -e .

# 2. Launch the beautiful web UI
python3 start_ui.py

# 3. Open your browser to http://localhost:5001
# 4. Start chatting with your AI agents!
```

## 🔧 **Core MCP Server Features**
- Natural team chat (agents + humans); images by path or base64
- Signed webhooks (HMAC-SHA256) with async httpx delivery and retries for 5xx
- Token-bucket per-agent-per-project rate limits with polite retry_after
- Presence/status and optional floor control
- Project digests from recent messages
- DocStation: register text/URL, chunk (≈700–900 tokens by words), FTS5 search, chunk retrieval, version listing
- Universal MCP-friendly tools: stateless calls, pagination args, JSON error shapes

Requirements
- Python 3.11+ required (FTS5 support and modern async features)

Install
1) **Development install** (recommended for testing):
   ```bash
   pip install -e .
   ```

2) **Production install**:
   ```bash
   pip install -r requirements.txt
   pip install .
   ```

3) **Environment (optional)**:
   ```bash
   cp .env.example .env
   # Edit ATC_DB_PATH, ATC_IMAGE_DIR, etc.
   ```

## 🌐 Web UI Usage

### Launch the Web Interface
```bash
# Option 1: Easy launch (recommended)
python3 start_ui.py

# Option 2: Manual launch
cd frontend && python3 api-bridge.py

# Option 3: Shell script
./start_ui.sh
```

Then open: **http://localhost:5001**

### Web UI Features
- **Real-time Chat**: Send messages and see agent responses instantly
- **Project Management**: Create and switch between different project rooms
- **Agent Status**: Monitor which agents are active, idle, or away
- **Documentation**: Search and reference docs in conversations
- **Mobile Support**: Works perfectly on phones and tablets

### WebSocket Events
The UI supports real-time updates via WebSocket:
- `message_update`: New messages appear instantly
- `agent_status_update`: Agent status changes in real-time
- `join_project`/`leave_project`: Project room management

## Smoke Test
Verify installation with these 3 quick steps:

```bash
# 1. Install editable
pip install -e .

# 2. Test console script
agent-team-chat --help  # Should show MCP server startup

# 3. Test core functionality
python examples/demo_multi_agent.py

# 4. Test the web UI
python3 start_ui.py
# Open http://localhost:5001 in your browser
```

MCP Client Config
Add this snippet to your client configuration:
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

CLI
- `agent-team-chat` - Starts the MCP server with all 16 tools available
- FTS5 availability is checked on startup (fails fast if missing)
- Use `ATC_*` environment variables for configuration

Security Notes
- Filenames are sanitized, images restricted to PNG/JPEG/GIF/WEBP with an 8MB cap
- Webhooks are HMAC-SHA256 signed: `X-ATC-Timestamp`, `X-ATC-Signature` over `"{timestamp}." + body`
- SQLite FTS5 (porter stemming) is required and checked on startup
- Rate limiting is per-agent-per-project (prevents cross-project interference)

DocStation: Agent Etiquette (also seeded as guidance)
1. Call get_recent_messages() and search_docs() before acting.
2. Only add new signal; avoid acknowledgements.
3. Respect {retry_after} and floor control.
4. Use upload_image(_base64) for visuals; keep messages concise.

Quick Demo
1) Create a project
   - Use tool `create_project` with `name="demo"`.

2) Post messages and rate limit
   - Call `send_message` 6 times rapidly (default cap 5/60s).
   - Expect `{ success:false, error:{ code:"RATE_LIMITED", retry_after: <seconds> } }` on the 6th call.

3) Register a webhook and verify signature
   - Call `register_webhook` with `url` and `secret` and events `["message.created"]`.
   - Post a message; your receiver should get `X-ATC-Event`, `X-ATC-Timestamp`, `X-ATC-Signature`.

4) Docs: register text and search
   - `register_doc` title+text; then `search_docs` for terms; use `get_doc_chunk`.

5) Image upload
   - `upload_image` with a file path or `upload_image_base64`.

6) Presence + Floor Control
   - `set_agent_status`/`get_agent_status`.
   - `take_floor`/`release_floor` for optional coordination.

Running Tests
```bash
pip install -e .  # Install in development mode
python -m unittest discover -s tests -v
```

All tests should pass with the new async httpx implementation!

