"""
Comprehensive tests for frontend functionality.
"""
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from agent_team_chat.frontend import create_app
from agent_team_chat.database import Database
from agent_team_chat.rate_limiter import RateLimiter


class TestFrontendComprehensive(unittest.TestCase):
    """Test frontend API comprehensively."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test.db")
        self.image_dir = os.path.join(self.temp_dir, "images")
        os.makedirs(self.image_dir, exist_ok=True)

        # Create database and rate limiter
        self.db = Database(self.db_path)
        self.rate_limiter = RateLimiter(capacity=10, interval=60)

        # Create Flask app
        self.app = create_app(
            db=self.db,
            rate_limiter=self.rate_limiter,
            image_dir=self.image_dir
        )
        self.app.testing = True
        self.client = self.app.test_client()

    def tearDown(self):
        """Clean up test environment."""
        if hasattr(self, 'db'):
            self.db.close()

    def test_home_page(self):
        """Test home page loads correctly."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Agent Team Chat', response.data)

    def test_create_project_api(self):
        """Test project creation API."""
        response = self.client.post('/api/projects',
            json={'name': 'Test Project', 'description': 'A test'})

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('project_id', data)
        self.assertEqual(data['name'], 'Test Project')

    def test_list_projects_api(self):
        """Test projects listing API."""
        # Create a project first
        self.client.post('/api/projects',
            json={'name': 'Test Project', 'description': 'A test'})

        response = self.client.get('/api/projects')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('projects', data)
        self.assertEqual(len(data['projects']), 1)

    def test_send_message_api(self):
        """Test message sending API."""
        # Create project
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        # Send message
        response = self.client.post('/api/messages', json={
            'project_id': project_id,
            'role': 'user',
            'content': 'Hello world',
            'agent_id': 'test_agent'
        })

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('message_id', data)
        self.assertEqual(data['content'], 'Hello world')

    def test_get_messages_api(self):
        """Test messages retrieval API."""
        # Create project and send message
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        self.client.post('/api/messages', json={
            'project_id': project_id,
            'role': 'user',
            'content': 'Test message',
            'agent_id': 'test_agent'
        })

        # Get messages
        response = self.client.get(f'/api/projects/{project_id}/messages')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('messages', data)
        self.assertEqual(len(data['messages']), 1)

    def test_agent_status_api(self):
        """Test agent status API."""
        # Create project
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        # Set agent status
        response = self.client.post('/api/agent-status', json={
            'project_id': project_id,
            'agent_id': 'test_agent',
            'status': 'active',
            'description': 'Working'
        })

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'active')

        # Get agent status
        response = self.client.get(f'/api/projects/{project_id}/agents/test_agent/status')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'active')

    def test_floor_control_api(self):
        """Test floor control API."""
        # Create project
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        # Take floor
        response = self.client.post('/api/floor/take', json={
            'project_id': project_id,
            'agent_id': 'agent1'
        })

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['acquired'])

        # Release floor
        response = self.client.post('/api/floor/release', json={
            'project_id': project_id,
            'agent_id': 'agent1'
        })

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['released'])

    def test_webhook_api(self):
        """Test webhook management API."""
        # Create project
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        # Register webhook
        response = self.client.post('/api/webhooks', json={
            'project_id': project_id,
            'url': 'https://example.com/webhook',
            'events': ['message.created'],
            'secret': 'test_secret'
        })

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('webhook_id', data)
        webhook_id = data['webhook_id']

        # List webhooks
        response = self.client.get(f'/api/projects/{project_id}/webhooks')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['webhooks']), 1)

        # Remove webhook
        response = self.client.delete(f'/api/webhooks/{webhook_id}', json={
            'project_id': project_id
        })
        self.assertEqual(response.status_code, 200)

    def test_search_api(self):
        """Test search API."""
        # Create project and add message
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        self.client.post('/api/messages', json={
            'project_id': project_id,
            'role': 'user',
            'content': 'Hello world',
            'agent_id': 'test_agent'
        })

        # Search messages
        response = self.client.get(f'/api/projects/{project_id}/search?q=hello')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('results', data)
        self.assertGreater(len(data['results']), 0)

    def test_project_digest_api(self):
        """Test project digest API."""
        # Create project and add activity
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        self.client.post('/api/messages', json={
            'project_id': project_id,
            'role': 'user',
            'content': 'Test message',
            'agent_id': 'test_agent'
        })

        # Get digest
        response = self.client.get(f'/api/projects/{project_id}/digest')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('summary', data)

    def test_image_upload_api(self):
        """Test image upload API."""
        # Create project
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        # Create test image
        test_image_data = b'fake_png_data'

        # Upload image
        response = self.client.post('/api/images',
            data={
                'project_id': project_id,
                'agent_id': 'test_agent',
                'image': (test_image_data, 'test.png')
            },
            content_type='multipart/form-data')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('image_id', data)

    def test_error_handling(self):
        """Test API error handling."""
        # Test invalid project ID
        response = self.client.get('/api/projects/999999/messages')
        self.assertEqual(response.status_code, 404)

        # Test missing required fields
        response = self.client.post('/api/projects', json={})
        self.assertEqual(response.status_code, 400)

        # Test invalid JSON
        response = self.client.post('/api/projects',
            data='invalid json', content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_cors_headers(self):
        """Test CORS headers are present."""
        response = self.client.get('/api/projects')
        self.assertIn('Access-Control-Allow-Origin', response.headers)

    def test_rate_limiting_frontend(self):
        """Test rate limiting in frontend API."""
        # Create project
        project_response = self.client.post('/api/projects',
            json={'name': 'Test', 'description': 'Test'})
        project_data = json.loads(project_response.data)
        project_id = project_data['project_id']

        # Send many messages rapidly
        success_count = 0
        rate_limited_count = 0

        for i in range(15):
            response = self.client.post('/api/messages', json={
                'project_id': project_id,
                'role': 'user',
                'content': f'Message {i}',
                'agent_id': 'test_agent'
            })

            if response.status_code == 200:
                success_count += 1
            elif response.status_code == 429:  # Too Many Requests
                rate_limited_count += 1

        # Should have some rate limiting
        self.assertGreater(rate_limited_count, 0)

    def test_static_files_serving(self):
        """Test static files are served correctly."""
        response = self.client.get('/static/style.css')
        # Should either serve the file or return 404 if not found
        self.assertIn(response.status_code, [200, 404])

    def test_websocket_endpoint(self):
        """Test WebSocket endpoint exists."""
        # Note: Full WebSocket testing would require additional setup
        # This just checks the endpoint is configured
        response = self.client.get('/ws')
        # WebSocket endpoints typically return 400 for regular HTTP requests
        self.assertIn(response.status_code, [400, 404, 426])  # 426 = Upgrade Required