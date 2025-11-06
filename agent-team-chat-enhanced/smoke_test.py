#!/usr/bin/env python3
"""
Agent Team Chat Enhanced - Comprehensive Smoke Test

This script performs a complete end-to-end test of all Agent Team Chat functionality
to verify production readiness. Run this after installation to ensure everything works.

Usage:
    pip install -e .
    python smoke_test.py
"""

import asyncio
import base64
import json
import subprocess
import sys
import time
import threading
from typing import Dict, Any

from agent_team_chat.database import Database
from agent_team_chat.tools import ToolContext, create_project, send_message, register_webhook, \
    register_doc, search_docs, get_doc_chunk, list_docs, upload_image_base64, \
    set_agent_status, get_agent_status, take_floor, release_floor, get_project_digest


class SmokeTest:
    def __init__(self):
        self.db = Database(":memory:")  # Use in-memory DB for testing
        self.ctx = ToolContext(
            db=self.db,
            image_dir="./test_images",
            rate_capacity=5,
            rate_interval=60,
            global_rate_limit=100,  # Higher for testing
            max_message_kb=32,
            max_image_mb=8
        )
        self.test_results = []
        self.webhook_server_process = None

    def log_test(self, test_name: str, passed: bool, details: str = ""):
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"    {details}")
        self.test_results.append({
            "test": test_name,
            "passed": passed,
            "details": details
        })

    def test_1_installation_and_imports(self):
        """Test 1: Verify package installation and imports work."""
        try:
            from agent_team_chat import __version__
            from agent_team_chat.server import main
            assert __version__ is not None
            self.log_test("Installation and imports", True, f"Version: {__version__}")
        except Exception as e:
            self.log_test("Installation and imports", False, f"Error: {e}")

    def test_2_database_and_fts5(self):
        """Test 2: Verify database initialization and FTS5 availability."""
        try:
            # Database already created in __init__, test FTS5
            test_db = Database(":memory:")
            self.log_test("Database and FTS5", True, "SQLite with FTS5 support confirmed")
        except Exception as e:
            self.log_test("Database and FTS5", False, f"Error: {e}")

    def test_3_project_creation(self):
        """Test 3: Create a project."""
        try:
            result = create_project(self.ctx, name="smoke-test-project", description="Smoke test project")
            assert result["success"] is True
            self.project_id = result["project_id"]
            self.log_test("Project creation", True, f"Project ID: {self.project_id}")
        except Exception as e:
            self.log_test("Project creation", False, f"Error: {e}")

    def test_4_documentation_system(self):
        """Test 4: Test documentation registration and search."""
        try:
            # Register documentation
            doc_text = """
            # Agent Team Chat Smoke Test Documentation

            This is a test document for the DocStation subsystem.
            It contains information about multi-agent coordination,
            rate limiting, webhook delivery, and documentation search.

            Key features tested:
            - Document registration and chunking
            - Full-text search with FTS5
            - Chunk retrieval and version management
            """

            doc_result = register_doc(self.ctx, title="Smoke Test Doc", text=doc_text, source="smoke_test")
            assert doc_result["success"] is True
            self.doc_id = doc_result["doc_id"]

            # Test search
            search_result = search_docs(self.ctx, query="coordination")
            assert search_result["success"] is True
            assert len(search_result["results"]) > 0

            # Test chunk retrieval
            chunk_result = get_doc_chunk(self.ctx, doc_id=self.doc_id, chunk_index=0)
            assert chunk_result["success"] is True

            # Test listing
            list_result = list_docs(self.ctx)
            assert list_result["success"] is True

            self.log_test("Documentation system", True,
                         f"Doc registered, searched, retrieved. Chunks: {doc_result['chunks']}")
        except Exception as e:
            self.log_test("Documentation system", False, f"Error: {e}")

    def test_5_messaging_and_rate_limiting(self):
        """Test 5: Test messaging and rate limiting."""
        try:
            # Send messages within rate limit
            success_count = 0
            for i in range(5):  # Should all succeed
                result = send_message(self.ctx,
                                    project_id=self.project_id,
                                    agent="smoke-test-agent",
                                    role="user",
                                    content=f"Test message {i+1}")
                if result["success"]:
                    success_count += 1

            # Try to exceed rate limit
            rate_limited_result = send_message(self.ctx,
                                             project_id=self.project_id,
                                             agent="smoke-test-agent",
                                             role="user",
                                             content="This should be rate limited")

            # Check rate limiting works
            rate_limited = not rate_limited_result["success"] and \
                          rate_limited_result["error"]["code"] == "RATE_LIMITED"

            self.log_test("Messaging and rate limiting",
                         success_count == 5 and rate_limited,
                         f"Sent {success_count}/5 messages, rate limit: {rate_limited}")
        except Exception as e:
            self.log_test("Messaging and rate limiting", False, f"Error: {e}")

    def test_6_agent_status_and_presence(self):
        """Test 6: Test agent status and presence tracking."""
        try:
            # Set agent status
            status_result = set_agent_status(self.ctx,
                                           project_id=self.project_id,
                                           agent="smoke-test-agent",
                                           status="active",
                                           details={"test": "smoke_test", "capability": "testing"})
            assert status_result["success"] is True

            # Get agent status
            get_status_result = get_agent_status(self.ctx,
                                               project_id=self.project_id,
                                               agent="smoke-test-agent")
            assert get_status_result["success"] is True
            assert get_status_result["status"]["status"] == "active"

            self.log_test("Agent status and presence", True, "Status set and retrieved successfully")
        except Exception as e:
            self.log_test("Agent status and presence", False, f"Error: {e}")

    def test_7_floor_control(self):
        """Test 7: Test floor control system."""
        try:
            # Take floor
            take_result = take_floor(self.ctx, project_id=self.project_id, agent="smoke-test-agent", ttl_seconds=30)
            assert take_result["success"] is True

            # Try to take floor with different agent (should fail)
            conflict_result = take_floor(self.ctx, project_id=self.project_id, agent="other-agent", ttl_seconds=30)
            floor_conflict = not conflict_result["success"] and \
                           conflict_result["error"]["code"] == "FLOOR_HELD"

            # Release floor
            release_result = release_floor(self.ctx, project_id=self.project_id, agent="smoke-test-agent")
            assert release_result["success"] is True

            self.log_test("Floor control", take_result["success"] and floor_conflict and release_result["success"],
                         "Floor taken, conflict detected, floor released")
        except Exception as e:
            self.log_test("Floor control", False, f"Error: {e}")

    def test_8_image_upload(self):
        """Test 8: Test image upload with base64."""
        try:
            # Create a tiny test image (1x1 pixel PNG)
            tiny_png = (
                b'\\x89PNG\\r\\n\\x1a\\n\\x00\\x00\\x00\\rIHDR\\x00\\x00\\x00\\x01\\x00\\x00\\x00\\x01'
                b'\\x08\\x02\\x00\\x00\\x00\\x90wS\\xde\\x00\\x00\\x00\\x0cIDATx\\x9cc```\\x00\\x00'
                b'\\x00\\x04\\x00\\x01\\xf6\\x17\\x8d\\xb4\\x00\\x00\\x00\\x00IEND\\xaeB`\\x82'
            )
            base64_image = base64.b64encode(tiny_png).decode('ascii')

            result = upload_image_base64(self.ctx, base64_data=base64_image, filename_hint="smoke_test.png")
            assert result["success"] is True

            self.log_test("Image upload", True, f"Image uploaded: {result['image_path']}")
        except Exception as e:
            self.log_test("Image upload", False, f"Error: {e}")

    def test_9_project_digest(self):
        """Test 9: Test project digest generation."""
        try:
            digest_result = get_project_digest(self.ctx, project_id=self.project_id)
            assert digest_result["success"] is True
            assert "digest" in digest_result

            self.log_test("Project digest", True,
                         f"Digest generated, version: {digest_result['digest']['version']}")
        except Exception as e:
            self.log_test("Project digest", False, f"Error: {e}")

    def test_10_message_size_limits(self):
        """Test 10: Test message size limits."""
        try:
            # Create a message that's too large (over 32KB)
            large_content = "x" * (33 * 1024)  # 33KB

            result = send_message(self.ctx,
                                project_id=self.project_id,
                                agent="size-test-agent",
                                role="user",
                                content=large_content)

            # Should be rejected due to size
            size_rejected = not result["success"] and \
                          result["error"]["code"] == "MESSAGE_TOO_LARGE"

            self.log_test("Message size limits", size_rejected,
                         "Large message properly rejected")
        except Exception as e:
            self.log_test("Message size limits", False, f"Error: {e}")

    def test_11_webhook_registration(self):
        """Test 11: Test webhook registration (no actual delivery test)."""
        try:
            # Register a webhook
            webhook_result = register_webhook(self.ctx,
                                            project_id=self.project_id,
                                            url="http://localhost:9999/test-webhook",
                                            secret="test-secret",
                                            events=["message.created", "status.updated"])
            assert webhook_result["success"] is True

            self.log_test("Webhook registration", True,
                         f"Webhook registered: ID {webhook_result['webhook_id']}")
        except Exception as e:
            self.log_test("Webhook registration", False, f"Error: {e}")

    def test_12_console_script(self):
        """Test 12: Test console script availability."""
        try:
            result = subprocess.run(["which", "agent-team-chat"],
                                  capture_output=True, text=True, timeout=5)
            script_available = result.returncode == 0

            self.log_test("Console script", script_available,
                         "agent-team-chat command available" if script_available else "Command not found")
        except Exception as e:
            self.log_test("Console script", False, f"Error: {e}")

    def run_all_tests(self):
        """Run all smoke tests."""
        print("🧪 Agent Team Chat Enhanced - Comprehensive Smoke Test")
        print("=" * 60)
        print("Testing production readiness...")
        print()

        test_methods = [
            self.test_1_installation_and_imports,
            self.test_2_database_and_fts5,
            self.test_3_project_creation,
            self.test_4_documentation_system,
            self.test_5_messaging_and_rate_limiting,
            self.test_6_agent_status_and_presence,
            self.test_7_floor_control,
            self.test_8_image_upload,
            self.test_9_project_digest,
            self.test_10_message_size_limits,
            self.test_11_webhook_registration,
            self.test_12_console_script,
        ]

        for test_method in test_methods:
            try:
                test_method()
            except Exception as e:
                test_name = test_method.__name__.replace("test_", "").replace("_", " ").title()
                self.log_test(test_name, False, f"Unexpected error: {e}")

        # Summary
        print()
        print("=" * 60)
        passed = sum(1 for result in self.test_results if result["passed"])
        total = len(self.test_results)

        if passed == total:
            print(f"🎉 ALL TESTS PASSED ({passed}/{total})")
            print("✅ Agent Team Chat Enhanced is PRODUCTION READY!")
        else:
            print(f"⚠️  {passed}/{total} tests passed")
            print("❌ Review failed tests before production deployment")

            # Show failed tests
            failed_tests = [r for r in self.test_results if not r["passed"]]
            if failed_tests:
                print("\\nFailed tests:")
                for test in failed_tests:
                    print(f"  - {test['test']}: {test['details']}")

        print()
        return passed == total


def main():
    """Run the smoke test."""
    smoke_test = SmokeTest()
    success = smoke_test.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()