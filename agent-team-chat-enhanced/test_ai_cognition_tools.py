#!/usr/bin/env python3
"""
Test script for AI Cognition Tools

This tests the new database schema and basic functionality of the AI cognition tools.
"""

import sys
import os
import sqlite3
import json

def test_schema():
    """Test that all new tables are created"""
    # Import the schema directly to avoid module dependencies
    schema_file = os.path.join(os.path.dirname(__file__), 'src', 'agent_team_chat', 'database.py')

    # Read and execute the schema
    with open(schema_file, 'r') as f:
        content = f.read()

    # Extract SCHEMA_SQL by executing the module code in a namespace
    namespace = {}
    exec(content, namespace)
    SCHEMA_SQL = namespace['SCHEMA_SQL']

    # Create in-memory database
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row

    # Enable pragmas
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")

    # Create schema
    cur = conn.cursor()
    for sql in SCHEMA_SQL:
        try:
            cur.execute(sql)
        except Exception as e:
            print(f"Error executing SQL: {e}")
            print(f"SQL: {sql[:100]}")
            return False

    conn.commit()

    # Check tables
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cur.fetchall()]

    print(f"✓ Database schema created successfully!")
    print(f"✓ Total tables: {len(tables)}")
    print(f"\nAll tables:")
    for table in tables:
        print(f"  - {table}")

    # Verify new AI cognition tables exist
    required_tables = [
        'memories', 'memory_links', 'reasoning_sessions', 'reasoning_steps',
        'task_plans', 'plan_tasks', 'task_dependencies', 'decisions', 'patterns'
    ]

    missing = [t for t in required_tables if t not in tables]
    if missing:
        print(f"\n✗ Missing tables: {missing}")
        return False

    print(f"\n✓ All required AI cognition tables present!")

    # Test basic operations
    print("\n--- Testing Basic Operations ---")

    # Test memory insert
    cur.execute("""
        INSERT INTO memories (agent, project_id, key, content, tags, importance)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ('test_agent', 1, 'test_key', 'test content', json.dumps(['tag1', 'tag2']), 8))
    memory_id = cur.lastrowid
    print(f"✓ Inserted memory with ID: {memory_id}")

    # Test memory query
    cur.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))
    row = cur.fetchone()
    print(f"✓ Retrieved memory: {row['key']} (importance: {row['importance']})")

    # Test reasoning session
    cur.execute("""
        INSERT INTO reasoning_sessions (agent, project_id, goal, context)
        VALUES (?, ?, ?, ?)
    """, ('test_agent', 1, 'Test reasoning goal', 'Test context'))
    session_id = cur.lastrowid
    print(f"✓ Created reasoning session with ID: {session_id}")

    # Test task plan
    cur.execute("""
        INSERT INTO task_plans (agent, project_id, goal, description)
        VALUES (?, ?, ?, ?)
    """, ('test_agent', 1, 'Test plan goal', 'Test plan description'))
    plan_id = cur.lastrowid
    print(f"✓ Created task plan with ID: {plan_id}")

    # Test decision
    cur.execute("""
        INSERT INTO decisions (agent, project_id, decision, rationale, alternatives)
        VALUES (?, ?, ?, ?, ?)
    """, ('test_agent', 1, 'Test decision', 'Test rationale', json.dumps(['alt1', 'alt2'])))
    decision_id = cur.lastrowid
    print(f"✓ Created decision with ID: {decision_id}")

    # Test pattern
    cur.execute("""
        INSERT INTO patterns (agent, name, category, description, solution, when_to_use, examples, tags)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ('test_agent', 'Test Pattern', 'code', 'Test description', 'Test solution',
          'When to use', json.dumps(['example1']), json.dumps(['tag1'])))
    pattern_id = cur.lastrowid
    print(f"✓ Created pattern with ID: {pattern_id}")

    conn.commit()
    conn.close()

    print("\n✓✓✓ All tests passed! ✓✓✓")
    return True

if __name__ == '__main__':
    success = test_schema()
    sys.exit(0 if success else 1)
