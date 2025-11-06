# 📦 Installation Guide - Agent Team Chat Enhanced

## 🚀 Quick Install (Recommended)

### From Source (Current Directory)
```bash
# Install in development mode (editable)
pip install -e .

# Or install normally
pip install .
```

### From PyPI (Future)
```bash
# Once published to PyPI
pip install agent-team-chat-enhanced
```

## 🎯 Available Commands After Installation

Once installed, you'll have these commands available:

### 1. **MCP Server** (Backend)
```bash
agent-team-chat
```
Starts the MCP server for Claude/other MCP clients.

### 2. **Web Frontend** (Human Interface)
```bash
agent-team-chat-web
```
Starts the web interface at `http://localhost:5000`

## 📋 Requirements

- **Python 3.11+** (3.12 recommended)
- **SQLite with FTS5 support** (usually included)

## 🔧 Installation Options

### Option 1: User Installation
```bash
pip install --user .
```
Installs for current user only.

### Option 2: Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv agent-chat-env

# Activate it
source agent-chat-env/bin/activate  # Linux/Mac
# or
agent-chat-env\Scripts\activate     # Windows

# Install
pip install .
```

### Option 3: Development Installation
```bash
# Install in editable mode for development
pip install -e ".[dev]"

# This includes development dependencies:
# pytest, black, isort, mypy
```

## 🌐 Usage After Installation

### 1. Start the MCP Server
```bash
# Basic usage
agent-team-chat

# With custom database
ATC_DB_PATH=/path/to/custom.db agent-team-chat

# With environment variables
export ATC_DB_PATH="/home/user/projects/chat.db"
export ATC_IMAGE_DIR="/home/user/images"
export ATC_RATE_LIMIT_CAPACITY=10
agent-team-chat
```

### 2. Start the Web Frontend
```bash
# Basic usage (starts on http://localhost:5000)
agent-team-chat-web

# Custom host/port
FLASK_HOST=0.0.0.0 FLASK_PORT=8080 agent-team-chat-web

# With custom database
ATC_DB_PATH=/path/to/custom.db agent-team-chat-web
```

### 3. Use with Claude Desktop

Add to your MCP client configuration:

```json
{
  "mcpServers": {
    "agent-team-chat": {
      "command": "agent-team-chat",
      "args": [],
      "env": {
        "ATC_DB_PATH": "/path/to/your/chat.db"
      }
    }
  }
}
```

## 🔍 Verify Installation

```bash
# Check if commands are available
which agent-team-chat
which agent-team-chat-web

# Test MCP server
agent-team-chat --help

# Test web frontend
agent-team-chat-web &
curl http://localhost:5000/api/health
```

## 🐍 Python API Usage

After installation, you can also use it as a Python library:

```python
from agent_team_chat.database import Database
from agent_team_chat.tools import ToolContext, create_project, send_message

# Initialize
db = Database("./my_chat.db")
ctx = ToolContext(db=db, image_dir="./images")

# Create project
result = create_project(ctx, name="My Project", description="Test project")
project_id = result["project_id"]

# Send message
send_message(ctx,
    project_id=project_id,
    agent="human_user",
    role="user",
    content="Hello, AI agents!"
)
```

## 🏭 Production Deployment

### Using systemd (Linux)

1. **Create service file** `/etc/systemd/system/agent-team-chat-web.service`:
```ini
[Unit]
Description=Agent Team Chat Web Frontend
After=network.target

[Service]
Type=simple
User=agent-chat
Group=agent-chat
WorkingDirectory=/opt/agent-team-chat
Environment=ATC_DB_PATH=/var/lib/agent-team-chat/chat.db
Environment=ATC_IMAGE_DIR=/var/lib/agent-team-chat/images
Environment=FLASK_HOST=127.0.0.1
Environment=FLASK_PORT=5000
ExecStart=/opt/agent-team-chat/venv/bin/agent-team-chat-web
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

2. **Enable and start**:
```bash
sudo systemctl enable agent-team-chat-web
sudo systemctl start agent-team-chat-web
```

### Using Docker

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY . .

RUN pip install .

EXPOSE 5000

# Set default environment
ENV ATC_DB_PATH=/data/chat.db
ENV ATC_IMAGE_DIR=/data/images
ENV FLASK_HOST=0.0.0.0

# Create data directory
RUN mkdir -p /data

CMD ["agent-team-chat-web"]
```

Build and run:
```bash
docker build -t agent-team-chat .
docker run -p 5000:5000 -v ./data:/data agent-team-chat
```

### Using nginx (Reverse Proxy)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 🎛️ Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ATC_DB_PATH` | `./agent_team_chat.db` | SQLite database file path |
| `ATC_IMAGE_DIR` | `./images` | Image storage directory |
| `ATC_RATE_LIMIT_CAPACITY` | `5` | Rate limit bucket size |
| `ATC_RATE_LIMIT_INTERVAL` | `60` | Rate limit refill interval (seconds) |
| `ATC_LOG_JSON` | `False` | Enable JSON logging |
| `FLASK_HOST` | `0.0.0.0` | Web frontend host |
| `FLASK_PORT` | `5000` | Web frontend port |
| `FLASK_DEBUG` | `False` | Enable Flask debug mode |

## ❌ Troubleshooting

### Common Issues

**Command not found after installation:**
```bash
# Check if pip installed to user directory
ls ~/.local/bin/agent-team-chat*

# Add to PATH if needed
export PATH="$HOME/.local/bin:$PATH"
```

**Permission denied on Linux:**
```bash
# Make sure the scripts are executable
chmod +x ~/.local/bin/agent-team-chat*
```

**SQLite FTS5 not available:**
```bash
# Test FTS5 support
python -c "import sqlite3; sqlite3.connect(':memory:').execute('CREATE VIRTUAL TABLE test USING fts5(content)')"

# If it fails, you may need to reinstall Python with SQLite FTS5 support
```

**Port already in use:**
```bash
# Check what's using port 5000
lsof -i :5000

# Use different port
FLASK_PORT=8080 agent-team-chat-web
```

### Getting Help

1. **Check logs**: Both commands support verbose output
2. **Verify database**: Check if database file exists and is writable
3. **Test API**: Use `curl http://localhost:5000/api/health`
4. **Check dependencies**: Run `pip check` after installation

## 🔄 Upgrading

```bash
# Upgrade to latest version
pip install --upgrade .

# Or from PyPI (future)
pip install --upgrade agent-team-chat-enhanced
```

## 🗑️ Uninstalling

```bash
pip uninstall agent-team-chat-enhanced
```

---

**🎉 You're ready to collaborate with AI agents!**

Start with `agent-team-chat-web` to open the beautiful web interface, or use `agent-team-chat` to integrate with Claude Desktop and other MCP clients.