"""
Configuration management with environment variables and defaults.
"""
import os
from typing import Any, Dict, Optional


class Config:
    """Configuration management for Agent Team Chat."""

    # Database settings
    DB_PATH = os.getenv("ATC_DB_PATH", os.path.join(os.getcwd(), "agent-team-chat-enhanced", "data.db"))
    IMAGE_DIR = os.getenv("ATC_IMAGE_DIR", os.path.join(os.getcwd(), "agent-team-chat-enhanced", "images"))

    # Rate limiting
    RATE_LIMIT_CAPACITY = int(os.getenv("ATC_RATE_LIMIT_CAPACITY", "5"))
    RATE_LIMIT_INTERVAL = int(os.getenv("ATC_RATE_LIMIT_INTERVAL", "60"))
    GLOBAL_RATE_LIMIT = int(os.getenv("ATC_GLOBAL_RATE_LIMIT", "60"))

    # Message limits
    MAX_MESSAGE_KB = int(os.getenv("ATC_MAX_MESSAGE_KB", "32"))
    MAX_IMAGE_MB = int(os.getenv("ATC_MAX_IMAGE_MB", "8"))

    # Performance settings
    DB_CACHE_SIZE = int(os.getenv("ATC_DB_CACHE_SIZE", "10000"))
    DB_MMAP_SIZE = int(os.getenv("ATC_DB_MMAP_SIZE", "268435456"))  # 256MB
    ENABLE_PERFORMANCE_MONITORING = os.getenv("ATC_ENABLE_PERF_MONITORING", "true").lower() == "true"

    # Logging
    LOG_LEVEL = os.getenv("ATC_LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("ATC_LOG_FILE", None)

    # Webhook settings
    WEBHOOK_TIMEOUT = int(os.getenv("ATC_WEBHOOK_TIMEOUT", "30"))
    WEBHOOK_RETRY_COUNT = int(os.getenv("ATC_WEBHOOK_RETRY_COUNT", "3"))

    # Feature flags
    ENABLE_ENHANCED_TOOLS = os.getenv("ATC_ENABLE_ENHANCED_TOOLS", "true").lower() == "true"
    ENABLE_CHAT_IMPROVEMENTS = os.getenv("ATC_ENABLE_CHAT_IMPROVEMENTS", "true").lower() == "true"
    ENABLE_ANALYTICS = os.getenv("ATC_ENABLE_ANALYTICS", "true").lower() == "true"

    @classmethod
    def get_dict(cls) -> Dict[str, Any]:
        """Get all configuration as a dictionary."""
        return {
            attr: getattr(cls, attr)
            for attr in dir(cls)
            if not attr.startswith('_') and not callable(getattr(cls, attr))
        }

    @classmethod
    def validate(cls) -> Dict[str, str]:
        """Validate configuration and return any errors."""
        errors = {}

        # Check required directories
        if not os.path.exists(os.path.dirname(cls.DB_PATH)):
            errors["DB_PATH"] = f"Database directory does not exist: {os.path.dirname(cls.DB_PATH)}"

        if not os.path.exists(cls.IMAGE_DIR):
            try:
                os.makedirs(cls.IMAGE_DIR, exist_ok=True)
            except Exception as e:
                errors["IMAGE_DIR"] = f"Cannot create image directory: {e}"

        # Validate numeric ranges
        if cls.RATE_LIMIT_CAPACITY < 1:
            errors["RATE_LIMIT_CAPACITY"] = "Must be at least 1"

        if cls.RATE_LIMIT_INTERVAL < 1:
            errors["RATE_LIMIT_INTERVAL"] = "Must be at least 1 second"

        if cls.MAX_MESSAGE_KB < 1 or cls.MAX_MESSAGE_KB > 1024:
            errors["MAX_MESSAGE_KB"] = "Must be between 1 and 1024 KB"

        if cls.MAX_IMAGE_MB < 1 or cls.MAX_IMAGE_MB > 100:
            errors["MAX_IMAGE_MB"] = "Must be between 1 and 100 MB"

        return errors


# Global configuration instance
config = Config()