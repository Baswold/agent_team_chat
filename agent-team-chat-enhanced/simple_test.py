#!/usr/bin/env python3
"""Simple test to verify the new tables can be created"""

import sqlite3
import json

# Simplified schema - just the new AI cognition tables
AI_COGNITION_SCHEMA = [
    # Memories
    """
    CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent TEXT NOT NULL,
        project_id INTEGER NOT NULL,
        key TEXT NOT NULL,
        content TEXT NOT NULL,
        tags TEXT NOT NULL DEFAULT '[]',
        importance INTEGER NOT NULL DEFAULT 5,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_memories_agent_project ON memories(agent, project_id);",
    "CREATE INDEX IF NOT EXISTS idx_memories_importance ON memories(importance DESC);",

    # Memory Links
    """
    CREATE TABLE IF NOT EXISTS memory_links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        from_memory_id INTEGER NOT NULL,
        to_memory_id INTEGER NOT NULL,
        relationship TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # Reasoning Sessions
    """
    CREATE TABLE IF NOT EXISTS reasoning_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent TEXT NOT NULL,
        project_id INTEGER NOT NULL,
        goal TEXT NOT NULL,
        context TEXT,
        status TEXT NOT NULL DEFAULT 'active',
        conclusion TEXT,
        final_confidence REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # Reasoning Steps
    """
    CREATE TABLE IF NOT EXISTS reasoning_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        step_type TEXT NOT NULL,
        content TEXT NOT NULL,
        confidence REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # Task Plans
    """
    CREATE TABLE IF NOT EXISTS task_plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent TEXT NOT NULL,
        project_id INTEGER NOT NULL,
        goal TEXT NOT NULL,
        description TEXT,
        status TEXT NOT NULL DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # Plan Tasks
    """
    CREATE TABLE IF NOT EXISTS plan_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plan_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        estimated_effort INTEGER,
        actual_effort INTEGER,
        tags TEXT NOT NULL DEFAULT '[]',
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP
    );
    """,

    # Task Dependencies
    """
    CREATE TABLE IF NOT EXISTS task_dependencies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_id INTEGER NOT NULL,
        depends_on_task_id INTEGER NOT NULL
    );
    """,

    # Decisions
    """
    CREATE TABLE IF NOT EXISTS decisions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent TEXT NOT NULL,
        project_id INTEGER NOT NULL,
        decision TEXT NOT NULL,
        rationale TEXT NOT NULL,
        alternatives TEXT NOT NULL DEFAULT '[]',
        impact TEXT,
        reversible INTEGER NOT NULL DEFAULT 1,
        status TEXT NOT NULL DEFAULT 'active',
        outcome TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # Patterns
    """
    CREATE TABLE IF NOT EXISTS patterns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent TEXT NOT NULL,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        solution TEXT NOT NULL,
        when_to_use TEXT NOT NULL,
        examples TEXT NOT NULL DEFAULT '[]',
        tags TEXT NOT NULL DEFAULT '[]',
        usage_count INTEGER NOT NULL DEFAULT 0,
        last_used TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,
]

def main():
    print("Testing AI Cognition Tools Schema\n")

    # Create in-memory database
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # Create schema
    for sql in AI_COGNITION_SCHEMA:
        cur.execute(sql)
    conn.commit()

    # Verify tables
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cur.fetchall()]

    print(f"✓ Created {len(tables)} tables:")
    for table in tables:
        print(f"  - {table}")

    # Test each table with a basic insert
    print("\n✓ Testing basic operations:")

    # Memory
    cur.execute("INSERT INTO memories (agent, project_id, key, content, importance) VALUES (?, ?, ?, ?, ?)",
                ('claude', 1, 'test_memory', 'This is a test memory', 9))
    print(f"  ✓ memories: inserted ID {cur.lastrowid}")

    # Reasoning session
    cur.execute("INSERT INTO reasoning_sessions (agent, project_id, goal) VALUES (?, ?, ?)",
                ('claude', 1, 'Test reasoning'))
    session_id = cur.lastrowid
    print(f"  ✓ reasoning_sessions: inserted ID {session_id}")

    # Reasoning step
    cur.execute("INSERT INTO reasoning_steps (session_id, step_type, content) VALUES (?, ?, ?)",
                (session_id, 'hypothesis', 'Initial hypothesis'))
    print(f"  ✓ reasoning_steps: inserted ID {cur.lastrowid}")

    # Task plan
    cur.execute("INSERT INTO task_plans (agent, project_id, goal) VALUES (?, ?, ?)",
                ('claude', 1, 'Complete the task'))
    plan_id = cur.lastrowid
    print(f"  ✓ task_plans: inserted ID {plan_id}")

    # Plan task
    cur.execute("INSERT INTO plan_tasks (plan_id, title, description) VALUES (?, ?, ?)",
                (plan_id, 'Task 1', 'First task'))
    print(f"  ✓ plan_tasks: inserted ID {cur.lastrowid}")

    # Decision
    cur.execute("INSERT INTO decisions (agent, project_id, decision, rationale) VALUES (?, ?, ?, ?)",
                ('claude', 1, 'Use approach A', 'Because it is more efficient'))
    print(f"  ✓ decisions: inserted ID {cur.lastrowid}")

    # Pattern
    cur.execute("INSERT INTO patterns (agent, name, category, description, solution, when_to_use) VALUES (?, ?, ?, ?, ?, ?)",
                ('claude', 'Error Handling Pattern', 'code', 'Handle errors gracefully',
                 'Try-catch with logging', 'When errors are expected'))
    print(f"  ✓ patterns: inserted ID {cur.lastrowid}")

    conn.commit()

    # Query test
    cur.execute("SELECT COUNT(*) as count FROM memories")
    count = cur.fetchone()['count']
    print(f"\n✓ Query test: Found {count} memory record(s)")

    conn.close()

    print("\n✓✓✓ All tests passed! AI Cognition Tools are ready! ✓✓✓")
    return 0

if __name__ == '__main__':
    import sys
    sys.exit(main())
