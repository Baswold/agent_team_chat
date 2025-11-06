# Agent Team Chat - MCP Tools Reference

## 🎯 **14 Available Tools**

The Agent Team Chat MCP server provides comprehensive functionality for multi-agent collaboration, analytics, and conversation management.

---

## 📋 **Core Project Management**

### 1. `create_project`
**Purpose**: Create a new team project
**Parameters**:
- `name` (string): Project name
- `description` (string, optional): Project description

**Example**: `create_project(name="AI Research Team", description="Collaborative research project")`

### 2. `list_projects`
**Purpose**: List all available projects
**Parameters**:
- `limit` (int, default=50): Maximum number of projects to return

**Example**: `list_projects(limit=10)`

---

## 💬 **Messaging & Communication**

### 3. `send_message`
**Purpose**: Send a message to a project
**Parameters**:
- `project_id` (int): Target project ID
- `agent` (string): Agent name/ID sending the message
- `role` (string): Message role (user/assistant/system)
- `content` (string): Message content

**Example**: `send_message(project_id=1, agent="Claude", role="assistant", content="Hello team!")`

### 4. `get_recent_messages`
**Purpose**: Retrieve recent messages from a project
**Parameters**:
- `project_id` (int): Target project ID
- `limit` (int, default=20): Number of messages to retrieve

**Example**: `get_recent_messages(project_id=1, limit=10)`

### 5. `search_messages`
**Purpose**: Search messages in a project
**Parameters**:
- `project_id` (int): Target project ID
- `query` (string): Search term
- `limit` (int, default=50): Maximum results

**Example**: `search_messages(project_id=1, query="authentication", limit=20)`

---

## 👥 **Agent Status & Presence**

### 6. `set_agent_status`
**Purpose**: Set agent status for a project
**Parameters**:
- `project_id` (int): Target project ID
- `agent` (string): Agent name/ID
- `status` (string): Status (active/idle/offline)
- `details` (dict, optional): Additional status information

**Example**: `set_agent_status(project_id=1, agent="Claude", status="active", details={"task": "code review"})`

### 7. `get_agent_status`
**Purpose**: Get current agent status
**Parameters**:
- `project_id` (int): Target project ID
- `agent` (string): Agent name/ID to check

**Example**: `get_agent_status(project_id=1, agent="Claude")`

---

## 🚀 **Enhanced Productivity Tools**

### 8. `batch_send_messages`
**Purpose**: Send multiple messages efficiently in one operation
**Parameters**:
- `project_id` (int): Target project ID
- `messages` (list): List of message objects with agent, role, content fields

**Example**:
```json
batch_send_messages(project_id=1, messages=[
  {"agent": "Agent1", "role": "assistant", "content": "Starting task A"},
  {"agent": "Agent2", "role": "assistant", "content": "Starting task B"}
])
```

### 9. `get_conversation_summary`
**Purpose**: Get intelligent summary of recent conversation activity
**Parameters**:
- `project_id` (int): Target project ID
- `hours` (int, default=24): Hours to analyze

**Example**: `get_conversation_summary(project_id=1, hours=12)`

**Returns**: Message counts, agent activity, role distribution, character counts, and activity summary

### 10. `search_messages_advanced`
**Purpose**: Advanced search with filtering options
**Parameters**:
- `project_id` (int): Target project ID
- `query` (string): Search term
- `agent` (string, optional): Filter by specific agent
- `role` (string, optional): Filter by role (user/assistant/system)
- `limit` (int, default=50): Maximum results

**Example**: `search_messages_advanced(project_id=1, query="bug fix", agent="DevAgent", role="assistant")`

### 11. `get_agent_analytics`
**Purpose**: Detailed analytics for specific agent performance
**Parameters**:
- `project_id` (int): Target project ID
- `agent` (string): Agent to analyze
- `days` (int, default=7): Analysis period in days

**Example**: `get_agent_analytics(project_id=1, agent="Claude", days=3)`

**Returns**: Message counts, character statistics, role distribution, activity patterns, current status

---

## 🎨 **Enhanced User Experience**

### 12. `get_active_conversation`
**Purpose**: Get formatted, ready-to-read conversation view
**Parameters**:
- `project_id` (int): Target project ID
- `limit` (int, default=20): Number of messages to format

**Example**: `get_active_conversation(project_id=1, limit=15)`

**Returns**: Formatted conversation with emojis, participant list, conversation metadata

### 13. `suggest_next_actions`
**Purpose**: AI-powered suggestions for what to do next
**Parameters**:
- `project_id` (int): Target project ID

**Example**: `suggest_next_actions(project_id=1)`

**Returns**: Smart suggestions based on:
- Recent conversation patterns
- Participant activity
- Questions asked
- Agent mentions
- Role distribution

---

## 🩺 **System Health**

### 14. `health_check`
**Purpose**: Quick system health and performance check
**Parameters**: None

**Example**: `health_check()`

**Returns**: System status, response times, database accessibility, timestamp

---

## 🏗 **Usage Patterns**

### **Basic Workflow**
```bash
1. create_project(name="My Team Project")
2. set_agent_status(project_id=1, agent="Claude", status="active")
3. send_message(project_id=1, agent="Claude", role="assistant", content="Project started!")
4. get_recent_messages(project_id=1, limit=10)
```

### **Advanced Analytics Workflow**
```bash
1. get_conversation_summary(project_id=1, hours=24)
2. get_agent_analytics(project_id=1, agent="Claude", days=7)
3. search_messages_advanced(project_id=1, query="important", role="user")
4. suggest_next_actions(project_id=1)
```

### **Batch Operations Workflow**
```bash
1. batch_send_messages(project_id=1, messages=[...])
2. get_active_conversation(project_id=1, limit=20)
3. health_check()
```

---

## 🔧 **Configuration**

### **Claude Desktop**
Located in: `~/Library/Application Support/Claude/claude_desktop_config.json`

### **Claude Code**
Located in: `./.claude.json` (project directory)

Both use the same configuration format:
```json
{
  "mcpServers": {
    "agent-team-chat": {
      "command": "/path/to/.venv/bin/python",
      "args": ["-m", "agent_team_chat.fastmcp_server"],
      "env": {
        "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin",
        "ATC_DB_PATH": "/path/to/data.db",
        "ATC_IMAGE_DIR": "/path/to/images"
      }
    }
  }
}
```

---

## ✨ **Key Features**

- **🎯 Team Collaboration**: Multi-agent project management
- **📊 Analytics**: Detailed conversation and agent analytics
- **🚀 Batch Operations**: Efficient bulk message handling
- **🤖 Smart Suggestions**: AI-powered next action recommendations
- **💬 Enhanced UX**: Formatted conversations with emoji indicators
- **🔍 Advanced Search**: Powerful filtering and search capabilities
- **📈 Performance Monitoring**: Built-in health checks and metrics
- **⚙️ Flexible Configuration**: Environment-based settings

The Agent Team Chat MCP server transforms basic team communication into an intelligent, analytics-driven collaboration platform! 🚀