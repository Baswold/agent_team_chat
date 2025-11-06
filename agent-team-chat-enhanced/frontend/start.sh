#!/bin/bash

# Agent Team Chat Frontend Startup Script

echo "🚀 Starting Agent Team Chat Frontend..."
echo "============================================"

# Check if we're in the right directory
if [ ! -f "api-bridge.py" ]; then
    echo "❌ Error: api-bridge.py not found in current directory"
    echo "Please run this script from the frontend/ directory"
    exit 1
fi

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.8 or later"
    exit 1
fi

# Check required dependencies
echo "🔍 Checking dependencies..."
python3 -c "import flask, flask_cors" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing Flask and Flask-CORS..."
    pip3 install flask flask-cors
fi

# Set environment variables if not set
export ATC_DB_PATH=${ATC_DB_PATH:-"../agent_team_chat.db"}
export ATC_IMAGE_DIR=${ATC_IMAGE_DIR:-"../images"}

echo "📊 Database: $ATC_DB_PATH"
echo "🖼️  Images: $ATC_IMAGE_DIR"

# Create images directory if it doesn't exist
mkdir -p "$ATC_IMAGE_DIR"

# Start the server
echo ""
echo "🌐 Starting web server..."
echo "📱 Frontend: http://localhost:5000"
echo "📡 API: http://localhost:5000/api/*"
echo ""
echo "Press Ctrl+C to stop the server"
echo "============================================"

python3 api-bridge.py