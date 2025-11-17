"""
Advanced AI Cognition Tools for MCP

Tools designed to enhance AI assistant capabilities with:
- Memory & Knowledge Graph
- Structured Reasoning
- Task Planning with Dependencies
- Decision Tracking
- Pattern Library
- Confidence Scoring
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import sqlite3

def ok(data: Dict[str, Any] = None) -> Dict[str, Any]:
    """Helper for successful responses"""
    return {"success": True, **(data or {})}

def err(code: str, message: str) -> Dict[str, Any]:
    """Helper for error responses"""
    return {"success": False, "error": {"code": code, "message": message}}


# ============================================================================
# MEMORY & KNOWLEDGE GRAPH
# ============================================================================

def store_memory(ctx, agent: str, project_id: int, key: str, content: str,
                 tags: Optional[List[str]] = None, importance: int = 5) -> Dict[str, Any]:
    """
    Store an important piece of information in the agent's memory.

    Use this to remember key facts, decisions, context, or insights that may be
    useful later. Memories can be tagged and rated by importance (1-10).

    Args:
        agent: Agent storing the memory
        project_id: Associated project
        key: Short identifier for this memory (e.g., "user_preference_theme")
        content: The actual memory content
        tags: Optional list of tags for categorization
        importance: Importance rating (1-10, default 5)

    Returns:
        Success status and memory_id
    """
    try:
        tags_json = json.dumps(tags or [])
        importance = max(1, min(10, importance))  # Clamp to 1-10

        cursor = ctx.db.conn.execute("""
            INSERT INTO memories (agent, project_id, key, content, tags, importance)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (agent, project_id, key, content, tags_json, importance))

        memory_id = cursor.lastrowid
        ctx.db.conn.commit()

        return ok({"memory_id": memory_id, "message": f"Memory '{key}' stored successfully"})
    except Exception as e:
        return err("STORE_MEMORY_FAILED", str(e))


def recall_memories(ctx, agent: str, project_id: Optional[int] = None,
                   query: Optional[str] = None, tags: Optional[List[str]] = None,
                   min_importance: int = 1, limit: int = 10) -> Dict[str, Any]:
    """
    Retrieve memories based on search criteria.

    Use this to recall important context, decisions, or facts that were stored
    previously. Supports full-text search, tag filtering, and importance filtering.

    Args:
        agent: Agent whose memories to recall
        project_id: Filter by project (optional)
        query: Full-text search query (searches key and content)
        tags: Filter by tags (matches if memory has ANY of these tags)
        min_importance: Minimum importance level (1-10)
        limit: Maximum number of memories to return

    Returns:
        List of matching memories with metadata
    """
    try:
        conditions = ["agent = ?"]
        params = [agent]

        if project_id is not None:
            conditions.append("project_id = ?")
            params.append(project_id)

        if min_importance > 1:
            conditions.append("importance >= ?")
            params.append(min_importance)

        # Build query with tag filtering
        tag_condition = ""
        if tags:
            # Check if any tag in the memory's tags list matches our search tags
            tag_checks = []
            for tag in tags:
                tag_checks.append("json_extract(tags, '$') LIKE ?")
                params.append(f'%"{tag}"%')
            tag_condition = f" AND ({' OR '.join(tag_checks)})"

        # Full-text search if query provided
        search_condition = ""
        if query:
            search_condition = " AND (key LIKE ? OR content LIKE ?)"
            params.extend([f"%{query}%", f"%{query}%"])

        sql = f"""
            SELECT id, key, content, tags, importance, created_at, last_accessed
            FROM memories
            WHERE {' AND '.join(conditions)}{tag_condition}{search_condition}
            ORDER BY importance DESC, created_at DESC
            LIMIT ?
        """
        params.append(limit)

        cursor = ctx.db.conn.execute(sql, params)
        memories = []

        for row in cursor.fetchall():
            memory_id = row[0]
            memories.append({
                "id": memory_id,
                "key": row[1],
                "content": row[2],
                "tags": json.loads(row[3]),
                "importance": row[4],
                "created_at": row[5],
                "last_accessed": row[6]
            })

            # Update last_accessed timestamp
            ctx.db.conn.execute(
                "UPDATE memories SET last_accessed = CURRENT_TIMESTAMP WHERE id = ?",
                (memory_id,)
            )

        ctx.db.conn.commit()

        return ok({
            "count": len(memories),
            "memories": memories,
            "message": f"Found {len(memories)} matching memories"
        })
    except Exception as e:
        return err("RECALL_FAILED", str(e))


def link_memories(ctx, agent: str, from_memory_id: int, to_memory_id: int,
                  relationship: str) -> Dict[str, Any]:
    """
    Create a link between two memories to build a knowledge graph.

    Use this to connect related memories and build structured knowledge.
    Relationships could be: "supports", "contradicts", "extends", "requires", etc.

    Args:
        agent: Agent creating the link
        from_memory_id: Source memory ID
        to_memory_id: Target memory ID
        relationship: Type of relationship (e.g., "supports", "extends")

    Returns:
        Success status and link_id
    """
    try:
        # Verify both memories exist and belong to this agent
        cursor = ctx.db.conn.execute("""
            SELECT COUNT(*) FROM memories
            WHERE id IN (?, ?) AND agent = ?
        """, (from_memory_id, to_memory_id, agent))

        if cursor.fetchone()[0] != 2:
            return err("INVALID_MEMORIES", "One or both memories not found or not owned by agent")

        cursor = ctx.db.conn.execute("""
            INSERT INTO memory_links (from_memory_id, to_memory_id, relationship)
            VALUES (?, ?, ?)
        """, (from_memory_id, to_memory_id, relationship))

        link_id = cursor.lastrowid
        ctx.db.conn.commit()

        return ok({"link_id": link_id, "message": f"Memory link created: {relationship}"})
    except Exception as e:
        return err("LINK_FAILED", str(e))


def get_memory_graph(ctx, agent: str, project_id: Optional[int] = None,
                     root_memory_id: Optional[int] = None, depth: int = 2) -> Dict[str, Any]:
    """
    Retrieve a knowledge graph of connected memories.

    Use this to explore how different pieces of knowledge relate to each other.
    Can start from a specific memory or show all memories for an agent/project.

    Args:
        agent: Agent whose memory graph to retrieve
        project_id: Filter by project (optional)
        root_memory_id: Start from specific memory (optional)
        depth: How many levels of connections to traverse (default 2)

    Returns:
        Graph structure with nodes (memories) and edges (links)
    """
    try:
        # Get base memories
        if root_memory_id:
            memories_sql = """
                SELECT id, key, content, tags, importance
                FROM memories
                WHERE id = ? AND agent = ?
            """
            params = [root_memory_id, agent]
        else:
            memories_sql = """
                SELECT id, key, content, tags, importance
                FROM memories
                WHERE agent = ?
            """
            params = [agent]
            if project_id is not None:
                memories_sql += " AND project_id = ?"
                params.append(project_id)

        cursor = ctx.db.conn.execute(memories_sql, params)
        nodes = {}

        for row in cursor.fetchall():
            nodes[row[0]] = {
                "id": row[0],
                "key": row[1],
                "content": row[2],
                "tags": json.loads(row[3]),
                "importance": row[4]
            }

        # Get all links between memories (expanding with depth)
        memory_ids = set(nodes.keys())
        edges = []

        for _ in range(depth):
            if not memory_ids:
                break

            placeholders = ','.join('?' * len(memory_ids))
            links_sql = f"""
                SELECT l.from_memory_id, l.to_memory_id, l.relationship,
                       m1.key as from_key, m2.key as to_key
                FROM memory_links l
                JOIN memories m1 ON l.from_memory_id = m1.id
                JOIN memories m2 ON l.to_memory_id = m2.id
                WHERE (l.from_memory_id IN ({placeholders})
                       OR l.to_memory_id IN ({placeholders}))
                  AND m1.agent = ? AND m2.agent = ?
            """
            cursor = ctx.db.conn.execute(
                links_sql,
                list(memory_ids) + list(memory_ids) + [agent, agent]
            )

            new_memory_ids = set()
            for row in cursor.fetchall():
                from_id, to_id, rel, from_key, to_key = row
                edges.append({
                    "from": from_id,
                    "to": to_id,
                    "relationship": rel,
                    "from_key": from_key,
                    "to_key": to_key
                })

                # Add newly discovered memories to nodes
                for mid in [from_id, to_id]:
                    if mid not in nodes:
                        new_memory_ids.add(mid)

            # Fetch newly discovered memory details
            if new_memory_ids:
                placeholders = ','.join('?' * len(new_memory_ids))
                cursor = ctx.db.conn.execute(f"""
                    SELECT id, key, content, tags, importance
                    FROM memories
                    WHERE id IN ({placeholders})
                """, list(new_memory_ids))

                for row in cursor.fetchall():
                    nodes[row[0]] = {
                        "id": row[0],
                        "key": row[1],
                        "content": row[2],
                        "tags": json.loads(row[3]),
                        "importance": row[4]
                    }

            memory_ids = new_memory_ids

        return ok({
            "nodes": list(nodes.values()),
            "edges": edges,
            "node_count": len(nodes),
            "edge_count": len(edges)
        })
    except Exception as e:
        return err("GRAPH_FAILED", str(e))


# ============================================================================
# STRUCTURED REASONING
# ============================================================================

def create_reasoning_session(ctx, agent: str, project_id: int,
                             goal: str, context: Optional[str] = None) -> Dict[str, Any]:
    """
    Start a structured reasoning session for complex problem-solving.

    Use this when you need to think through a complex problem methodically.
    The session tracks your reasoning steps, hypotheses, and conclusions.

    Args:
        agent: Agent creating the session
        project_id: Associated project
        goal: What you're trying to figure out or accomplish
        context: Initial context or constraints

    Returns:
        Success status and session_id
    """
    try:
        cursor = ctx.db.conn.execute("""
            INSERT INTO reasoning_sessions (agent, project_id, goal, context)
            VALUES (?, ?, ?, ?)
        """, (agent, project_id, goal, context or ""))

        session_id = cursor.lastrowid
        ctx.db.conn.commit()

        return ok({
            "session_id": session_id,
            "message": "Reasoning session created",
            "goal": goal
        })
    except Exception as e:
        return err("SESSION_CREATE_FAILED", str(e))


def add_reasoning_step(ctx, session_id: int, step_type: str, content: str,
                      confidence: Optional[float] = None) -> Dict[str, Any]:
    """
    Add a reasoning step to an active session.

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

    Returns:
        Success status and step_id
    """
    try:
        valid_types = ["hypothesis", "evidence", "analysis", "conclusion", "question", "assumption"]
        if step_type not in valid_types:
            return err("INVALID_STEP_TYPE", f"Must be one of: {', '.join(valid_types)}")

        cursor = ctx.db.conn.execute("""
            INSERT INTO reasoning_steps (session_id, step_type, content, confidence)
            VALUES (?, ?, ?, ?)
        """, (session_id, step_type, content, confidence))

        step_id = cursor.lastrowid
        ctx.db.conn.commit()

        return ok({
            "step_id": step_id,
            "step_type": step_type,
            "message": "Reasoning step added"
        })
    except Exception as e:
        return err("STEP_ADD_FAILED", str(e))


def get_reasoning_session(ctx, session_id: int) -> Dict[str, Any]:
    """
    Retrieve a complete reasoning session with all steps.

    Use this to review your previous reasoning or continue a session.

    Args:
        session_id: The session to retrieve

    Returns:
        Complete session data with all reasoning steps
    """
    try:
        # Get session metadata
        cursor = ctx.db.conn.execute("""
            SELECT agent, project_id, goal, context, status, created_at
            FROM reasoning_sessions
            WHERE id = ?
        """, (session_id,))

        row = cursor.fetchone()
        if not row:
            return err("SESSION_NOT_FOUND", f"No session with id {session_id}")

        session_data = {
            "session_id": session_id,
            "agent": row[0],
            "project_id": row[1],
            "goal": row[2],
            "context": row[3],
            "status": row[4],
            "created_at": row[5]
        }

        # Get all reasoning steps
        cursor = ctx.db.conn.execute("""
            SELECT id, step_type, content, confidence, created_at
            FROM reasoning_steps
            WHERE session_id = ?
            ORDER BY created_at ASC
        """, (session_id,))

        steps = []
        for row in cursor.fetchall():
            steps.append({
                "step_id": row[0],
                "step_type": row[1],
                "content": row[2],
                "confidence": row[3],
                "created_at": row[4]
            })

        session_data["steps"] = steps
        session_data["step_count"] = len(steps)

        return ok(session_data)
    except Exception as e:
        return err("GET_SESSION_FAILED", str(e))


def conclude_reasoning(ctx, session_id: int, conclusion: str,
                      confidence: float) -> Dict[str, Any]:
    """
    Conclude a reasoning session with final determination.

    Use this to formally end a reasoning session with your conclusion.

    Args:
        session_id: The session to conclude
        conclusion: Your final conclusion
        confidence: Confidence in this conclusion (0.0 to 1.0)

    Returns:
        Success status
    """
    try:
        # Add conclusion as final step
        ctx.db.conn.execute("""
            INSERT INTO reasoning_steps (session_id, step_type, content, confidence)
            VALUES (?, 'conclusion', ?, ?)
        """, (session_id, conclusion, confidence))

        # Mark session as completed
        ctx.db.conn.execute("""
            UPDATE reasoning_sessions
            SET status = 'completed', conclusion = ?, final_confidence = ?
            WHERE id = ?
        """, (conclusion, confidence, session_id))

        ctx.db.conn.commit()

        return ok({
            "message": "Reasoning session concluded",
            "conclusion": conclusion,
            "confidence": confidence
        })
    except Exception as e:
        return err("CONCLUDE_FAILED", str(e))


# ============================================================================
# TASK PLANNING WITH DEPENDENCIES
# ============================================================================

def create_task_plan(ctx, agent: str, project_id: int, goal: str,
                    description: Optional[str] = None) -> Dict[str, Any]:
    """
    Create a new task plan for complex multi-step work.

    Use this to plan complex work that involves multiple dependent tasks.
    Helps organize work, track progress, and ensure nothing is forgotten.

    Args:
        agent: Agent creating the plan
        project_id: Associated project
        goal: High-level goal of this plan
        description: Optional detailed description

    Returns:
        Success status and plan_id
    """
    try:
        cursor = ctx.db.conn.execute("""
            INSERT INTO task_plans (agent, project_id, goal, description)
            VALUES (?, ?, ?, ?)
        """, (agent, project_id, goal, description or ""))

        plan_id = cursor.lastrowid
        ctx.db.conn.commit()

        return ok({
            "plan_id": plan_id,
            "message": "Task plan created",
            "goal": goal
        })
    except Exception as e:
        return err("PLAN_CREATE_FAILED", str(e))


def add_task_to_plan(ctx, plan_id: int, title: str, description: str,
                    estimated_effort: Optional[int] = None,
                    dependencies: Optional[List[int]] = None,
                    tags: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Add a task to a plan.

    Tasks can have dependencies on other tasks (must be completed first).
    Effort is estimated in abstract units (1-10, or use your own scale).

    Args:
        plan_id: The plan to add this task to
        title: Short task title
        description: Detailed task description
        estimated_effort: Effort estimate (1-10 or custom scale)
        dependencies: List of task IDs this task depends on
        tags: Optional tags for categorization

    Returns:
        Success status and task_id
    """
    try:
        tags_json = json.dumps(tags or [])

        cursor = ctx.db.conn.execute("""
            INSERT INTO plan_tasks (plan_id, title, description, estimated_effort, tags)
            VALUES (?, ?, ?, ?, ?)
        """, (plan_id, title, description, estimated_effort, tags_json))

        task_id = cursor.lastrowid

        # Add dependencies if specified
        if dependencies:
            for dep_id in dependencies:
                ctx.db.conn.execute("""
                    INSERT INTO task_dependencies (task_id, depends_on_task_id)
                    VALUES (?, ?)
                """, (task_id, dep_id))

        ctx.db.conn.commit()

        return ok({
            "task_id": task_id,
            "message": "Task added to plan",
            "dependencies_count": len(dependencies) if dependencies else 0
        })
    except Exception as e:
        return err("TASK_ADD_FAILED", str(e))


def update_task_status(ctx, task_id: int, status: str,
                      actual_effort: Optional[int] = None,
                      notes: Optional[str] = None) -> Dict[str, Any]:
    """
    Update a task's status and optionally record actual effort.

    Valid statuses: pending, in_progress, blocked, completed, skipped

    Args:
        task_id: Task to update
        status: New status
        actual_effort: Actual effort spent (optional)
        notes: Optional notes about progress or blockers

    Returns:
        Success status
    """
    try:
        valid_statuses = ["pending", "in_progress", "blocked", "completed", "skipped"]
        if status not in valid_statuses:
            return err("INVALID_STATUS", f"Must be one of: {', '.join(valid_statuses)}")

        updates = ["status = ?"]
        params = [status]

        if actual_effort is not None:
            updates.append("actual_effort = ?")
            params.append(actual_effort)

        if notes is not None:
            updates.append("notes = ?")
            params.append(notes)

        if status == "completed":
            updates.append("completed_at = CURRENT_TIMESTAMP")

        params.append(task_id)

        ctx.db.conn.execute(f"""
            UPDATE plan_tasks
            SET {', '.join(updates)}
            WHERE id = ?
        """, params)

        ctx.db.conn.commit()

        return ok({
            "message": f"Task status updated to {status}",
            "task_id": task_id
        })
    except Exception as e:
        return err("UPDATE_FAILED", str(e))


def get_task_plan(ctx, plan_id: int, include_completed: bool = True) -> Dict[str, Any]:
    """
    Retrieve a complete task plan with all tasks and dependencies.

    Returns tasks in topologically sorted order (dependencies first).

    Args:
        plan_id: Plan to retrieve
        include_completed: Whether to include completed tasks

    Returns:
        Complete plan with tasks, dependencies, and progress stats
    """
    try:
        # Get plan metadata
        cursor = ctx.db.conn.execute("""
            SELECT agent, project_id, goal, description, status, created_at
            FROM task_plans
            WHERE id = ?
        """, (plan_id,))

        row = cursor.fetchone()
        if not row:
            return err("PLAN_NOT_FOUND", f"No plan with id {plan_id}")

        plan_data = {
            "plan_id": plan_id,
            "agent": row[0],
            "project_id": row[1],
            "goal": row[2],
            "description": row[3],
            "status": row[4],
            "created_at": row[5]
        }

        # Get all tasks
        status_filter = "" if include_completed else "AND status != 'completed'"
        cursor = ctx.db.conn.execute(f"""
            SELECT id, title, description, status, estimated_effort,
                   actual_effort, tags, notes, created_at, completed_at
            FROM plan_tasks
            WHERE plan_id = ? {status_filter}
            ORDER BY created_at ASC
        """, (plan_id,))

        tasks = []
        task_map = {}

        for row in cursor.fetchall():
            task_id = row[0]
            task = {
                "task_id": task_id,
                "title": row[1],
                "description": row[2],
                "status": row[3],
                "estimated_effort": row[4],
                "actual_effort": row[5],
                "tags": json.loads(row[6]),
                "notes": row[7],
                "created_at": row[8],
                "completed_at": row[9],
                "dependencies": []
            }
            tasks.append(task)
            task_map[task_id] = task

        # Get dependencies
        cursor = ctx.db.conn.execute("""
            SELECT td.task_id, td.depends_on_task_id, pt.title
            FROM task_dependencies td
            JOIN plan_tasks pt ON td.depends_on_task_id = pt.id
            WHERE td.task_id IN (SELECT id FROM plan_tasks WHERE plan_id = ?)
        """, (plan_id,))

        for row in cursor.fetchall():
            task_id, dep_id, dep_title = row
            if task_id in task_map:
                task_map[task_id]["dependencies"].append({
                    "task_id": dep_id,
                    "title": dep_title
                })

        # Calculate stats
        total = len(tasks)
        completed = sum(1 for t in tasks if t["status"] == "completed")
        in_progress = sum(1 for t in tasks if t["status"] == "in_progress")
        blocked = sum(1 for t in tasks if t["status"] == "blocked")

        plan_data["tasks"] = tasks
        plan_data["stats"] = {
            "total_tasks": total,
            "completed": completed,
            "in_progress": in_progress,
            "blocked": blocked,
            "pending": total - completed - in_progress - blocked,
            "completion_percentage": round((completed / total * 100) if total > 0 else 0, 1)
        }

        return ok(plan_data)
    except Exception as e:
        return err("GET_PLAN_FAILED", str(e))


def get_next_tasks(ctx, plan_id: int) -> Dict[str, Any]:
    """
    Get tasks that are ready to work on (dependencies satisfied).

    Returns tasks that are not blocked by incomplete dependencies.

    Args:
        plan_id: Plan to analyze

    Returns:
        List of tasks ready to start
    """
    try:
        # Find tasks where all dependencies are completed
        cursor = ctx.db.conn.execute("""
            SELECT t.id, t.title, t.description, t.estimated_effort, t.tags
            FROM plan_tasks t
            WHERE t.plan_id = ?
              AND t.status = 'pending'
              AND NOT EXISTS (
                  SELECT 1 FROM task_dependencies td
                  JOIN plan_tasks dt ON td.depends_on_task_id = dt.id
                  WHERE td.task_id = t.id
                    AND dt.status != 'completed'
              )
            ORDER BY t.estimated_effort ASC
        """, (plan_id,))

        ready_tasks = []
        for row in cursor.fetchall():
            ready_tasks.append({
                "task_id": row[0],
                "title": row[1],
                "description": row[2],
                "estimated_effort": row[3],
                "tags": json.loads(row[4])
            })

        return ok({
            "ready_tasks": ready_tasks,
            "count": len(ready_tasks),
            "message": f"{len(ready_tasks)} task(s) ready to start"
        })
    except Exception as e:
        return err("GET_NEXT_FAILED", str(e))


# ============================================================================
# DECISION TRACKING
# ============================================================================

def record_decision(ctx, agent: str, project_id: int, decision: str,
                   rationale: str, alternatives: Optional[List[str]] = None,
                   impact: Optional[str] = None, reversible: bool = True) -> Dict[str, Any]:
    """
    Record an important decision with rationale.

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

    Returns:
        Success status and decision_id
    """
    try:
        alternatives_json = json.dumps(alternatives or [])

        cursor = ctx.db.conn.execute("""
            INSERT INTO decisions
            (agent, project_id, decision, rationale, alternatives, impact, reversible)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (agent, project_id, decision, rationale, alternatives_json,
              impact or "", reversible))

        decision_id = cursor.lastrowid
        ctx.db.conn.commit()

        return ok({
            "decision_id": decision_id,
            "message": "Decision recorded",
            "decision": decision
        })
    except Exception as e:
        return err("RECORD_DECISION_FAILED", str(e))


def get_decisions(ctx, agent: Optional[str] = None, project_id: Optional[int] = None,
                 query: Optional[str] = None, limit: int = 20) -> Dict[str, Any]:
    """
    Retrieve recorded decisions.

    Use this to recall past decisions and their rationales.

    Args:
        agent: Filter by agent (optional)
        project_id: Filter by project (optional)
        query: Search in decision and rationale text
        limit: Maximum number of decisions to return

    Returns:
        List of matching decisions
    """
    try:
        conditions = []
        params = []

        if agent:
            conditions.append("agent = ?")
            params.append(agent)

        if project_id is not None:
            conditions.append("project_id = ?")
            params.append(project_id)

        if query:
            conditions.append("(decision LIKE ? OR rationale LIKE ?)")
            params.extend([f"%{query}%", f"%{query}%"])

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

        cursor = ctx.db.conn.execute(f"""
            SELECT id, agent, project_id, decision, rationale, alternatives,
                   impact, reversible, status, created_at
            FROM decisions
            {where_clause}
            ORDER BY created_at DESC
            LIMIT ?
        """, params + [limit])

        decisions = []
        for row in cursor.fetchall():
            decisions.append({
                "decision_id": row[0],
                "agent": row[1],
                "project_id": row[2],
                "decision": row[3],
                "rationale": row[4],
                "alternatives": json.loads(row[5]),
                "impact": row[6],
                "reversible": bool(row[7]),
                "status": row[8],
                "created_at": row[9]
            })

        return ok({
            "count": len(decisions),
            "decisions": decisions
        })
    except Exception as e:
        return err("GET_DECISIONS_FAILED", str(e))


def update_decision_status(ctx, decision_id: int, status: str,
                          outcome: Optional[str] = None) -> Dict[str, Any]:
    """
    Update the status of a decision (e.g., mark as reversed or validated).

    Valid statuses: active, reversed, validated, superseded

    Args:
        decision_id: Decision to update
        status: New status
        outcome: Optional notes on what happened

    Returns:
        Success status
    """
    try:
        valid_statuses = ["active", "reversed", "validated", "superseded"]
        if status not in valid_statuses:
            return err("INVALID_STATUS", f"Must be one of: {', '.join(valid_statuses)}")

        ctx.db.conn.execute("""
            UPDATE decisions
            SET status = ?, outcome = ?
            WHERE id = ?
        """, (status, outcome or "", decision_id))

        ctx.db.conn.commit()

        return ok({
            "message": f"Decision status updated to {status}",
            "decision_id": decision_id
        })
    except Exception as e:
        return err("UPDATE_DECISION_FAILED", str(e))


# ============================================================================
# PATTERN LIBRARY
# ============================================================================

def save_pattern(ctx, agent: str, name: str, category: str, description: str,
                solution: str, when_to_use: str, examples: Optional[List[str]] = None,
                tags: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Save a reusable pattern or solution to the pattern library.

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

    Returns:
        Success status and pattern_id
    """
    try:
        examples_json = json.dumps(examples or [])
        tags_json = json.dumps(tags or [])

        cursor = ctx.db.conn.execute("""
            INSERT INTO patterns
            (agent, name, category, description, solution, when_to_use, examples, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (agent, name, category, description, solution, when_to_use,
              examples_json, tags_json))

        pattern_id = cursor.lastrowid
        ctx.db.conn.commit()

        return ok({
            "pattern_id": pattern_id,
            "message": "Pattern saved to library",
            "name": name
        })
    except Exception as e:
        return err("SAVE_PATTERN_FAILED", str(e))


def find_patterns(ctx, agent: Optional[str] = None, category: Optional[str] = None,
                 query: Optional[str] = None, tags: Optional[List[str]] = None,
                 limit: int = 10) -> Dict[str, Any]:
    """
    Search the pattern library for relevant solutions.

    Use this to find proven patterns that might help with current work.

    Args:
        agent: Filter by agent who saved it (optional)
        category: Filter by category (optional)
        query: Search pattern name, description, and solution
        tags: Filter by tags (matches if pattern has ANY of these tags)
        limit: Maximum number of patterns to return

    Returns:
        List of matching patterns
    """
    try:
        conditions = []
        params = []

        if agent:
            conditions.append("agent = ?")
            params.append(agent)

        if category:
            conditions.append("category = ?")
            params.append(category)

        if query:
            conditions.append("(name LIKE ? OR description LIKE ? OR solution LIKE ?)")
            params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])

        tag_condition = ""
        if tags:
            tag_checks = []
            for tag in tags:
                tag_checks.append("json_extract(tags, '$') LIKE ?")
                params.append(f'%"{tag}"%')
            tag_condition = f" AND ({' OR '.join(tag_checks)})"

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

        cursor = ctx.db.conn.execute(f"""
            SELECT id, agent, name, category, description, solution,
                   when_to_use, examples, tags, usage_count, created_at
            FROM patterns
            {where_clause}{tag_condition}
            ORDER BY usage_count DESC, created_at DESC
            LIMIT ?
        """, params + [limit])

        patterns = []
        for row in cursor.fetchall():
            patterns.append({
                "pattern_id": row[0],
                "agent": row[1],
                "name": row[2],
                "category": row[3],
                "description": row[4],
                "solution": row[5],
                "when_to_use": row[6],
                "examples": json.loads(row[7]),
                "tags": json.loads(row[8]),
                "usage_count": row[9],
                "created_at": row[10]
            })

        return ok({
            "count": len(patterns),
            "patterns": patterns
        })
    except Exception as e:
        return err("FIND_PATTERNS_FAILED", str(e))


def use_pattern(ctx, pattern_id: int) -> Dict[str, Any]:
    """
    Mark a pattern as used (increments usage counter).

    Call this when you apply a pattern from the library.

    Args:
        pattern_id: Pattern that was used

    Returns:
        Success status
    """
    try:
        ctx.db.conn.execute("""
            UPDATE patterns
            SET usage_count = usage_count + 1,
                last_used = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (pattern_id,))

        ctx.db.conn.commit()

        return ok({"message": "Pattern usage recorded"})
    except Exception as e:
        return err("USE_PATTERN_FAILED", str(e))


# Tool registry for easy import
AI_COGNITION_TOOLS = {
    # Memory & Knowledge Graph
    "store_memory": store_memory,
    "recall_memories": recall_memories,
    "link_memories": link_memories,
    "get_memory_graph": get_memory_graph,

    # Structured Reasoning
    "create_reasoning_session": create_reasoning_session,
    "add_reasoning_step": add_reasoning_step,
    "get_reasoning_session": get_reasoning_session,
    "conclude_reasoning": conclude_reasoning,

    # Task Planning
    "create_task_plan": create_task_plan,
    "add_task_to_plan": add_task_to_plan,
    "update_task_status": update_task_status,
    "get_task_plan": get_task_plan,
    "get_next_tasks": get_next_tasks,

    # Decision Tracking
    "record_decision": record_decision,
    "get_decisions": get_decisions,
    "update_decision_status": update_decision_status,

    # Pattern Library
    "save_pattern": save_pattern,
    "find_patterns": find_patterns,
    "use_pattern": use_pattern,
}
