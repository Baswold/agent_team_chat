# 🚀 Quick Start Guide

Get Agent Team Chat up and running in 2 minutes!

## One-Command Installation

```bash
cd agent-team-chat-enhanced
chmod +x install.sh
./install.sh
```

That's it! The script will:
- ✅ Check your Python version (requires 3.11+)
- ✅ Create a virtual environment
- ✅ Install all dependencies
- ✅ Ask where you want to add the MCP server
- ✅ Automatically configure everything
- ✅ Create quick-start scripts

## Quick Start Options

### Option 1: Web UI (Recommended for beginners)

```bash
./start_web.sh
```

Your browser will open to `http://localhost:5001` with a beautiful interface!

### Option 2: MCP Server (For Claude Desktop, VS Code, etc.)

```bash
./start_mcp.sh
```

Then restart your MCP client (Claude Desktop, VS Code, etc.)

## What You Get

### Web Interface Features
- 🎨 Beautiful, modern UI with Tailwind CSS
- 💬 Real-time chat with AI agents
- 🔄 Auto-reconnection if server drops
- 📊 Project management
- 🤖 Agent status monitoring
- 📚 Documentation search
- 🖼️ Image upload support
- ⚡ WebSocket for instant updates

### MCP Server Features
- 16+ powerful tools for AI agents
- Project and message management
- Agent coordination and floor control
- Webhook event system with HMAC signatures
- Full-text search for messages and docs
- Rate limiting to prevent abuse
- Image upload and management

## Configuration (Optional)

Edit your environment variables in the start scripts:

```bash
export ATC_DB_PATH="./data/data.db"           # Database location
export ATC_IMAGE_DIR="./images"                # Image storage
export ATC_RATE_LIMIT_CAPACITY="10"           # Rate limit tokens
export ATC_RATE_LIMIT_INTERVAL="60"           # Rate limit window (seconds)
```

## Supported MCP Clients

The installation script supports:
1. **Claude Desktop** (macOS, Windows, Linux)
2. **VS Code / Cline**
3. **Custom locations** (provide your own path)

## Troubleshooting

### Connection Issues
- Check the connection indicator in the bottom-left of the web UI
- The frontend will automatically try to reconnect (up to 5 attempts)
- If all retries fail, click the "Reconnect" button

### Port Already in Use
```bash
# Change the port in start_web.sh
# Edit the last line to use a different port:
socketio.run(app, host='0.0.0.0', port=5002, ...)
```

### Python Version Too Old
```bash
# Install Python 3.11+ using your package manager
# Ubuntu/Debian:
sudo apt update && sudo apt install python3.11

# macOS (with Homebrew):
brew install python@3.11
```

### Database Locked
```bash
# Make sure no other instances are running
pkill -f agent_team_chat

# If that doesn't work, remove the lock:
rm data/data.db-wal data/data.db-shm
```

## Next Steps

1. **Create a project** - Click the + button in the sidebar
2. **Send a message** - Type in the message box and press Enter
3. **Try the docs** - Click the "Docs" button to search documentation
4. **Explore tools** - Check out `MCP_TOOLS_REFERENCE.md` for all available tools

## Need Help?

- 📖 Full documentation: `README.md`
- 🔧 Tool reference: `MCP_TOOLS_REFERENCE.md`
- 🎨 UI guide: `UI_QUICK_REFERENCE.md`
- 💻 Installation details: `INSTALL.md`

## What's New in This Version

### ✨ Major Improvements

1. **One-Command Installation**
   - New `install.sh` script handles everything
   - Automatic MCP client configuration
   - No more manual JSON editing!

2. **Fixed Frontend Disconnection**
   - Proper WebSocket support with Socket.IO
   - Automatic reconnection with exponential backoff
   - Real-time message and agent updates

3. **Removed Placeholders**
   - All functions now call real API endpoints
   - Proper integration between HTML and API client
   - Dynamic agent and project population

4. **Better Error Handling**
   - Clear error messages with icons
   - Graceful fallbacks when offline
   - Connection status indicator

5. **Enhanced UI**
   - Smoother animations
   - Better notifications
   - Improved styling and layout
   - Port corrected to 5001

---

**Enjoy using Agent Team Chat! 🎉**
