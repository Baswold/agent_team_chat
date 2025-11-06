#!/usr/bin/env python3
"""
Debug script to test MCP server startup
"""
import sys
import traceback
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("🔍 Testing MCP Server Components...")

try:
    print("1. Testing core imports...")
    from agent_team_chat.database import Database
    from agent_team_chat.tools import ToolContext, create_project
    print("✅ Core imports successful")

    print("2. Testing database...")
    db = Database(":memory:")
    print("✅ Database creation successful")

    print("3. Testing tool context...")
    ctx = ToolContext(db=db, image_dir="./images")
    print("✅ Tool context creation successful")

    print("4. Testing basic tool...")
    result = create_project(ctx, "Test Project", "Test description")
    print(f"✅ Basic tool works: {result.get('success', False)}")

    print("5. Testing enhanced tools import...")
    try:
        from agent_team_chat.enhanced_tools import ENHANCED_TOOLS
        print(f"✅ Enhanced tools import: {len(ENHANCED_TOOLS)} tools")
    except Exception as e:
        print(f"⚠️  Enhanced tools issue: {e}")

    print("6. Testing chat tools import...")
    try:
        from agent_team_chat.chat_improvements import CHAT_TOOLS
        print(f"✅ Chat tools import: {len(CHAT_TOOLS)} tools")
    except Exception as e:
        print(f"⚠️  Chat tools issue: {e}")

    print("7. Testing MCP server import...")
    try:
        from agent_team_chat.server import main
        print("✅ MCP server import successful")
    except Exception as e:
        print(f"❌ MCP server import failed: {e}")
        traceback.print_exc()

    print("8. Testing server context build...")
    try:
        from agent_team_chat.server import _build_context
        server_ctx = _build_context()
        print("✅ Server context build successful")
    except Exception as e:
        print(f"❌ Server context build failed: {e}")
        traceback.print_exc()

except Exception as e:
    print(f"❌ Critical error: {e}")
    traceback.print_exc()

print("\n🎯 Diagnosis complete!")