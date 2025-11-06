"""
Enhanced tools with additional functionality and optimizations.
"""
import json
import logging
import time
from typing import Any, Dict, List, Optional

from .database import Database
from .performance_monitor import timing_decorator, perf_monitor
from .tools import ToolContext, ok, err
from .utils import epoch_ms

logger = logging.getLogger(__name__)


@timing_decorator("batch_send_messages")
def batch_send_messages(ctx: ToolContext, project_id: int, messages: List[Dict[str, Any]]) -> Dict:
    """Send multiple messages in a batch for better performance."""
    if not messages:
        return err("INVALID_REQUEST", "No messages provided")

    if len(messages) > 50:  # Reasonable batch limit
        return err("INVALID_REQUEST", "Too many messages in batch (max 50)")

    results = []
    failed_count = 0

    for i, msg in enumerate(messages):
        try:
            # Validate message structure
            required_fields = ["agent", "role", "content"]
            if not all(field in msg for field in required_fields):
                failed_count += 1
                results.append({
                    "index": i,
                    "success": False,
                    "error": "Missing required fields"
                })
                continue

            # Add message to database
            msg_id = ctx.db.add_message(
                project_id=project_id,
                agent=msg["agent"],
                role=msg["role"],
                content=msg["content"],
                image_path=msg.get("image_path")
            )

            results.append({
                "index": i,
                "success": True,
                "message_id": msg_id
            })

        except Exception as e:
            failed_count += 1
            results.append({
                "index": i,
                "success": False,
                "error": str(e)
            })

    return ok({
        "batch_results": results,
        "total_sent": len(messages) - failed_count,
        "total_failed": failed_count
    })


@timing_decorator("get_conversation_summary")
def get_conversation_summary(ctx: ToolContext, project_id: int, hours: int = 24) -> Dict:
    """Get a summarized view of recent conversation activity."""
    try:
        # Get recent messages
        since_ts = epoch_ms() - (hours * 60 * 60 * 1000)
        messages = ctx.db._query(
            "SELECT agent, role, content, created_at FROM messages WHERE project_id=? AND created_at >= ? ORDER BY created_at DESC LIMIT 100",
            (project_id, since_ts)
        )

        if not messages:
            return ok({
                "summary": "No recent activity",
                "message_count": 0,
                "agent_count": 0,
                "time_range_hours": hours
            })

        # Analyze conversation
        agent_activity = {}
        role_counts = {}
        total_chars = 0

        for msg in messages:
            agent = msg["agent"]
            role = msg["role"]
            content = msg["content"]

            # Agent activity
            if agent not in agent_activity:
                agent_activity[agent] = {"message_count": 0, "total_chars": 0, "roles": set()}
            agent_activity[agent]["message_count"] += 1
            agent_activity[agent]["total_chars"] += len(content)
            agent_activity[agent]["roles"].add(role)

            # Role counts
            role_counts[role] = role_counts.get(role, 0) + 1
            total_chars += len(content)

        # Convert sets to lists for JSON serialization
        for agent_data in agent_activity.values():
            agent_data["roles"] = list(agent_data["roles"])

        # Create summary
        summary = f"Recent {hours}h activity: {len(messages)} messages from {len(agent_activity)} agents"
        if agent_activity:
            most_active = max(agent_activity.items(), key=lambda x: x[1]["message_count"])
            summary += f". Most active: {most_active[0]} ({most_active[1]['message_count']} messages)"

        return ok({
            "summary": summary,
            "message_count": len(messages),
            "agent_count": len(agent_activity),
            "agent_activity": agent_activity,
            "role_distribution": role_counts,
            "total_characters": total_chars,
            "time_range_hours": hours,
            "analysis_timestamp": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error getting conversation summary: {e}")
        return err("INTERNAL_ERROR", f"Failed to get conversation summary: {str(e)}")


@timing_decorator("search_messages_advanced")
def search_messages_advanced(ctx: ToolContext, project_id: int, query: str,
                           filters: Optional[Dict[str, Any]] = None) -> Dict:
    """Advanced message search with filtering options."""
    try:
        base_sql = "SELECT id, agent, role, content, created_at FROM messages WHERE project_id=?"
        params = [project_id]

        # Add text search
        if query.strip():
            base_sql += " AND content LIKE ?"
            params.append(f"%{query}%")

        # Apply filters
        if filters:
            if "agent" in filters:
                base_sql += " AND agent=?"
                params.append(filters["agent"])

            if "role" in filters:
                base_sql += " AND role=?"
                params.append(filters["role"])

            if "since_hours" in filters:
                since_ts = epoch_ms() - (filters["since_hours"] * 60 * 60 * 1000)
                base_sql += " AND created_at >= ?"
                params.append(since_ts)

            if "until_hours" in filters:
                until_ts = epoch_ms() - (filters["until_hours"] * 60 * 60 * 1000)
                base_sql += " AND created_at <= ?"
                params.append(until_ts)

        # Add ordering and limit
        limit = min(filters.get("limit", 50) if filters else 50, 200)  # Cap at 200
        base_sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        results = ctx.db._query(base_sql, tuple(params))

        return ok({
            "results": [dict(row) for row in results],
            "count": len(results),
            "query": query,
            "filters": filters or {},
            "search_timestamp": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error in advanced search: {e}")
        return err("INTERNAL_ERROR", f"Search failed: {str(e)}")


@timing_decorator("get_agent_analytics")
def get_agent_analytics(ctx: ToolContext, project_id: int, agent: str, days: int = 7) -> Dict:
    """Get detailed analytics for a specific agent."""
    try:
        since_ts = epoch_ms() - (days * 24 * 60 * 60 * 1000)

        # Message activity
        messages = ctx.db._query(
            "SELECT role, content, created_at FROM messages WHERE project_id=? AND agent=? AND created_at >= ?",
            (project_id, agent, since_ts)
        )

        if not messages:
            return ok({
                "agent": agent,
                "activity_summary": "No recent activity",
                "message_count": 0,
                "time_period_days": days
            })

        # Analyze activity patterns
        daily_activity = {}
        role_stats = {}
        hourly_patterns = [0] * 24  # 24 hours
        total_chars = 0

        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            timestamp = msg["created_at"]

            # Daily activity
            day_key = time.strftime("%Y-%m-%d", time.localtime(timestamp / 1000))
            daily_activity[day_key] = daily_activity.get(day_key, 0) + 1

            # Role statistics
            if role not in role_stats:
                role_stats[role] = {"count": 0, "avg_length": 0, "total_chars": 0}
            role_stats[role]["count"] += 1
            role_stats[role]["total_chars"] += len(content)

            # Hourly patterns
            hour = int(time.strftime("%H", time.localtime(timestamp / 1000)))
            hourly_patterns[hour] += 1

            total_chars += len(content)

        # Calculate averages
        for role_data in role_stats.values():
            if role_data["count"] > 0:
                role_data["avg_length"] = role_data["total_chars"] / role_data["count"]

        # Get current status
        status = ctx.db.get_agent_status(agent, project_id)

        return ok({
            "agent": agent,
            "project_id": project_id,
            "time_period_days": days,
            "message_count": len(messages),
            "total_characters": total_chars,
            "avg_message_length": total_chars / len(messages) if messages else 0,
            "daily_activity": daily_activity,
            "role_statistics": role_stats,
            "hourly_patterns": hourly_patterns,
            "current_status": dict(status) if status else None,
            "analysis_timestamp": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error getting agent analytics: {e}")
        return err("INTERNAL_ERROR", f"Analytics failed: {str(e)}")


@timing_decorator("cleanup_old_data")
def cleanup_old_data(ctx: ToolContext, days_to_keep: int = 30) -> Dict:
    """Clean up old data to improve performance."""
    try:
        cutoff_ts = epoch_ms() - (days_to_keep * 24 * 60 * 60 * 1000)

        # Count what will be deleted
        old_messages = ctx.db._query(
            "SELECT COUNT(*) as count FROM messages WHERE created_at < ?",
            (cutoff_ts,)
        )[0]["count"]

        old_status_updates = ctx.db._query(
            "SELECT COUNT(*) as count FROM agent_status WHERE last_seen < ?",
            (cutoff_ts,)
        )[0]["count"]

        # Delete old data
        ctx.db._execute("DELETE FROM messages WHERE created_at < ?", (cutoff_ts,))
        ctx.db._execute("DELETE FROM agent_status WHERE last_seen < ?", (cutoff_ts,))

        # Vacuum database to reclaim space
        ctx.db._execute("VACUUM;")

        return ok({
            "deleted_messages": old_messages,
            "deleted_status_updates": old_status_updates,
            "days_kept": days_to_keep,
            "cleanup_timestamp": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error cleaning up old data: {e}")
        return err("INTERNAL_ERROR", f"Cleanup failed: {str(e)}")


@timing_decorator("get_performance_metrics")
def get_performance_metrics(ctx: ToolContext) -> Dict:
    """Get system performance metrics."""
    try:
        # Get performance monitor stats
        perf_stats = perf_monitor.get_stats()
        slow_queries = perf_monitor.get_slow_queries()

        # Get database stats
        db_stats = {
            "connection_status": "connected" if ctx.db._conn else "disconnected"
        }

        # Add database size info if possible
        try:
            cursor = ctx.db._conn.execute("PRAGMA page_count;")
            page_count = cursor.fetchone()[0]
            cursor = ctx.db._conn.execute("PRAGMA page_size;")
            page_size = cursor.fetchone()[0]
            db_stats["size_bytes"] = page_count * page_size
            db_stats["size_mb"] = (page_count * page_size) / (1024 * 1024)
        except Exception:
            pass

        return ok({
            "performance_stats": perf_stats,
            "slow_operations": slow_queries[-20:],  # Last 20 slow operations
            "database_stats": db_stats,
            "metrics_timestamp": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error getting performance metrics: {e}")
        return err("INTERNAL_ERROR", f"Metrics collection failed: {str(e)}")


# Export enhanced tools
ENHANCED_TOOLS = {
    "batch_send_messages": batch_send_messages,
    "get_conversation_summary": get_conversation_summary,
    "search_messages_advanced": search_messages_advanced,
    "get_agent_analytics": get_agent_analytics,
    "cleanup_old_data": cleanup_old_data,
    "get_performance_metrics": get_performance_metrics,
}