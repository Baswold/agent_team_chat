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

# ============================================================================
# AI COGNITION TOOLS - Memory, Reasoning, Planning, Decisions, Patterns
# ============================================================================

@mcp.tool()
async def store_memory(agent: str, project_id: int, key: str, content: str,
                      tags: Optional[List[str]] = None, importance: int = 5) -> Dict[str, Any]:
    """Store an important piece of information in the agent's memory.

    Use this to remember key facts, decisions, context, or insights that may be
    useful later. Memories can be tagged and rated by importance (1-10).

    Args:
        agent: Agent storing the memory
        project_id: Associated project
        key: Short identifier for this memory (e.g., "user_preference_theme")
        content: The actual memory content
        tags: Optional list of tags for categorization
        importance: Importance rating (1-10, default 5)
    """
    try:
        from .ai_cognition_tools import store_memory as _store_memory
        ctx = _get_context()
        result = _store_memory(ctx, agent, project_id, key, content, tags, importance)
        logger.info(f"Stored memory '{key}' for {agent} in project {project_id}")
        return result
    except Exception as e:
        logger.error(f"store_memory failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def recall_memories(agent: str, project_id: Optional[int] = None,
                         query: Optional[str] = None, tags: Optional[List[str]] = None,
                         min_importance: int = 1, limit: int = 10) -> Dict[str, Any]:
    """Retrieve memories based on search criteria.

    Use this to recall important context, decisions, or facts that were stored
    previously. Supports full-text search, tag filtering, and importance filtering.

    Args:
        agent: Agent whose memories to recall
        project_id: Filter by project (optional)
        query: Full-text search query (searches key and content)
        tags: Filter by tags (matches if memory has ANY of these tags)
        min_importance: Minimum importance level (1-10)
        limit: Maximum number of memories to return
    """
    try:
        from .ai_cognition_tools import recall_memories as _recall_memories
        ctx = _get_context()
        result = _recall_memories(ctx, agent, project_id, query, tags, min_importance, limit)
        logger.info(f"Recalled {result.get('count', 0)} memories for {agent}")
        return result
    except Exception as e:
        logger.error(f"recall_memories failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def link_memories(agent: str, from_memory_id: int, to_memory_id: int,
                       relationship: str) -> Dict[str, Any]:
    """Create a link between two memories to build a knowledge graph.

    Use this to connect related memories and build structured knowledge.
    Relationships could be: "supports", "contradicts", "extends", "requires", etc.

    Args:
        agent: Agent creating the link
        from_memory_id: Source memory ID
        to_memory_id: Target memory ID
        relationship: Type of relationship (e.g., "supports", "extends")
    """
    try:
        from .ai_cognition_tools import link_memories as _link_memories
        ctx = _get_context()
        result = _link_memories(ctx, agent, from_memory_id, to_memory_id, relationship)
        logger.info(f"Linked memories {from_memory_id} -> {to_memory_id} ({relationship})")
        return result
    except Exception as e:
        logger.error(f"link_memories failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_memory_graph(agent: str, project_id: Optional[int] = None,
                          root_memory_id: Optional[int] = None, depth: int = 2) -> Dict[str, Any]:
    """Retrieve a knowledge graph of connected memories.

    Use this to explore how different pieces of knowledge relate to each other.
    Can start from a specific memory or show all memories for an agent/project.

    Args:
        agent: Agent whose memory graph to retrieve
        project_id: Filter by project (optional)
        root_memory_id: Start from specific memory (optional)
        depth: How many levels of connections to traverse (default 2)
    """
    try:
        from .ai_cognition_tools import get_memory_graph as _get_memory_graph
        ctx = _get_context()
        result = _get_memory_graph(ctx, agent, project_id, root_memory_id, depth)
        logger.info(f"Retrieved memory graph for {agent} ({result.get('node_count', 0)} nodes)")
        return result
    except Exception as e:
        logger.error(f"get_memory_graph failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def create_reasoning_session(agent: str, project_id: int,
                                   goal: str, context: Optional[str] = None) -> Dict[str, Any]:
    """Start a structured reasoning session for complex problem-solving.

    Use this when you need to think through a complex problem methodically.
    The session tracks your reasoning steps, hypotheses, and conclusions.

    Args:
        agent: Agent creating the session
        project_id: Associated project
        goal: What you're trying to figure out or accomplish
        context: Initial context or constraints
    """
    try:
        from .ai_cognition_tools import create_reasoning_session as _create_reasoning_session
        ctx = _get_context()
        result = _create_reasoning_session(ctx, agent, project_id, goal, context)
        logger.info(f"Created reasoning session for {agent} in project {project_id}")
        return result
    except Exception as e:
        logger.error(f"create_reasoning_session failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def add_reasoning_step(session_id: int, step_type: str, content: str,
                            confidence: Optional[float] = None) -> Dict[str, Any]:
    """Add a reasoning step to an active session.

    Track your thinking process step by step. Step types include:
    - "hypothesis": A potential explanation or approach
    - "evidence": Supporting or contradicting evidence
    - "analysis": Breaking down the problem
    - "conclusion": A determination or decision
    - "question": Something that needs clarification
    - "assumption": Underlying assumption being made

    Args:
        session_id: The reasoning session ID
        step_type: Type of reasoning step
        content: The actual reasoning content
        confidence: Optional confidence level (0.0 to 1.0)
    """
    try:
        from .ai_cognition_tools import add_reasoning_step as _add_reasoning_step
        ctx = _get_context()
        result = _add_reasoning_step(ctx, session_id, step_type, content, confidence)
        logger.info(f"Added {step_type} step to reasoning session {session_id}")
        return result
    except Exception as e:
        logger.error(f"add_reasoning_step failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_reasoning_session(session_id: int) -> Dict[str, Any]:
    """Retrieve a complete reasoning session with all steps.

    Use this to review your previous reasoning or continue a session.

    Args:
        session_id: The session to retrieve
    """
    try:
        from .ai_cognition_tools import get_reasoning_session as _get_reasoning_session
        ctx = _get_context()
        result = _get_reasoning_session(ctx, session_id)
        logger.info(f"Retrieved reasoning session {session_id}")
        return result
    except Exception as e:
        logger.error(f"get_reasoning_session failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def conclude_reasoning(session_id: int, conclusion: str,
                            confidence: float) -> Dict[str, Any]:
    """Conclude a reasoning session with final determination.

    Use this to formally end a reasoning session with your conclusion.

    Args:
        session_id: The session to conclude
        conclusion: Your final conclusion
        confidence: Confidence in this conclusion (0.0 to 1.0)
    """
    try:
        from .ai_cognition_tools import conclude_reasoning as _conclude_reasoning
        ctx = _get_context()
        result = _conclude_reasoning(ctx, session_id, conclusion, confidence)
        logger.info(f"Concluded reasoning session {session_id}")
        return result
    except Exception as e:
        logger.error(f"conclude_reasoning failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def create_task_plan(agent: str, project_id: int, goal: str,
                          description: Optional[str] = None) -> Dict[str, Any]:
    """Create a new task plan for complex multi-step work.

    Use this to plan complex work that involves multiple dependent tasks.
    Helps organize work, track progress, and ensure nothing is forgotten.

    Args:
        agent: Agent creating the plan
        project_id: Associated project
        goal: High-level goal of this plan
        description: Optional detailed description
    """
    try:
        from .ai_cognition_tools import create_task_plan as _create_task_plan
        ctx = _get_context()
        result = _create_task_plan(ctx, agent, project_id, goal, description)
        logger.info(f"Created task plan for {agent} in project {project_id}")
        return result
    except Exception as e:
        logger.error(f"create_task_plan failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def add_task_to_plan(plan_id: int, title: str, description: str,
                          estimated_effort: Optional[int] = None,
                          dependencies: Optional[List[int]] = None,
                          tags: Optional[List[str]] = None) -> Dict[str, Any]:
    """Add a task to a plan.

    Tasks can have dependencies on other tasks (must be completed first).
    Effort is estimated in abstract units (1-10, or use your own scale).

    Args:
        plan_id: The plan to add this task to
        title: Short task title
        description: Detailed task description
        estimated_effort: Effort estimate (1-10 or custom scale)
        dependencies: List of task IDs this task depends on
        tags: Optional tags for categorization
    """
    try:
        from .ai_cognition_tools import add_task_to_plan as _add_task_to_plan
        ctx = _get_context()
        result = _add_task_to_plan(ctx, plan_id, title, description, estimated_effort, dependencies, tags)
        logger.info(f"Added task '{title}' to plan {plan_id}")
        return result
    except Exception as e:
        logger.error(f"add_task_to_plan failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def update_task_status(task_id: int, status: str,
                            actual_effort: Optional[int] = None,
                            notes: Optional[str] = None) -> Dict[str, Any]:
    """Update a task's status and optionally record actual effort.

    Valid statuses: pending, in_progress, blocked, completed, skipped

    Args:
        task_id: Task to update
        status: New status
        actual_effort: Actual effort spent (optional)
        notes: Optional notes about progress or blockers
    """
    try:
        from .ai_cognition_tools import update_task_status as _update_task_status
        ctx = _get_context()
        result = _update_task_status(ctx, task_id, status, actual_effort, notes)
        logger.info(f"Updated task {task_id} to status: {status}")
        return result
    except Exception as e:
        logger.error(f"update_task_status failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_task_plan(plan_id: int, include_completed: bool = True) -> Dict[str, Any]:
    """Retrieve a complete task plan with all tasks and dependencies.

    Returns tasks in topologically sorted order (dependencies first).

    Args:
        plan_id: Plan to retrieve
        include_completed: Whether to include completed tasks
    """
    try:
        from .ai_cognition_tools import get_task_plan as _get_task_plan
        ctx = _get_context()
        result = _get_task_plan(ctx, plan_id, include_completed)
        logger.info(f"Retrieved task plan {plan_id}")
        return result
    except Exception as e:
        logger.error(f"get_task_plan failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_next_tasks(plan_id: int) -> Dict[str, Any]:
    """Get tasks that are ready to work on (dependencies satisfied).

    Returns tasks that are not blocked by incomplete dependencies.

    Args:
        plan_id: Plan to analyze
    """
    try:
        from .ai_cognition_tools import get_next_tasks as _get_next_tasks
        ctx = _get_context()
        result = _get_next_tasks(ctx, plan_id)
        logger.info(f"Found {result.get('count', 0)} ready tasks in plan {plan_id}")
        return result
    except Exception as e:
        logger.error(f"get_next_tasks failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def record_decision(agent: str, project_id: int, decision: str,
                         rationale: str, alternatives: Optional[List[str]] = None,
                         impact: Optional[str] = None, reversible: bool = True) -> Dict[str, Any]:
    """Record an important decision with rationale.

    Use this to track key decisions so they can be revisited later.
    Helps maintain context and avoid revisiting settled questions.

    Args:
        agent: Agent making the decision
        project_id: Associated project
        decision: The decision made
        rationale: Why this decision was made
        alternatives: Other options that were considered
        impact: Expected impact or consequences
        reversible: Whether this decision can be easily reversed
    """
    try:
        from .ai_cognition_tools import record_decision as _record_decision
        ctx = _get_context()
        result = _record_decision(ctx, agent, project_id, decision, rationale, alternatives, impact, reversible)
        logger.info(f"Recorded decision by {agent} in project {project_id}")
        return result
    except Exception as e:
        logger.error(f"record_decision failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def get_decisions(agent: Optional[str] = None, project_id: Optional[int] = None,
                       query: Optional[str] = None, limit: int = 20) -> Dict[str, Any]:
    """Retrieve recorded decisions.

    Use this to recall past decisions and their rationales.

    Args:
        agent: Filter by agent (optional)
        project_id: Filter by project (optional)
        query: Search in decision and rationale text
        limit: Maximum number of decisions to return
    """
    try:
        from .ai_cognition_tools import get_decisions as _get_decisions
        ctx = _get_context()
        result = _get_decisions(ctx, agent, project_id, query, limit)
        logger.info(f"Retrieved {result.get('count', 0)} decisions")
        return result
    except Exception as e:
        logger.error(f"get_decisions failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def update_decision_status(decision_id: int, status: str,
                                outcome: Optional[str] = None) -> Dict[str, Any]:
    """Update the status of a decision (e.g., mark as reversed or validated).

    Valid statuses: active, reversed, validated, superseded

    Args:
        decision_id: Decision to update
        status: New status
        outcome: Optional notes on what happened
    """
    try:
        from .ai_cognition_tools import update_decision_status as _update_decision_status
        ctx = _get_context()
        result = _update_decision_status(ctx, decision_id, status, outcome)
        logger.info(f"Updated decision {decision_id} to status: {status}")
        return result
    except Exception as e:
        logger.error(f"update_decision_status failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def save_pattern(agent: str, name: str, category: str, description: str,
                      solution: str, when_to_use: str, examples: Optional[List[str]] = None,
                      tags: Optional[List[str]] = None) -> Dict[str, Any]:
    """Save a reusable pattern or solution to the pattern library.

    Use this to capture proven approaches, code patterns, or solutions
    that can be reused in similar situations.

    Args:
        agent: Agent saving the pattern
        name: Pattern name
        category: Category (e.g., "code", "architecture", "debugging", "communication")
        description: What this pattern addresses
        solution: The actual pattern/solution
        when_to_use: Guidance on when to apply this pattern
        examples: Optional list of concrete examples
        tags: Optional tags for categorization
    """
    try:
        from .ai_cognition_tools import save_pattern as _save_pattern
        ctx = _get_context()
        result = _save_pattern(ctx, agent, name, category, description, solution, when_to_use, examples, tags)
        logger.info(f"Saved pattern '{name}' by {agent}")
        return result
    except Exception as e:
        logger.error(f"save_pattern failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def find_patterns(agent: Optional[str] = None, category: Optional[str] = None,
                       query: Optional[str] = None, tags: Optional[List[str]] = None,
                       limit: int = 10) -> Dict[str, Any]:
    """Search the pattern library for relevant solutions.

    Use this to find proven patterns that might help with current work.

    Args:
        agent: Filter by agent who saved it (optional)
        category: Filter by category (optional)
        query: Search pattern name, description, and solution
        tags: Filter by tags (matches if pattern has ANY of these tags)
        limit: Maximum number of patterns to return
    """
    try:
        from .ai_cognition_tools import find_patterns as _find_patterns
        ctx = _get_context()
        result = _find_patterns(ctx, agent, category, query, tags, limit)
        logger.info(f"Found {result.get('count', 0)} matching patterns")
        return result
    except Exception as e:
        logger.error(f"find_patterns failed: {e}")
        return {"success": False, "error": str(e)}

@mcp.tool()
async def use_pattern(pattern_id: int) -> Dict[str, Any]:
    """Mark a pattern as used (increments usage counter).

    Call this when you apply a pattern from the library.

    Args:
        pattern_id: Pattern that was used
    """
    try:
        from .ai_cognition_tools import use_pattern as _use_pattern
        ctx = _get_context()
        result = _use_pattern(ctx, pattern_id)
        logger.info(f"Marked pattern {pattern_id} as used")
        return result
    except Exception as e:
        logger.error(f"use_pattern failed: {e}")
        return {"success": False, "error": str(e)}

# ============================================================================
# SYSTEM HEALTH
# ============================================================================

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