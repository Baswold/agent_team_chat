"""
FastMCP-based Agent Team Chat server
"""
import os
import logging
import sys
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP

# Configure logging to stderr (not stdout!)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr  # Important: use stderr, not stdout
)
logger = logging.getLogger(__name__)

# Import our components
from .database import Database
from .tools import ToolContext

# Initialize FastMCP server
mcp = FastMCP("agent-team-chat")

# Global context (initialized in main)
_context: Optional[ToolContext] = None

def _get_context() -> ToolContext:
    """Get the global context."""
    if _context is None:
        raise RuntimeError("Server not initialized")
    return _context

@mcp.tool()
async def create_project(name: str, description: str = "") -> Dict[str, Any]:
    """Create a new team project.

    Args:
        name: Name of the project
        description: Optional project description
    """
    try:
        ctx = _get_context()
        project_id = ctx.db.create_project(name, description)
        logger.info(f"Created project {project_id}: {name}")
        return {"success": True, "project_id": project_id, "name": name, "description": description}
    except Exception as e:
        logger.error(f"create_project failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def list_projects(limit: int = 50) -> Dict[str, Any]:
    """List all projects.

    Args:
        limit: Maximum number of projects to return
    """
    try:
        ctx = _get_context()
        projects = ctx.db.list_projects(limit=limit)
        logger.info(f"Listed {len(projects)} projects")
        return {"success": True, "projects": projects}
    except Exception as e:
        logger.error(f"list_projects failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def send_message(project_id: int, agent: str, role: str, content: str) -> Dict[str, Any]:
    """Send a message to a project.

    Args:
        project_id: ID of the project
        agent: Name/ID of the agent sending the message
        role: Role of the message sender (user/assistant/system)
        content: Message content
    """
    try:
        ctx = _get_context()
        msg_id = ctx.db.add_message(
            project_id=project_id,
            agent=agent,
            role=role,
            content=content
        )
        logger.info(f"Sent message {msg_id} from {agent} to project {project_id}")
        return {"success": True, "message_id": msg_id, "content": content}
    except Exception as e:
        logger.error(f"send_message failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_recent_messages(project_id: int, limit: int = 20) -> Dict[str, Any]:
    """Get recent messages from a project.

    Args:
        project_id: ID of the project
        limit: Maximum number of messages to return
    """
    try:
        ctx = _get_context()
        messages = ctx.db.get_recent_messages(project_id, limit=limit)
        logger.info(f"Retrieved {len(messages)} messages from project {project_id}")
        return {"success": True, "messages": messages}
    except Exception as e:
        logger.error(f"get_recent_messages failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def set_agent_status(project_id: int, agent: str, status: str, details: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Set agent status for a project.

    Args:
        project_id: ID of the project
        agent: Name/ID of the agent
        status: Status (active/idle/offline)
        details: Optional additional status details
    """
    try:
        import time
        ctx = _get_context()
        ctx.db.upsert_agent_status(
            agent=agent,
            project_id=project_id,
            status=status,
            details=details,
            last_seen=int(time.time() * 1000),
            rate_tokens=None,  # Fixed: Added missing parameter
            rate_refill_ts=None  # Fixed: Added missing parameter
        )
        logger.info(f"Set {agent} status to {status} for project {project_id}")
        return {"success": True, "agent": agent, "status": status, "details": details}
    except Exception as e:
        logger.error(f"set_agent_status failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_agent_status(project_id: int, agent: str) -> Dict[str, Any]:
    """Get agent status for a project.

    Args:
        project_id: ID of the project
        agent: Name/ID of the agent
    """
    try:
        ctx = _get_context()
        status = ctx.db.get_agent_status(agent, project_id)
        logger.info(f"Retrieved status for {agent} in project {project_id}")
        return {"success": True, "status": status}
    except Exception as e:
        logger.error(f"get_agent_status failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def search_messages(project_id: int, query: str, limit: int = 50) -> Dict[str, Any]:
    """Search messages in a project.

    Args:
        project_id: ID of the project
        query: Search query
        limit: Maximum number of results
    """
    try:
        ctx = _get_context()
        results = ctx.db.search_messages(project_id, query, limit=limit)
        logger.info(f"Found {len(results)} messages matching '{query}' in project {project_id}")
        return {"success": True, "results": results, "query": query}
    except Exception as e:
        logger.error(f"search_messages failed: {e}")
        return {"success": False, "error": str(e)}

# Enhanced Tools
@mcp.tool()
async def batch_send_messages(project_id: int, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Send multiple messages in a batch for better performance.

    Args:
        project_id: ID of the project
        messages: List of message objects with agent, role, content fields
    """
    try:
        ctx = _get_context()
        if not messages or len(messages) > 50:
            return {"success": False, "error": "Invalid message count (1-50 allowed)"}

        results = []
        failed_count = 0

        for i, msg in enumerate(messages):
            try:
                if not all(field in msg for field in ["agent", "role", "content"]):
                    failed_count += 1
                    results.append({"index": i, "success": False, "error": "Missing required fields"})
                    continue

                msg_id = ctx.db.add_message(
                    project_id=project_id,
                    agent=msg["agent"],
                    role=msg["role"],
                    content=msg["content"]
                )
                results.append({"index": i, "success": True, "message_id": msg_id})

            except Exception as e:
                failed_count += 1
                results.append({"index": i, "success": False, "error": str(e)})

        logger.info(f"Batch sent {len(messages) - failed_count}/{len(messages)} messages to project {project_id}")
        return {"success": True, "batch_results": results, "total_sent": len(messages) - failed_count, "total_failed": failed_count}

    except Exception as e:
        logger.error(f"batch_send_messages failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_conversation_summary(project_id: int, hours: int = 24) -> Dict[str, Any]:
    """Get a summarized view of recent conversation activity.

    Args:
        project_id: ID of the project
        hours: Number of hours to look back (default: 24)
    """
    try:
        ctx = _get_context()
        import time
        since_ts = int(time.time() * 1000) - (hours * 60 * 60 * 1000)

        messages = ctx.db._query(
            "SELECT agent, role, content, created_at FROM messages WHERE project_id=? AND created_at >= ? ORDER BY created_at DESC LIMIT 100",
            (project_id, since_ts)
        )

        if not messages:
            return {"success": True, "summary": "No recent activity", "message_count": 0, "agent_count": 0, "time_range_hours": hours}

        # Analyze conversation
        agent_activity = {}
        role_counts = {}
        total_chars = 0

        for msg in messages:
            agent = msg["agent"]
            role = msg["role"]
            content = msg["content"]

            if agent not in agent_activity:
                agent_activity[agent] = {"message_count": 0, "total_chars": 0, "roles": set()}
            agent_activity[agent]["message_count"] += 1
            agent_activity[agent]["total_chars"] += len(content)
            agent_activity[agent]["roles"].add(role)

            role_counts[role] = role_counts.get(role, 0) + 1
            total_chars += len(content)

        # Convert sets to lists for JSON serialization
        for agent_data in agent_activity.values():
            agent_data["roles"] = list(agent_data["roles"])

        summary = f"Recent {hours}h activity: {len(messages)} messages from {len(agent_activity)} agents"
        if agent_activity:
            most_active = max(agent_activity.items(), key=lambda x: x[1]["message_count"])
            summary += f". Most active: {most_active[0]} ({most_active[1]['message_count']} messages)"

        logger.info(f"Generated conversation summary for project {project_id}")
        return {
            "success": True,
            "summary": summary,
            "message_count": len(messages),
            "agent_count": len(agent_activity),
            "agent_activity": agent_activity,
            "role_distribution": role_counts,
            "total_characters": total_chars,
            "time_range_hours": hours
        }

    except Exception as e:
        logger.error(f"get_conversation_summary failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def search_messages_advanced(project_id: int, query: str, agent: Optional[str] = None, role: Optional[str] = None, limit: int = 50) -> Dict[str, Any]:
    """Advanced message search with filtering options.

    Args:
        project_id: ID of the project
        query: Search query
        agent: Optional agent filter
        role: Optional role filter (user/assistant/system)
        limit: Maximum number of results
    """
    try:
        ctx = _get_context()
        base_sql = "SELECT id, agent, role, content, created_at FROM messages WHERE project_id=?"
        params = [project_id]

        if query.strip():
            base_sql += " AND content LIKE ?"
            params.append(f"%{query}%")

        if agent:
            base_sql += " AND agent=?"
            params.append(agent)

        if role:
            base_sql += " AND role=?"
            params.append(role)

        base_sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(min(limit, 200))

        results = ctx.db._query(base_sql, tuple(params))

        logger.info(f"Advanced search found {len(results)} messages in project {project_id}")
        return {
            "success": True,
            "results": [dict(row) for row in results],
            "count": len(results),
            "query": query,
            "filters": {"agent": agent, "role": role}
        }

    except Exception as e:
        logger.error(f"search_messages_advanced failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_agent_analytics(project_id: int, agent: str, days: int = 7) -> Dict[str, Any]:
    """Get detailed analytics for a specific agent.

    Args:
        project_id: ID of the project
        agent: Name/ID of the agent
        days: Number of days to analyze (default: 7)
    """
    try:
        ctx = _get_context()
        import time
        since_ts = int(time.time() * 1000) - (days * 24 * 60 * 60 * 1000)

        messages = ctx.db._query(
            "SELECT role, content, created_at FROM messages WHERE project_id=? AND agent=? AND created_at >= ?",
            (project_id, agent, since_ts)
        )

        if not messages:
            return {
                "success": True,
                "agent": agent,
                "activity_summary": "No recent activity",
                "message_count": 0,
                "time_period_days": days
            }

        # Analyze activity patterns
        role_stats = {}
        total_chars = 0

        for msg in messages:
            role = msg["role"]
            content = msg["content"]

            if role not in role_stats:
                role_stats[role] = {"count": 0, "total_chars": 0}
            role_stats[role]["count"] += 1
            role_stats[role]["total_chars"] += len(content)
            total_chars += len(content)

        # Calculate averages
        for role_data in role_stats.values():
            if role_data["count"] > 0:
                role_data["avg_length"] = role_data["total_chars"] / role_data["count"]

        # Get current status
        status = ctx.db.get_agent_status(agent, project_id)

        logger.info(f"Generated analytics for {agent} in project {project_id}")
        return {
            "success": True,
            "agent": agent,
            "project_id": project_id,
            "time_period_days": days,
            "message_count": len(messages),
            "total_characters": total_chars,
            "avg_message_length": total_chars / len(messages) if messages else 0,
            "role_statistics": role_stats,
            "current_status": dict(status) if status else None
        }

    except Exception as e:
        logger.error(f"get_agent_analytics failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_active_conversation(project_id: int, limit: int = 20) -> Dict[str, Any]:
    """Get the most recent active conversation with enhanced formatting.

    Args:
        project_id: ID of the project
        limit: Maximum number of messages to return
    """
    try:
        ctx = _get_context()
        messages = ctx.db.get_recent_messages(project_id, limit)

        if not messages:
            return {"success": True, "conversation": "No recent messages", "message_count": 0, "participants": []}

        # Get unique participants
        participants = list(set(msg["agent"] for msg in messages))

        # Format conversation
        formatted_lines = []
        for msg in reversed(messages):  # Show in chronological order
            role_emoji = {"user": "👤", "assistant": "🤖", "system": "⚙️"}.get(msg["role"], "💬")
            formatted_lines.append(f"{role_emoji} {msg['agent']}: {msg['content']}")

        formatted = "\n".join(formatted_lines)

        # Get conversation metadata
        if messages:
            latest_ts = max(msg["created_at"] for msg in messages)
            oldest_ts = min(msg["created_at"] for msg in messages)
        else:
            latest_ts = oldest_ts = 0

        logger.info(f"Retrieved active conversation for project {project_id}")
        return {
            "success": True,
            "conversation": formatted,
            "message_count": len(messages),
            "participants": participants,
            "latest_message_time": latest_ts,
            "conversation_span_ms": latest_ts - oldest_ts
        }

    except Exception as e:
        logger.error(f"get_active_conversation failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def suggest_next_actions(project_id: int) -> Dict[str, Any]:
    """Suggest next actions based on recent conversation activity.

    Args:
        project_id: ID of the project
    """
    try:
        ctx = _get_context()
        recent_messages = ctx.db.get_recent_messages(project_id, 10)

        if not recent_messages:
            return {
                "success": True,
                "suggestions": ["Start a new conversation", "Set agent status", "Share project documentation"],
                "reasoning": "No recent activity detected"
            }

        # Analyze recent activity
        participants = set(msg["agent"] for msg in recent_messages)
        roles = set(msg["role"] for msg in recent_messages)

        suggestions = []

        if len(participants) == 1:
            suggestions.append("Invite other agents to join the conversation")

        if "user" in roles and "assistant" not in roles:
            suggestions.append("Get assistant response to user queries")

        # Check for questions
        questions = [msg for msg in recent_messages if "?" in msg["content"]]
        if questions:
            suggestions.append("Respond to pending questions")

        # Check for mentions (@agent)
        mentions = set()
        for msg in recent_messages:
            import re
            found_mentions = re.findall(r'@(\w+)', msg["content"])
            mentions.update(found_mentions)

        if mentions:
            suggestions.append(f"Follow up with mentioned agents: {', '.join(mentions)}")

        # Default suggestions if none found
        if not suggestions:
            suggestions = ["Continue the conversation", "Summarize recent progress", "Share relevant documentation"]

        logger.info(f"Generated {len(suggestions)} suggestions for project {project_id}")
        return {
            "success": True,
            "suggestions": suggestions[:5],
            "analysis": {
                "participant_count": len(participants),
                "participants": list(participants),
                "role_types": list(roles),
                "question_count": len(questions)
            }
        }

    except Exception as e:
        logger.error(f"suggest_next_actions failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def health_check() -> Dict[str, Any]:
    """Quick health check for the system.
    """
    try:
        import time
        start_time = time.time()

        ctx = _get_context()
        # Basic database test
        projects = ctx.db.list_projects(limit=1)
        db_time = time.time() - start_time

        status = "healthy" if db_time < 1.0 else "degraded"

        logger.info("Health check completed")
        return {
            "success": True,
            "status": status,
            "response_time_ms": round(db_time * 1000, 2),
            "database_accessible": True,
            "timestamp": int(time.time() * 1000)
        }

    except Exception as e:
        logger.error(f"health_check failed: {e}")
        return {"success": False, "status": "unhealthy", "error": str(e)}

def main():
    """Initialize and run the MCP server."""
    global _context

    try:
        # Setup paths
        db_path = os.getenv("ATC_DB_PATH", os.path.join(os.getcwd(), "data.db"))
        image_dir = os.getenv("ATC_IMAGE_DIR", os.path.join(os.getcwd(), "images"))

        # Ensure directories exist
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        os.makedirs(image_dir, exist_ok=True)

        # Initialize context
        db = Database(db_path)
        _context = ToolContext(db=db, image_dir=image_dir)

        logger.info("Agent Team Chat MCP Server starting...")
        logger.info(f"Database: {db_path}")
        logger.info(f"Images: {image_dir}")

        # Import time here to avoid circular imports
        import time
        globals()['time'] = time

        # Run the server
        mcp.run()

    except Exception as e:
        logger.error(f"Server failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()