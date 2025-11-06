"""
Integration tests for the agent team chat system.
"""
import os
import tempfile
import unittest

from agent_team_chat.tools import (
    ToolContext,
    create_project,
    send_message,
    get_recent_messages,
    set_agent_status,
    get_agent_status,
    list_projects,
)
from agent_team_chat.database import Database
from agent_team_chat.rate_limiter import RateLimiter


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.image_dir = os.path.join(self.temp_dir, "images")
        os.makedirs(self.image_dir, exist_ok=True)

        # Create components
        self.db = Database(":memory:")
        self.context = ToolContext(
            db=self.db,
            image_dir=self.image_dir,
            rate_capacity=10,
            rate_interval=60,
            global_rate_limit=100
        )

    def test_basic_workflow(self):
        """Test basic agent team chat workflow."""
        # Create project
        project_result = create_project(
            self.context,
            name="Integration Test",
            description="Testing the basic workflow"
        )

        self.assertIn("project_id", project_result)
        project_id = project_result["project_id"]

        # Set agent status
        status_result = set_agent_status({
            "project_id": project_id,
            "agent_id": "test_agent",
            "status": "active",
            "description": "Testing integration"
        }, self.context)

        self.assertEqual(status_result["status"], "active")

        # Send message
        message_result = send_message({
            "project_id": project_id,
            "role": "user",
            "content": "Hello integration test",
            "agent_id": "test_agent"
        }, self.context)

        self.assertIn("message_id", message_result)

        # Get recent messages
        recent_result = get_recent_messages({
            "project_id": project_id,
            "limit": 10
        }, self.context)

        self.assertIn("messages", recent_result)
        self.assertEqual(len(recent_result["messages"]), 1)
        self.assertEqual(recent_result["messages"][0]["content"], "Hello integration test")

        # Get agent status
        get_status_result = get_agent_status({
            "project_id": project_id,
            "agent_id": "test_agent"
        }, self.context)

        self.assertEqual(get_status_result["status"], "active")

    def test_multiple_projects(self):
        """Test working with multiple projects."""
        # Create multiple projects
        project1 = create_project({
            "name": "Project 1",
            "description": "First project"
        }, self.context)

        project2 = create_project({
            "name": "Project 2",
            "description": "Second project"
        }, self.context)

        # List projects
        list_result = list_projects({}, self.context)
        self.assertEqual(len(list_result["projects"]), 2)

        # Verify project names
        project_names = [p["name"] for p in list_result["projects"]]
        self.assertIn("Project 1", project_names)
        self.assertIn("Project 2", project_names)

    def test_agent_collaboration(self):
        """Test multiple agents collaborating."""
        # Create project
        project_result = create_project({
            "name": "Collaboration Test",
            "description": "Testing agent collaboration"
        }, self.context)
        project_id = project_result["project_id"]

        # Multiple agents send messages
        agents = ["agent1", "agent2", "agent3"]
        for i, agent in enumerate(agents):
            set_agent_status({
                "project_id": project_id,
                "agent_id": agent,
                "status": "active",
                "description": f"Agent {i+1} working"
            }, self.context)

            send_message({
                "project_id": project_id,
                "role": "assistant",
                "content": f"Message from {agent}",
                "agent_id": agent
            }, self.context)

        # Verify all messages
        recent_result = get_recent_messages({
            "project_id": project_id,
            "limit": 10
        }, self.context)

        self.assertEqual(len(recent_result["messages"]), 3)

        # Verify all agents have status
        for agent in agents:
            status_result = get_agent_status({
                "project_id": project_id,
                "agent_id": agent
            }, self.context)
            self.assertEqual(status_result["status"], "active")

    def test_error_handling(self):
        """Test error handling in integration scenarios."""
        # Try to send message to non-existent project
        try:
            send_message({
                "project_id": 999999,
                "role": "user",
                "content": "This should fail",
                "agent_id": "test_agent"
            }, self.context)
            self.fail("Expected error for non-existent project")
        except Exception:
            pass  # Expected

        # Try to get status for non-existent agent
        project_result = create_project({
            "name": "Test Project",
            "description": "Test"
        }, self.context)
        project_id = project_result["project_id"]

        status_result = get_agent_status({
            "project_id": project_id,
            "agent_id": "nonexistent_agent"
        }, self.context)

        # Should return None or empty status
        self.assertIsNone(status_result.get("status"))

    def test_data_persistence(self):
        """Test that data persists correctly."""
        # Create project and add data
        project_result = create_project({
            "name": "Persistence Test",
            "description": "Testing data persistence"
        }, self.context)
        project_id = project_result["project_id"]

        # Add multiple messages
        messages = [
            "First message",
            "Second message",
            "Third message"
        ]

        for i, content in enumerate(messages):
            send_message({
                "project_id": project_id,
                "role": "user",
                "content": content,
                "agent_id": f"agent_{i}"
            }, self.context)

        # Verify all messages are retrieved
        recent_result = get_recent_messages({
            "project_id": project_id,
            "limit": 10
        }, self.context)

        self.assertEqual(len(recent_result["messages"]), 3)

        # Verify message content
        retrieved_messages = [msg["content"] for msg in recent_result["messages"]]
        for original_message in messages:
            self.assertIn(original_message, retrieved_messages)


if __name__ == "__main__":
    unittest.main()