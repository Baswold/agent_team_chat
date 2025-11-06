#!/usr/bin/env python3
"""
Test script to debug the agents endpoint issue
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from agent_team_chat.database import Database
from agent_team_chat.tools import ToolContext, list_projects, get_recent_messages, get_agent_status

# Initialize database and context
DB_PATH = os.environ.get('ATC_DB_PATH', './agent_team_chat.db')
IMAGE_DIR = os.environ.get('ATC_IMAGE_DIR', './images')

db = Database(DB_PATH)
ctx = ToolContext(db=db, image_dir=IMAGE_DIR)

print("Testing agents endpoint logic...")

try:
    # Get all projects to find agents
    projects_result = list_projects(ctx)
    print(f"Projects result: {projects_result}")
    
    if not projects_result["success"]:
        print("Failed to get projects")
        sys.exit(1)

    all_agents = set()
    agent_statuses = []

    # Collect agent names from all projects
    for project in projects_result["projects"]:
        print(f"Checking project: {project}")
        messages_result = get_recent_messages(ctx, project_id=project["id"], limit=100)
        print(f"Messages result: {messages_result}")
        if messages_result["success"]:
            for message in messages_result["messages"]:
                if message["agent"] != "human_operator":
                    all_agents.add(message["agent"])

    print(f"Found agents: {all_agents}")

    # Specializations mapping
    specializations = {
        "APISpecialist": "Backend APIs",
        "SecurityAuditor": "Security Review",
        "UIExpert": "Frontend UI",
        "DataAnalyst": "Data Processing",
        "DevOpsBot": "CI/CD Pipeline",
        "AuthExpert": "Authentication",
        "DBAdmin": "Database Management"
    }

    # Get status for each agent
    for agent_name in all_agents:
        try:
            # Try to get status from any project (agents are global)
            project_id = projects_result["projects"][0]["id"] if projects_result["projects"] else 1
            status_result = get_agent_status(ctx, project_id=project_id, agent=agent_name)
            print(f"Status result for {agent_name}: {status_result}")

            if status_result["success"] and status_result.get("status"):
                agent_info = dict(status_result["status"])  # Create a copy
                agent_info["name"] = agent_name
                agent_info["is_agent"] = True
                agent_info["specialization"] = specializations.get(agent_name, "General AI")
            else:
                # Create default agent info if status not found
                agent_info = {
                    "name": agent_name,
                    "status": "idle",
                    "specialization": specializations.get(agent_name, "General AI"),
                    "last_seen": None,
                    "is_agent": True
                }
            
            agent_statuses.append(agent_info)
        except Exception as agent_error:
            print(f"Error with agent {agent_name}: {agent_error}")
            # If individual agent fails, create default info
            agent_info = {
                "name": agent_name,
                "status": "idle",
                "specialization": specializations.get(agent_name, "General AI"),
                "last_seen": None,
                "is_agent": True
            }
            agent_statuses.append(agent_info)

    print(f"Final agent statuses: {agent_statuses}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()





