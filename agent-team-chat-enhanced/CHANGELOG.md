# Changelog

All notable changes to Agent Team Chat Enhanced will be documented in this file.

## [2.0.0] - 2025-11-10

### 🎉 Major Improvements

#### Installation & Setup
- **NEW: One-Command Installation Script** (`install.sh`)
  - Automatic Python version checking (requires 3.11+)
  - Virtual environment creation and management
  - Dependency installation
  - Interactive MCP client configuration
  - Supports Claude Desktop (macOS, Windows, Linux), VS Code/Cline, and custom locations
  - Creates quick-start scripts for easy launching
  - Backup of existing configurations

#### Frontend Fixes & Enhancements
- **FIXED: Frontend Disconnection Issues**
  - Corrected port mismatch (changed from 5000 to 5001)
  - Implemented proper WebSocket support using Socket.IO
  - Added automatic reconnection with exponential backoff (up to 5 attempts)
  - Real-time message updates via WebSocket
  - Real-time agent status updates via WebSocket
  - Connection status indicator with visual feedback

- **FIXED: Placeholder Functions**
  - Removed all placeholder/dummy functions
  - Integrated API client properly into HTML
  - All functions now call real backend endpoints
  - Dynamic project and agent population from database
  - Proper error handling with user-friendly messages

- **IMPROVED: User Experience**
  - Better notifications with icons and smooth animations
  - Input placeholder text for better guidance
  - Auto-scroll to bottom on new messages
  - Clearer error messages
  - WebSocket room management for project-specific updates
  - Graceful fallback behavior when disconnected

#### Error Handling & Stability
- **Enhanced Connection Monitoring**
  - Health checks every 30 seconds
  - Faster reconnection attempts (every 10 seconds when disconnected)
  - Clear reconnection status messages
  - Reconnect button when max attempts reached

- **Better Error Messages**
  - User-friendly error notifications
  - Console logging for debugging
  - Detailed error context
  - Graceful degradation

#### Documentation
- **NEW: Quick Start Guide** (`QUICKSTART.md`)
  - 2-minute setup instructions
  - Troubleshooting section
  - Configuration examples
  - "What's New" summary

- **UPDATED: Main README**
  - Prominent quick start link
  - Updated installation instructions
  - Clear feature overview

### 🔧 Technical Changes

#### API Client (`api-client.js`)
- Changed default base URL to `http://localhost:5001/api`
- Added WebSocket connection management
- Implemented exponential backoff reconnection
- Added `joinProjectRoom()` and `leaveProjectRoom()` methods
- Better connection status updates
- Socket.IO integration with CDN fallback

#### Frontend HTML (`index.html`)
- Removed duplicate function definitions
- Moved most logic to `api-client.js`
- Kept only essential utility functions
- Added proper placeholder text
- Improved notification styling
- Better integration with API client

#### Backend (`api-bridge.py`)
- Already had WebSocket support (no changes needed)
- Verified all endpoints working correctly
- Proper CORS configuration
- Socket.IO room management

#### File Structure
- Copied updated frontend files to `src/agent_team_chat/frontend_files/`
- Created quick-start scripts (`start_web.sh`, `start_mcp.sh`)
- Added installation script (`install.sh`)

### 📦 What's Included

#### Scripts
- `install.sh` - One-command installation and configuration
- `start_web.sh` - Quick start for web UI
- `start_mcp.sh` - Quick start for MCP server

#### Documentation
- `QUICKSTART.md` - Fast getting started guide
- `CHANGELOG.md` - This file
- Updated `README.md` with quick start section

### 🐛 Bug Fixes
- Fixed port mismatch between frontend and backend (5000 → 5001)
- Fixed frontend not connecting to WebSocket
- Fixed placeholder functions not calling real API
- Fixed agent list not populating
- Fixed project list not loading from database
- Fixed message sending not persisting to database
- Fixed no reconnection on connection loss

### ⚡ Performance Improvements
- Reduced polling frequency (now using WebSocket for real-time updates)
- More efficient connection monitoring
- Better resource cleanup on disconnect
- Optimized reconnection strategy

### 🔐 Security
- Maintained existing HMAC webhook signatures
- Maintained existing rate limiting
- No security regressions

### 🎨 UI/UX Improvements
- Better visual feedback for connection status
- Smoother notification animations
- Clearer placeholder text
- Better error message presentation
- Improved loading states

## [1.0.0] - Previous Release

### Initial Features
- MCP server with 16+ tools
- Basic web UI
- SQLite database with FTS5
- Rate limiting
- Webhook system
- Documentation system (DocStation)
- Agent coordination
- Project management

---

## Migration Guide

### From 1.0.0 to 2.0.0

If you have an existing installation:

1. **Backup your database and images:**
   ```bash
   cp data.db data.db.backup
   cp -r images images.backup
   ```

2. **Pull the latest changes:**
   ```bash
   git pull origin main
   ```

3. **Re-run the installation script:**
   ```bash
   chmod +x install.sh
   ./install.sh
   ```

4. **Restart your MCP client** (Claude Desktop, VS Code, etc.)

5. **Test the new web UI:**
   ```bash
   ./start_web.sh
   ```

### Breaking Changes
- **Port change**: Web UI now runs on port 5001 (was 5000)
- **Configuration**: MCP configuration now managed by install script
- If you have custom configurations, you may need to update them

### Non-Breaking Changes
- Database schema unchanged (no migration needed)
- All existing tools and APIs remain compatible
- Existing data is preserved

---

## Coming Soon

### Planned Features
- Dark mode toggle
- Message threading
- User reactions to messages
- Floor control UI
- Webhook management panel
- Advanced search filters
- Export conversations
- Multi-user support
- Admin dashboard
- Plugin system

### Planned Improvements
- Performance optimizations
- Better mobile experience
- Enhanced documentation search
- Code syntax highlighting
- Rich text editing
- Emoji picker integration
- File drag & drop

---

**For questions or issues, please visit the project repository.**
