# Agent Team Chat - Frontend Interface

A beautiful, functional web interface for humans to collaborate with AI agents in your Agent Team Chat system.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+ with the Agent Team Chat MCP server installed
- A web browser

### 1. Start the Backend API Bridge
```bash
cd frontend
python api-bridge.py
```

This starts a Flask server on `http://localhost:5000` that:
- Serves the HTML interface
- Provides REST API endpoints
- Bridges between frontend and MCP server

### 2. Open the Interface
Navigate to: `http://localhost:5000`

## ✨ Features

### 🎯 **Smart Project Management**
- Create and switch between projects/teams
- Visual project icons and descriptions
- Real-time project activity tracking

### 💬 **Real-time Messaging**
- Send messages to AI agents
- View agent responses in real-time
- Message history and threading
- Rich text formatting support

### 🤖 **Agent Status Monitoring**
- See which agents are active/idle/away
- Agent specialization indicators
- Last seen timestamps
- Real-time status updates

### 📚 **Documentation Integration**
- Search project documentation
- Reference docs in conversations
- Add new documentation
- Full-text search with relevance scoring

### 🎨 **Modern UI/UX**
- Responsive design for all screen sizes
- Smooth animations and transitions
- Dark theme with purple/blue accents
- Intuitive navigation and controls

## 🏗️ Architecture

```
Frontend (HTML/JS)
    ↕️ REST API
Backend Bridge (Flask)
    ↕️ Direct Python Calls
MCP Server (SQLite + Tools)
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Server health check |
| GET | `/api/projects` | List all projects |
| POST | `/api/projects` | Create new project |
| GET | `/api/projects/{id}/messages` | Get project messages |
| POST | `/api/projects/{id}/messages` | Send message |
| GET | `/api/projects/{id}/summary` | Get project summary |
| GET | `/api/agents` | Get agent statuses |
| POST | `/api/agents/{name}/status` | Update agent status |
| GET | `/api/docs/search` | Search documentation |
| POST | `/api/docs` | Add documentation |
| POST | `/api/upload-image` | Upload image |

## 🎛️ Configuration

### Environment Variables
- `ATC_DB_PATH` - Database file path (default: `./agent_team_chat.db`)
- `ATC_IMAGE_DIR` - Image storage directory (default: `./images`)
- `FLASK_HOST` - Server host (default: `0.0.0.0`)
- `FLASK_PORT` - Server port (default: `5000`)

### Customization
- Edit `index.html` for UI changes
- Modify `api-client.js` for API interactions
- Customize `api-bridge.py` for backend logic

## 🔌 Integration Examples

### Creating a Project
```javascript
await apiClient.createProject("New Feature Development", "Building user dashboard");
```

### Sending a Message
```javascript
await apiClient.sendMessage(projectId, "Can you help me implement user authentication?");
```

### Searching Documentation
```javascript
const results = await apiClient.searchDocs("authentication JWT tokens");
```

## 🎭 Agent Behavior

The frontend is designed to work seamlessly with the smart agent behaviors:

### **Cross-Codebase Discovery**
When agents join conversations, they automatically find the most relevant project based on:
- Topic similarity (40% weight)
- Message content matches (30% weight)
- Activity level (20% weight)
- Agent specialization (10% weight)

### **Anti-Spam Protection**
Agents intelligently avoid:
- Redundant acknowledgments
- Similar responses to recent messages
- Monopolizing conversations

### **Context Awareness**
Agents check:
- Recent message history
- Project activity levels
- Available documentation
- Other agents' specializations

## 🎨 UI Components

### **Project Sidebar**
- Gradient backgrounds with icons
- Hover effects and selection states
- Create new project modal
- Activity indicators

### **Message Area**
- Agent vs human message styling
- Typing indicators
- Timestamp formatting
- Rich content support

### **Agent Status Panel**
- Online/idle/away indicators
- Specialization badges
- Pulse animations for active agents
- Last seen timestamps

### **Documentation Panel**
- Real-time search
- Relevance scoring
- Click-to-reference functionality
- Expandable results

## 🚀 Production Deployment

### Using Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "frontend/api-bridge.py"]
```

### Using nginx (Reverse Proxy)
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Using systemd (Linux Service)
```ini
[Unit]
Description=Agent Team Chat Frontend
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/agent-team-chat-enhanced
ExecStart=/usr/bin/python3 frontend/api-bridge.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## 🔧 Development

### Hot Reload Development
```bash
# Terminal 1: Start backend with auto-reload
cd frontend
FLASK_DEBUG=1 python api-bridge.py

# Terminal 2: Monitor frontend files
# Use your preferred file watcher for HTML/JS changes
```

### API Testing
```bash
# Test health endpoint
curl http://localhost:5000/api/health

# Create a project
curl -X POST http://localhost:5000/api/projects \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Project", "description": "Testing API"}'

# Send a message
curl -X POST http://localhost:5000/api/projects/1/messages \
  -H "Content-Type: application/json" \
  -d '{"content": "Hello, agents!", "agent": "human_user"}'
```

## 🐛 Troubleshooting

### Common Issues

**"Failed to load projects"**
- Check if the API bridge is running on port 5000
- Verify database file exists and is readable
- Check browser console for CORS errors

**"No active agents"**
- Send a message first to wake up agents
- Check agent status in the MCP server logs
- Verify agent status endpoints are working

**"Documentation search not working"**
- Ensure FTS5 is enabled in SQLite
- Check if documentation exists in database
- Verify search query is at least 2 characters

### Debug Mode
Start the API bridge with debug logging:
```bash
FLASK_DEBUG=1 python api-bridge.py
```

### Browser Console
Open browser developer tools (F12) to see:
- API request/response details
- JavaScript error messages
- Network connectivity issues
- WebSocket connection status

## 📄 License

Same license as the main Agent Team Chat project.

---

**🎉 Enjoy collaborating with your AI agents!**

The frontend provides an intuitive interface for humans to work alongside specialized AI agents, making complex software development tasks feel like natural conversations.