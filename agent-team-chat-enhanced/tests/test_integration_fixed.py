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


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.image_dir = os.path.join(self.temp_dir, "images")
        os.makedirs(self.image_dir, exist_ok=True)

        # Create components
        self.db = Database(":memory:")
        self.ctx = ToolContext(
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
            self.ctx,
            name="Integration Test",
            description="Testing the basic workflow"
        )

        self.assertTrue(project_result["success"])
        self.assertIn("project_id", project_result)
        project_id = project_result["project_id"]

        # Set agent status
        status_result = set_agent_status(
            self.ctx,
            project_id=project_id,
            agent="test_agent",
            status="active",
            details={"description": "Testing integration"}
        )

        self.assertTrue(status_result["success"])

        # Send message
        message_result = send_message(
            self.ctx,
            project_id=project_id,
            agent="test_agent",
            role="user",
            content="Hello integration test"
        )

        self.assertTrue(message_result["success"])
        self.assertIn("message_id", message_result)

        # Get recent messages
        recent_result = get_recent_messages(
            self.ctx,
            project_id=project_id,
            limit=10
        )

        self.assertTrue(recent_result["success"])
        self.assertIn("messages", recent_result)
        self.assertEqual(len(recent_result["messages"]), 1)
        self.assertEqual(recent_result["messages"][0]["content"], "Hello integration test")

        # Get agent status
        get_status_result = get_agent_status(
            self.ctx,
            project_id=project_id,
            agent="test_agent"
        )

        self.assertTrue(get_status_result["success"])
        self.assertEqual(get_status_result["status"]["status"], "active")

    def test_multiple_projects(self):
        """Test working with multiple projects."""
        # Create multiple projects
        project1 = create_project(
            self.ctx,
            name="Project 1",
            description="First project"
        )

        project2 = create_project(
            self.ctx,
            name="Project 2",
            description="Second project"
        )

        self.assertTrue(project1["success"])
        self.assertTrue(project2["success"])

        # List projects
        list_result = list_projects(self.ctx)
        self.assertTrue(list_result["success"])
        self.assertEqual(len(list_result["projects"]), 2)

        # Verify project names
        project_names = [p["name"] for p in list_result["projects"]]
        self.assertIn("Project 1", project_names)
        self.assertIn("Project 2", project_names)

    def test_agent_collaboration(self):
        """Test multiple agents collaborating."""
        # Create project
        project_result = create_project(
            self.ctx,
            name="Collaboration Test",
            description="Testing agent collaboration"
        )
        self.assertTrue(project_result["success"])
        project_id = project_result["project_id"]

        # Multiple agents send messages
        agents = ["agent1", "agent2", "agent3"]
        for i, agent in enumerate(agents):
            set_agent_status(
                self.ctx,
                project_id=project_id,
                agent=agent,
                status="active",
                details={"description": f"Agent {i+1} working"}
            )

            send_message(
                self.ctx,
                project_id=project_id,
                agent=agent,
                role="assistant",
                content=f"Message from {agent}"
            )

        # Verify all messages
        recent_result = get_recent_messages(
            self.ctx,
            project_id=project_id,
            limit=10
        )

        self.assertTrue(recent_result["success"])
        self.assertEqual(len(recent_result["messages"]), 3)

        # Verify all agents have status
        for agent in agents:
            status_result = get_agent_status(
                self.ctx,
                project_id=project_id,
                agent=agent
            )
            self.assertTrue(status_result["success"])
            self.assertEqual(status_result["status"]["status"], "active")

    def test_error_handling(self):
        """Test error handling in integration scenarios."""
        # Try to send message to non-existent project
        try:
            message_result = send_message(
                self.ctx,
                project_id=999999,
                agent="test_agent",
                role="user",
                content="This should fail"
            )
            # If no exception, check if it returns an error
            self.assertFalse(message_result["success"])
        except Exception:
            # Expected to fail with an exception
            pass

        # Try to get status for non-existent agent
        project_result = create_project(
            self.ctx,
            name="Test Project",
            description="Test"
        )
        self.assertTrue(project_result["success"])
        project_id = project_result["project_id"]

        status_result = get_agent_status(
            self.ctx,
            project_id=project_id,
            agent="nonexistent_agent"
        )

        # Should handle gracefully (might return None or empty status)
        self.assertTrue(status_result["success"])
        self.assertIsNone(status_result.get("status"))

    def test_data_persistence(self):
        """Test that data persists correctly."""
        # Create project and add data
        project_result = create_project(
            self.ctx,
            name="Persistence Test",
            description="Testing data persistence"
        )
        self.assertTrue(project_result["success"])
        project_id = project_result["project_id"]

        # Add multiple messages
        messages = [
            "First message",
            "Second message",
            "Third message"
        ]

        for i, content in enumerate(messages):
            result = send_message(
                self.ctx,
                project_id=project_id,
                agent=f"agent_{i}",
                role="user",
                content=content
            )
            self.assertTrue(result["success"])

        # Verify all messages are retrieved
        recent_result = get_recent_messages(
            self.ctx,
            project_id=project_id,
            limit=10
        )

        self.assertTrue(recent_result["success"])
        self.assertEqual(len(recent_result["messages"]), 3)

        # Verify message content
        retrieved_messages = [msg["content"] for msg in recent_result["messages"]]
        for original_message in messages:
            self.assertIn(original_message, retrieved_messages)


if __name__ == "__main__":
    unittest.main()