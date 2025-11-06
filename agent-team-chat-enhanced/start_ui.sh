#!/bin/bash

# Agent Team Chat UI Launcher Script
# This script starts the web interface for Agent Team Chat

echo "🤖 Agent Team Chat - Web Interface"
echo "=================================="
echo "Starting the beautiful web UI for your AI agent team..."
echo

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

# Check if we're in the right directory
if [ ! -f "start_ui.py" ]; then
    echo "❌ Please run this script from the agent-team-chat-enhanced directory"
    exit 1
fi

# Make the Python script executable
chmod +x start_ui.py

# Start the UI
echo "🚀 Launching Agent Team Chat UI..."
python3 start_ui.py

echo "👋 Thanks for using Agent Team Chat!"





