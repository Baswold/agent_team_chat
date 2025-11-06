"""
Comprehensive tests for MCP tools functionality.
"""
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from agent_team_chat.tools import (
    ToolContext,
    create_project,
    send_message,
    get_recent_messages,
    set_agent_status,
    get_agent_status,
    take_floor,
    release_floor,
    register_webhook,
    list_webhooks,
    remove_webhook,
    upload_image,
    search_messages,
    get_project_digest,
    list_projects,
)
from agent_team_chat.database import Database
from agent_team_chat.rate_limiter import RateLimiter


class TestToolsComprehensive(unittest.TestCase):
    """Test MCP tools comprehensively."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.image_dir = os.path.join(self.temp_dir, "images")
        os.makedirs(self.image_dir, exist_ok=True)

        # Create context
        self.db = Database(":memory:")
        self.rate_limiter = RateLimiter(self.db, capacity=10, interval_seconds=60)
        self.context = ToolContext(
            db=self.db,
            rate_limiter=self.rate_limiter,
            image_dir=self.image_dir,
            global_rate_limit=100
        )

    def tearDown(self):
        """Clean up test environment."""
        pass  # Database uses :memory: so no cleanup needed

    def test_create_project_tool(self):
        """Test create_project tool."""
        result = create_project({
            "name": "Test Project",
            "description": "A test project"
        }, self.context)

        self.assertIsInstance(result, dict)
        self.assertIn("project_id", result)
        self.assertEqual(result["name"], "Test Project")

    def test_send_message_tool(self):
        """Test send_message tool."""
        # First create a project
        project_result = create_project({
            "name": "Test",
            "description": "Test"
        }, self.context)
        project_id = project_result["project_id"]

        # Send message
        result = send_message({
            "project_id": project_id,
            "role": "user",
            "content": "Hello world",
            "agent_id": "test_agent"
        }, self.context)

        self.assertIsInstance(result, dict)
        self.assertIn("message_id", result)
        self.assertEqual(result["content"], "Hello world")

    def test_rate_limiting_enforcement(self):
        """Test rate limiting is enforced."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Send messages rapidly
        success_count = 0
        rate_limited_count = 0

        for i in range(15):  # More than rate limit
            try:
                result = send_message({
                    "project_id": project_id,
                    "role": "user",
                    "content": f"Message {i}",
                    "agent_id": "test_agent"
                }, self.context)
                if "message_id" in result:
                    success_count += 1
            except Exception as e:
                if "rate" in str(e).lower():
                    rate_limited_count += 1

        # Should have some rate limiting
        self.assertGreater(rate_limited_count, 0)

    def test_agent_status_tools(self):
        """Test agent status management tools."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Set agent status
        set_result = set_agent_status({
            "project_id": project_id,
            "agent_id": "test_agent",
            "status": "active",
            "description": "Working on tasks"
        }, self.context)

        self.assertIsInstance(set_result, dict)
        self.assertEqual(set_result["status"], "active")

        # Get agent status
        get_result = get_agent_status({
            "project_id": project_id,
            "agent_id": "test_agent"
        }, self.context)

        self.assertEqual(get_result["status"], "active")
        self.assertEqual(get_result["description"], "Working on tasks")

    def test_floor_control_tools(self):
        """Test floor control tools."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Take floor
        take_result = take_floor({
            "project_id": project_id,
            "agent_id": "agent1"
        }, self.context)

        self.assertTrue(take_result["acquired"])

        # Try to take floor with different agent (should fail)
        take_result2 = take_floor({
            "project_id": project_id,
            "agent_id": "agent2"
        }, self.context)

        self.assertFalse(take_result2["acquired"])

        # Release floor
        release_result = release_floor({
            "project_id": project_id,
            "agent_id": "agent1"
        }, self.context)

        self.assertTrue(release_result["released"])

    def test_webhook_tools(self):
        """Test webhook management tools."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Register webhook
        register_result = register_webhook({
            "project_id": project_id,
            "url": "https://example.com/webhook",
            "events": ["message.created"],
            "secret": "test_secret"
        }, self.context)

        self.assertIn("webhook_id", register_result)
        webhook_id = register_result["webhook_id"]

        # List webhooks
        list_result = list_webhooks({
            "project_id": project_id
        }, self.context)

        self.assertEqual(len(list_result["webhooks"]), 1)
        self.assertEqual(list_result["webhooks"][0]["url"], "https://example.com/webhook")

        # Remove webhook
        remove_result = remove_webhook({
            "project_id": project_id,
            "webhook_id": webhook_id
        }, self.context)

        self.assertTrue(remove_result["removed"])

    def test_image_upload_tool(self):
        """Test image upload tool."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Create a test image file
        test_image_path = os.path.join(self.temp_dir, "test.png")
        with open(test_image_path, "wb") as f:
            f.write(b"fake_png_data")

        # Upload image
        upload_result = upload_image({
            "project_id": project_id,
            "image_path": test_image_path,
            "agent_id": "test_agent"
        }, self.context)

        self.assertIn("image_id", upload_result)
        self.assertIn("url", upload_result)

    def test_search_tools(self):
        """Test search functionality."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Add some messages
        send_message({
            "project_id": project_id,
            "role": "user",
            "content": "Hello world",
            "agent_id": "agent1"
        }, self.context)

        send_message({
            "project_id": project_id,
            "role": "assistant",
            "content": "Hi there!",
            "agent_id": "agent2"
        }, self.context)

        # Search messages
        search_result = search_messages({
            "project_id": project_id,
            "query": "hello"
        }, self.context)

        self.assertGreater(len(search_result["results"]), 0)
        self.assertIn("hello", search_result["results"][0]["content"].lower())

    def test_get_recent_messages_tool(self):
        """Test get_recent_messages tool."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Add messages
        for i in range(5):
            send_message({
                "project_id": project_id,
                "role": "user",
                "content": f"Message {i}",
                "agent_id": "test_agent"
            }, self.context)

        # Get recent messages
        recent_result = get_recent_messages({
            "project_id": project_id,
            "limit": 3
        }, self.context)

        self.assertEqual(len(recent_result["messages"]), 3)

    def test_project_digest_tool(self):
        """Test project digest tool."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Add some activity
        send_message({
            "project_id": project_id,
            "role": "user",
            "content": "Test message",
            "agent_id": "agent1"
        }, self.context)

        # Get digest
        digest_result = get_project_digest({
            "project_id": project_id
        }, self.context)

        self.assertIn("summary", digest_result)
        self.assertIn("last_updated", digest_result)

    def test_list_projects_tool(self):
        """Test list_projects tool."""
        # Create multiple projects
        create_project({"name": "Project 1", "description": "First"}, self.context)
        create_project({"name": "Project 2", "description": "Second"}, self.context)

        # List projects
        list_result = list_projects({}, self.context)

        self.assertEqual(len(list_result["projects"]), 2)
        project_names = [p["name"] for p in list_result["projects"]]
        self.assertIn("Project 1", project_names)
        self.assertIn("Project 2", project_names)

    def test_error_handling(self):
        """Test error handling in tools."""
        # Test with invalid project ID
        try:
            send_message({
                "project_id": 999999,
                "role": "user",
                "content": "Test",
                "agent_id": "agent1"
            }, self.context)
            self.fail("Expected error for invalid project")
        except Exception as e:
            self.assertIn("project", str(e).lower())

    @patch('agent_team_chat.tools._dispatch_async')
    def test_webhook_dispatching(self, mock_dispatch):
        """Test webhook event dispatching."""
        # Create project
        project_result = create_project({"name": "Test", "description": "Test"}, self.context)
        project_id = project_result["project_id"]

        # Register webhook
        register_webhook({
            "project_id": project_id,
            "url": "https://example.com/webhook",
            "events": ["message.created"],
            "secret": "test_secret"
        }, self.context)

        # Send message (should trigger webhook)
        send_message({
            "project_id": project_id,
            "role": "user",
            "content": "Test message",
            "agent_id": "agent1"
        }, self.context)

        # Verify webhook was called
        mock_dispatch.assert_called()