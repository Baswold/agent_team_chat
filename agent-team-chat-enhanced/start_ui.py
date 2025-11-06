#!/usr/bin/env python3
"""
Agent Team Chat UI Launcher

This script provides an easy way to start the Agent Team Chat web interface.
It handles all the setup and launches the Flask server with the frontend.
"""

import os
import sys
import subprocess
import webbrowser
import time
import signal
from pathlib import Path

def print_banner():
    """Print a nice banner for the application"""
    print("=" * 60)
    print("🤖 Agent Team Chat - Web Interface")
    print("=" * 60)
    print("Starting the beautiful web UI for your AI agent team...")
    print()

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import flask_cors
        import flask_socketio
        print("✅ Flask dependencies found")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Installing required packages...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "flask-cors", "flask-socketio"])
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            return False

def setup_environment():
    """Set up environment variables and directories"""
    # Set up paths
    script_dir = Path(__file__).parent
    db_path = script_dir / "data.db"
    image_dir = script_dir / "images"
    
    # Create directories
    image_dir.mkdir(exist_ok=True)
    
    # Set environment variables
    os.environ["ATC_DB_PATH"] = str(db_path)
    os.environ["ATC_IMAGE_DIR"] = str(image_dir)
    os.environ["FLASK_HOST"] = "0.0.0.0"
    os.environ["FLASK_PORT"] = "5001"  # Use port 5001 to avoid AirPlay conflict
    os.environ["FLASK_DEBUG"] = "True"
    
    print(f"📊 Database: {db_path}")
    print(f"🖼️  Images: {image_dir}")
    print(f"🌐 Server: http://localhost:5001")
    print()

def start_server():
    """Start the Flask server"""
    try:
        # Use the working api-bridge.py instead of frontend.py
        script_dir = Path(__file__).parent
        api_bridge_path = script_dir / "frontend" / "api-bridge.py"
        
        print("🚀 Starting web server...")
        print("📱 Opening browser in 3 seconds...")
        print("🛑 Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Open browser after a short delay
        def open_browser():
            time.sleep(3)
            webbrowser.open("http://localhost:5001")
        
        import threading
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # Start the api-bridge server
        import subprocess
        subprocess.run([sys.executable, str(api_bridge_path)])
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return False
    
    return True

def main():
    """Main entry point"""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("❌ Please install dependencies manually:")
        print("   pip install flask flask-cors")
        return 1
    
    # Setup environment
    setup_environment()
    
    # Start server
    if start_server():
        print("✅ Server stopped successfully")
        return 0
    else:
        print("❌ Server failed to start")
        return 1

if __name__ == "__main__":
    sys.exit(main())
