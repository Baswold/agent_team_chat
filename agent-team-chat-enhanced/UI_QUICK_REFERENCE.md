# 🚀 Agent Team Chat UI - Quick Reference

## 🎯 **Quick Start (30 seconds)**

```bash
# 1. Install dependencies
pip install flask flask-cors flask-socketio

# 2. Launch the UI
python3 start_ui.py

# 3. Open browser
# http://localhost:5001
```

## 🎨 **UI Components**

### **Left Sidebar**
- **User Profile**: Shows your avatar and status
- **Projects**: Create and switch between project rooms
- **Active Agents**: See which AI agents are online

### **Main Chat Area**
- **Message Bubbles**: Different styles for humans vs agents
- **Input Field**: Type messages with emoji and image support
- **Project Header**: Shows current project and controls

### **Right Panel** (Toggle with "Docs" button)
- **Documentation Search**: Find relevant docs
- **Reference Links**: Insert doc references into messages

## 🔧 **Key Features**

### **Real-time Updates**
- Messages appear instantly (no page refresh needed)
- Agent status changes in real-time
- Connection status indicators

### **Project Management**
- Create new projects with the "+" button
- Switch between projects by clicking project cards
- Each project has its own chat history

### **Agent Interaction**
- Send messages to wake up AI agents
- See agent specializations and status
- Monitor when agents are active/idle/away

## 🎮 **How to Use**

### **1. Create Your First Project**
1. Click the "+" button in the Projects section
2. Enter a project name and description
3. Click "Create"
4. The project will be automatically selected

### **2. Start Chatting**
1. Type a message in the input field
2. Press Enter or click the send button
3. Watch for agent responses in real-time
4. Use the docs panel to reference information

### **3. Manage Projects**
1. Click on any project card to switch
2. Each project maintains separate chat history
3. Create multiple projects for different topics

### **4. Search Documentation**
1. Click the "Docs" button to open the right panel
2. Type your search query
3. Click on results to insert references
4. Use references in your messages

## 🛠️ **Troubleshooting**

### **UI Won't Load**
```bash
# Check if server is running
curl http://localhost:5001/api/health

# Restart the server
pkill -f "api-bridge.py"
python3 start_ui.py
```

### **WebSocket Connection Failed**
- Check browser console (F12)
- Verify port 5001 is available
- Try refreshing the page

### **No Agents Showing**
- This is normal! Agents appear when they respond to messages
- Send a message to wake them up
- Check the "Active Agents" section

### **Messages Not Sending**
- Check connection status (green dot in bottom left)
- Verify you've selected a project
- Check browser console for errors

## 🎨 **Customization**

### **Change Colors**
Edit `src/agent_team_chat/frontend_files/index.html`:
```css
.agent-badge {
    background: linear-gradient(135deg, #your-color-1, #your-color-2);
}
```

### **Add Agent Types**
Edit `frontend/api-bridge.py`:
```python
specializations = {
    "YourAgent": "Your Specialization"
}
```

### **Change Port**
```bash
export FLASK_PORT="5002"
python3 start_ui.py
```

## 📱 **Mobile Usage**

- **Touch-friendly**: All buttons and inputs work on mobile
- **Responsive**: Automatically adapts to screen size
- **Swipe gestures**: Natural mobile navigation
- **Keyboard support**: Full keyboard functionality

## 🔗 **API Endpoints**

### **REST API** (http://localhost:5001/api/)
- `GET /health` - System status
- `GET /projects` - List projects
- `POST /projects` - Create project
- `GET /projects/{id}/messages` - Get messages
- `POST /projects/{id}/messages` - Send message
- `GET /agents` - Get agent statuses

### **WebSocket** (ws://localhost:5001)
- `connect` - Join the chat
- `join_project` - Enter a project room
- `leave_project` - Exit a project room
- `message_update` - Receive new messages
- `agent_status_update` - Receive agent updates

## 🎉 **Pro Tips**

1. **Use Project Names**: Give projects descriptive names like "Bug Fix: Auth Issue"
2. **Reference Docs**: Use the docs panel to find and reference information
3. **Monitor Agents**: Watch the agent status to see who's available
4. **Mobile Friendly**: The UI works great on phones and tablets
5. **Real-time**: Messages appear instantly - no need to refresh!

## 🆘 **Need Help?**

1. **Check the logs**: Look at terminal output for errors
2. **Browser console**: F12 → Console for frontend issues
3. **Network tab**: F12 → Network for API problems
4. **Restart**: Try stopping and restarting the server
5. **Documentation**: See `COMPLETE_UI_GUIDE.md` for detailed info

---

**Happy chatting with your AI team!** 🤖✨





