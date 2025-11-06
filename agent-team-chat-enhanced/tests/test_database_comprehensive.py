"""
Comprehensive tests for database functionality.
"""
import os
import tempfile
import unittest
from unittest.mock import patch

from agent_team_chat.database import Database


class TestDatabaseComprehensive(unittest.TestCase):
    """Test database operations comprehensively."""

    def setUp(self):
        """Set up test database."""
        self.temp_dir = tempfile.mkdtemp()
        self.db = Database(":memory:")

    def tearDown(self):
        """Clean up test database."""
        pass  # Database uses :memory: so no cleanup needed

    def test_project_lifecycle(self):
        """Test complete project lifecycle."""
        # Create project
        project_id = self.db.create_project("Test Project", "A test project")
        self.assertIsInstance(project_id, int)

        # Get project
        project = self.db.get_project(project_id)
        self.assertEqual(project["name"], "Test Project")
        self.assertEqual(project["description"], "A test project")

        # List projects
        projects = self.db.list_projects()
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0]["id"], project_id)

    def test_message_operations(self):
        """Test message creation and retrieval."""
        project_id = self.db.create_project("Test", "Test")

        # Add message
        message_id = self.db.add_message(
            project_id=project_id,
            role="user",
            content="Hello world",
            agent_id="test_agent",
            floor_acquired=False
        )
        self.assertIsInstance(message_id, int)

        # Get recent messages
        messages = self.db.get_recent_messages(project_id, limit=10)
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["content"], "Hello world")
        self.assertEqual(messages[0]["role"], "user")
        self.assertEqual(messages[0]["agent_id"], "test_agent")

    def test_agent_status_management(self):
        """Test agent status setting and retrieval."""
        project_id = self.db.create_project("Test", "Test")

        # Set agent status
        self.db.set_agent_status(
            project_id=project_id,
            agent_id="test_agent",
            status="active",
            description="Working on NLP"
        )

        # Get agent status
        status = self.db.get_agent_status(project_id, "test_agent")
        self.assertEqual(status["status"], "active")
        self.assertEqual(status["description"], "Working on NLP")

    def test_floor_control(self):
        """Test floor control mechanism."""
        project_id = self.db.create_project("Test", "Test")

        # Take floor
        success = self.db.take_floor(project_id, "agent1")
        self.assertTrue(success)

        # Try to take floor again (should fail)
        success = self.db.take_floor(project_id, "agent2")
        self.assertFalse(success)

        # Release floor
        success = self.db.release_floor(project_id, "agent1")
        self.assertTrue(success)

        # Now agent2 can take floor
        success = self.db.take_floor(project_id, "agent2")
        self.assertTrue(success)

    def test_webhook_management(self):
        """Test webhook registration and management."""
        project_id = self.db.create_project("Test", "Test")

        # Register webhook
        webhook_id = self.db.register_webhook(
            project_id=project_id,
            url="https://example.com/webhook",
            events=["message.created", "agent.status_changed"],
            secret="test_secret"
        )
        self.assertIsInstance(webhook_id, int)

        # List webhooks
        webhooks = self.db.list_webhooks(project_id)
        self.assertEqual(len(webhooks), 1)
        self.assertEqual(webhooks[0]["url"], "https://example.com/webhook")
        self.assertEqual(webhooks[0]["events"], ["message.created", "agent.status_changed"])

        # Remove webhook
        success = self.db.remove_webhook(project_id, webhook_id)
        self.assertTrue(success)

        # Verify removal
        webhooks = self.db.list_webhooks(project_id)
        self.assertEqual(len(webhooks), 0)

    def test_image_storage(self):
        """Test image storage functionality."""
        project_id = self.db.create_project("Test", "Test")

        # Store image
        image_id = self.db.store_image(
            project_id=project_id,
            filename="test.png",
            data=b"fake_image_data"
        )
        self.assertIsInstance(image_id, int)

        # Retrieve image
        image_data = self.db.get_image(image_id)
        self.assertEqual(image_data["filename"], "test.png")
        self.assertEqual(image_data["data"], b"fake_image_data")

    def test_search_messages(self):
        """Test message searching functionality."""
        project_id = self.db.create_project("Test", "Test")

        # Add multiple messages
        self.db.add_message(project_id, "user", "Hello world", "agent1")
        self.db.add_message(project_id, "assistant", "Hi there!", "agent2")
        self.db.add_message(project_id, "user", "How are you?", "agent1")

        # Search messages
        results = self.db.search_messages(project_id, "hello")
        self.assertEqual(len(results), 1)
        self.assertIn("Hello world", results[0]["content"])

        # Search with different term
        results = self.db.search_messages(project_id, "agent1")
        self.assertEqual(len(results), 2)

    def test_project_digest(self):
        """Test project digest generation."""
        project_id = self.db.create_project("Test", "Test")

        # Add some messages
        self.db.add_message(project_id, "user", "First message", "agent1")
        self.db.add_message(project_id, "assistant", "Second message", "agent2")

        # Get digest
        digest = self.db.get_project_digest(project_id)
        self.assertIsInstance(digest, dict)
        self.assertIn("summary", digest)
        self.assertIn("last_updated", digest)

    def test_database_error_handling(self):
        """Test database error handling."""
        # Test with non-existent project
        project = self.db.get_project(999999)
        self.assertIsNone(project)

        # Test with invalid webhook removal
        success = self.db.remove_webhook(1, 999999)
        self.assertFalse(success)

    def test_concurrent_floor_control(self):
        """Test floor control under concurrent conditions."""
        project_id = self.db.create_project("Test", "Test")

        # Simulate concurrent floor requests
        agent1_success = self.db.take_floor(project_id, "agent1")
        agent2_success = self.db.take_floor(project_id, "agent2")

        # Only one should succeed
        self.assertTrue(agent1_success != agent2_success)

    def test_activity_tracking(self):
        """Test project activity tracking."""
        project_id = self.db.create_project("Test", "Test")

        # Add some activity
        self.db.add_message(project_id, "user", "Test message", "agent1")
        self.db.set_agent_status(project_id, "agent1", "active", "Working")

        # Get activity
        activity = self.db.get_project_activity(project_id, hours=24)
        self.assertIsInstance(activity, dict)
        self.assertIn("message_count", activity)
        self.assertIn("active_agents", activity)