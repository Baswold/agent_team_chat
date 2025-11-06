"""
Minimal MCP server for testing - without enhanced features
"""
import asyncio
import logging
import os
import sys
from typing import Any, Dict

from .database import Database
from .tools import (
    ToolContext,
    create_project,
    send_message,
    get_recent_messages,
    list_projects,
    set_agent_status,
    get_agent_status,
)
from .utils import configure_logging


def main():
    """Main entry point for minimal MCP server."""
    configure_logging()
    log = logging.getLogger(__name__)

    try:
        # Import MCP components
        from mcp.server.models import InitializationOptions
        from mcp.server import NotificationOptions, Server
        from mcp.server.stdio import stdio_server

        # Build minimal context
        db_path = os.getenv("ATC_DB_PATH", os.path.join(os.getcwd(), "data.db"))
        image_dir = os.getenv("ATC_IMAGE_DIR", os.path.join(os.getcwd(), "images"))

        # Ensure directories exist
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        os.makedirs(image_dir, exist_ok=True)

        db = Database(db_path)
        context = ToolContext(db=db, image_dir=image_dir)

        log.info("Minimal Agent Team Chat MCP Server starting")
        log.info(f"Database: {db_path}")
        log.info(f"Images: {image_dir}")

        # Create MCP server
        server = Server("agent-team-chat-minimal")

        @server.list_tools()
        async def handle_list_tools() -> list[Any]:
            """List available tools."""
            return [
                {"name": "create_project", "description": "Create a new project"},
                {"name": "list_projects", "description": "List all projects"},
                {"name": "send_message", "description": "Send a message"},
                {"name": "get_recent_messages", "description": "Get recent messages"},
                {"name": "set_agent_status", "description": "Set agent status"},
                {"name": "get_agent_status", "description": "Get agent status"},
            ]

        @server.call_tool()
        async def handle_tool_call(name: str, arguments: dict) -> Dict[str, Any]:
            """Handle tool calls."""
            tool_map = {
                "create_project": create_project,
                "list_projects": list_projects,
                "send_message": send_message,
                "get_recent_messages": get_recent_messages,
                "set_agent_status": set_agent_status,
                "get_agent_status": get_agent_status,
            }

            if name not in tool_map:
                return {"success": False, "error": {"code": "UNKNOWN_TOOL", "message": f"Unknown tool: {name}"}}

            try:
                func = tool_map[name]

                # Handle different function signatures
                if name == "create_project":
                    result = func(context, arguments.get("name", ""), arguments.get("description"))
                elif name == "list_projects":
                    result = func(context)
                elif name == "send_message":
                    result = func(
                        context,
                        arguments.get("project_id"),
                        arguments.get("agent", ""),
                        arguments.get("role", ""),
                        arguments.get("content", "")
                    )
                elif name == "get_recent_messages":
                    result = func(
                        context,
                        arguments.get("project_id"),
                        arguments.get("limit", 20)
                    )
                elif name == "set_agent_status":
                    result = func(
                        context,
                        arguments.get("project_id"),
                        arguments.get("agent", ""),
                        arguments.get("status", ""),
                        arguments.get("details")
                    )
                elif name == "get_agent_status":
                    result = func(
                        context,
                        arguments.get("project_id"),
                        arguments.get("agent", "")
                    )
                else:
                    result = func(context, **arguments)

                return result

            except Exception as e:
                log.error(f"Tool {name} failed: {e}")
                return {"success": False, "error": {"code": "TOOL_ERROR", "message": str(e)}}

        # Run server
        async def run_server():
            async with stdio_server() as (read_stream, write_stream):
                await server.run(
                    read_stream,
                    write_stream,
                    InitializationOptions(
                        server_name="agent-team-chat-minimal",
                        server_version="1.0.0",
                        capabilities=server.get_capabilities(
                            notification_options=NotificationOptions(),
                            experimental_capabilities={},
                        ),
                    ),
                )

        asyncio.run(run_server())

    except Exception as e:
        log.error(f"Server failed to start: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()