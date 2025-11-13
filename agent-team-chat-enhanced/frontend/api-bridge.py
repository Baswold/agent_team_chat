#!/usr/bin/env python3
"""
API Bridge for Agent Team Chat Frontend

This Flask server provides REST API endpoints that bridge between
the HTML frontend and the MCP server functionality.
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from typing import Dict, Any, List
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent_team_chat.database import Database
from src.agent_team_chat.tools import (
    ToolContext, create_project, list_projects, send_message,
    get_recent_messages, set_agent_status, get_agent_status,
    search_docs, register_doc, get_project_summary, upload_image_base64
)

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication
socketio = SocketIO(app, cors_allowed_origins="*")  # Enable WebSocket support

# Initialize database and context
DB_PATH = os.environ.get('ATC_DB_PATH', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data.db'))
IMAGE_DIR = os.environ.get('ATC_IMAGE_DIR', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'images'))

db = Database(DB_PATH)
ctx = ToolContext(db=db, image_dir=IMAGE_DIR)

# Ensure images directory exists
os.makedirs(IMAGE_DIR, exist_ok=True)

# WebSocket event handlers
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print(f"Client connected: {request.sid}")
    emit('status', {'message': 'Connected to Agent Team Chat'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f"Client disconnected: {request.sid}")

@socketio.on('join_project')
def handle_join_project(data):
    """Handle client joining a project room"""
    project_id = data.get('project_id')
    if project_id:
        join_room(f'project_{project_id}')
        print(f"Client {request.sid} joined project {project_id}")
        emit('status', {'message': f'Joined project {project_id}'})

@socketio.on('leave_project')
def handle_leave_project(data):
    """Handle client leaving a project room"""
    project_id = data.get('project_id')
    if project_id:
        leave_room(f'project_{project_id}')
        print(f"Client {request.sid} left project {project_id}")
        emit('status', {'message': f'Left project {project_id}'})

def broadcast_message_update(project_id, message):
    """Broadcast message update to all clients in a project room"""
    socketio.emit('message_update', {
        'project_id': project_id,
        'message': message
    }, room=f'project_{project_id}')

def broadcast_agent_status_update(agent_info):
    """Broadcast agent status update to all clients"""
    socketio.emit('agent_status_update', {
        'agent': agent_info
    })

@app.route('/')
def serve_frontend():
    """Serve the main HTML interface"""
    return send_from_directory('.', 'index.html')

@app.route('/api-client.js')
def api_client():
    """Serve the API client JavaScript file"""
    return send_from_directory('.', 'api-client.js')

@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get all projects"""
    try:
        result = list_projects(ctx)
        if result["success"]:
            return jsonify({
                "success": True,
                "projects": result["projects"]
            })
        else:
            return jsonify(result), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/projects', methods=['POST'])
def create_new_project():
    """Create a new project"""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        description = data.get('description', '')

        if not name:
            return jsonify({"success": False, "error": "Project name is required"}), 400

        result = create_project(ctx, name=name, description=description)
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/projects/<int:project_id>/messages', methods=['GET'])
def get_messages(project_id):
    """Get recent messages for a project"""
    try:
        limit = request.args.get('limit', 50, type=int)
        result = get_recent_messages(ctx, project_id=project_id, limit=limit)

        if result["success"]:
            # Add agent type information
            for message in result["messages"]:
                message["is_agent"] = message["agent"] != "human_operator"

            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/projects/<int:project_id>/messages', methods=['POST'])
def send_new_message(project_id):
    """Send a new message to a project"""
    try:
        data = request.get_json()
        content = data.get('content', '').strip()
        agent = data.get('agent', 'human_operator')
        role = data.get('role', 'user')

        if not content:
            return jsonify({"success": False, "error": "Message content is required"}), 400

        result = send_message(
            ctx,
            project_id=project_id,
            agent=agent,
            role=role,
            content=content
        )
        
        # Broadcast message update to all clients in this project
        if result["success"]:
            # Get the latest message to broadcast
            messages_result = get_recent_messages(ctx, project_id=project_id, limit=1)
            if messages_result["success"] and messages_result["messages"]:
                latest_message = messages_result["messages"][0]
                latest_message["is_agent"] = latest_message["agent"] != "human_operator"
                broadcast_message_update(project_id, latest_message)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/projects/<int:project_id>/summary', methods=['GET'])
def get_project_summary_api(project_id):
    """Get project summary/digest"""
    try:
        result = get_project_summary(ctx, project_id=project_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/agents', methods=['GET'])
def get_agent_statuses():
    """Get status of all agents"""
    try:
        # For now, return empty agents list since we don't have agents yet
        # This will be populated when agents actually start using the system
        agent_statuses = []

        # Specializations mapping for real AI tools
        specializations = {
            "Claude": "Anthropic's AI Assistant - Code, Analysis, Writing",
            "Cursor": "AI-Powered Code Editor - Development, Refactoring",
            "Gemini": "Google's AI - Multimodal, Research, Analysis",
            "GPT-4": "OpenAI's AI - General Purpose, Coding, Creative",
            "Codex": "OpenAI's Code AI - Code Generation, Completion",
            "Copilot": "GitHub's AI - Code Suggestions, Autocomplete",
            "Bard": "Google's AI - Creative Writing, Research",
            "ChatGPT": "OpenAI's Chat AI - Conversation, Problem Solving"
        }

        return jsonify({
            "success": True,
            "agents": agent_statuses
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/agents/<agent_name>/status', methods=['POST'])
def update_agent_status(agent_name):
    """Update agent status"""
    try:
        data = request.get_json()
        project_id = data.get('project_id', 1)
        status = data.get('status', 'active')
        details = data.get('details', {})

        result = set_agent_status(
            ctx,
            project_id=project_id,
            agent=agent_name,
            status=status,
            details=details
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/docs/search', methods=['GET'])
def search_documentation():
    """Search documentation"""
    try:
        query = request.args.get('query', '').strip()
        if not query:
            return jsonify({"success": True, "results": []})

        result = search_docs(ctx, query=query)
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/docs', methods=['POST'])
def add_documentation():
    """Add new documentation"""
    try:
        data = request.get_json()
        title = data.get('title', '').strip()
        text = data.get('text', '').strip()
        source = data.get('source', 'user')

        if not title or not text:
            return jsonify({"success": False, "error": "Title and text are required"}), 400

        result = register_doc(ctx, title=title, text=text, source=source)
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/upload-image', methods=['POST'])
def upload_image():
    """Upload image from base64 data"""
    try:
        data = request.get_json()
        image_data = data.get('image_data', '')
        filename = data.get('filename', 'uploaded_image.png')

        if not image_data:
            return jsonify({"success": False, "error": "Image data is required"}), 400

        result = upload_image_base64(ctx, base64_data=image_data, filename_hint=filename)
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/projects/<int:project_id>/activity', methods=['GET'])
def get_project_activity(project_id):
    """Get recent activity for a project"""
    try:
        # Get recent messages
        messages_result = get_recent_messages(ctx, project_id=project_id, limit=10)
        
        # Get project info
        projects_result = list_projects(ctx)
        project_info = None
        if projects_result["success"]:
            for project in projects_result["projects"]:
                if project["id"] == project_id:
                    project_info = project
                    break
        
        return jsonify({
            "success": True,
            "project": project_info,
            "recent_messages": messages_result.get("messages", []) if messages_result["success"] else [],
            "message_count": len(messages_result.get("messages", [])) if messages_result["success"] else 0
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_system_stats():
    """Get system statistics"""
    try:
        # Get projects
        projects_result = list_projects(ctx)
        projects_count = len(projects_result.get("projects", [])) if projects_result["success"] else 0
        
        # Get total messages across all projects
        total_messages = 0
        if projects_result["success"]:
            for project in projects_result["projects"]:
                messages_result = get_recent_messages(ctx, project_id=project["id"], limit=1000)
                if messages_result["success"]:
                    total_messages += len(messages_result["messages"])
        
        # Get agents
        agents_result = get_agent_statuses()
        agents_count = len(agents_result.get("agents", [])) if agents_result["success"] else 0
        
        return jsonify({
            "success": True,
            "stats": {
                "projects": projects_count,
                "total_messages": total_messages,
                "active_agents": agents_count,
                "uptime": "running"
            }
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint with detailed status"""
    try:
        # Test database connection
        projects = list_projects(ctx)
        if projects["success"]:
            projects_count = len(projects.get("projects", []))
            return jsonify({
                "success": True,
                "status": "healthy",
                "database": "connected",
                "projects_count": projects_count,
                "uptime": "running",
                "version": "1.0.0"
            })
        else:
            return jsonify({
                "success": False,
                "status": "unhealthy",
                "error": projects.get("error", "Database error"),
                "database": "disconnected"
            }), 500
    except Exception as e:
        return jsonify({
            "success": False,
            "status": "unhealthy",
            "error": str(e),
            "database": "disconnected"
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"success": False, "error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"success": False, "error": "Internal server error"}), 500

if __name__ == '__main__':
    print("🌐 Starting Agent Team Chat API Bridge...")
    print(f"📊 Database: {DB_PATH}")
    print(f"🖼️  Images: {IMAGE_DIR}")
    print("🚀 Frontend available at: http://localhost:5001")
    print("📡 API endpoints at: http://localhost:5001/api/*")

    # Ensure database is initialized
    try:
        # Test connection
        test_result = list_projects(ctx)
        print(f"✅ Database connected successfully")

        # Add some sample documentation if empty
        docs_result = search_docs(ctx, query="agent")
        if docs_result["success"] and not docs_result["results"]:
            print("📚 Adding sample documentation...")
            register_doc(ctx,
                title="Agent Team Chat User Guide",
                text="""
                # Agent Team Chat User Guide

                ## Getting Started
                1. Select a project from the sidebar
                2. Start typing messages to communicate with AI agents
                3. Agents will automatically respond based on their specializations

                ## AI Tools Integration
                - **Claude**: Anthropic's AI Assistant - Code, Analysis, Writing
                - **Cursor**: AI-Powered Code Editor - Development, Refactoring
                - **Gemini**: Google's AI - Multimodal, Research, Analysis
                - **GPT-4**: OpenAI's AI - General Purpose, Coding, Creative
                - **Codex**: OpenAI's Code AI - Code Generation, Completion
                - **Copilot**: GitHub's AI - Code Suggestions, Autocomplete
                - **Bard**: Google's AI - Creative Writing, Research
                - **ChatGPT**: OpenAI's Chat AI - Conversation, Problem Solving

                ## Best Practices
                - Be specific about what you need help with
                - Mention relevant technologies or frameworks
                - Ask follow-up questions for clarification
                - Use the documentation search to find relevant context
                """,
                source="system"
            )
            register_doc(ctx,
                title="Common Commands and Patterns",
                text="""
                # Common Commands and Patterns

                ## Project Management
                - Create new projects for different areas of work
                - Use descriptive names that indicate the project scope
                - Switch between projects to organize conversations

                ## Working with Agents
                - Agents specialize in different areas
                - They can work together on complex problems
                - Each agent maintains context within projects

                ## Documentation
                - Use the search feature to find relevant information
                - Agents can reference documentation in their responses
                - Add your own documentation for project-specific context
                """,
                source="system"
            )
            print("✅ Sample documentation added")

    except Exception as e:
        print(f"⚠️  Database warning: {e}")

    # Start the server with SocketIO support
    socketio.run(app, host='0.0.0.0', port=5001, debug=True, allow_unsafe_werkzeug=True)