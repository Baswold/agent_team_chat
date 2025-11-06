"""
Health check and system diagnostics.
"""
import logging
import os
import time
from typing import Any, Dict, List

from .database import Database
from .config import config
from .performance_monitor import perf_monitor

logger = logging.getLogger(__name__)


class HealthChecker:
    """System health checker."""

    def __init__(self, db: Database):
        self.db = db

    def check_database(self) -> Dict[str, Any]:
        """Check database health."""
        try:
            # Test basic connectivity
            start_time = time.time()
            projects = self.db.list_projects(limit=1)
            query_time = time.time() - start_time

            # Get database stats
            cursor = self.db._conn.execute("PRAGMA integrity_check;")
            integrity = cursor.fetchone()[0]

            cursor = self.db._conn.execute("PRAGMA page_count;")
            page_count = cursor.fetchone()[0]
            cursor = self.db._conn.execute("PRAGMA page_size;")
            page_size = cursor.fetchone()[0]

            return {
                "status": "healthy",
                "query_time_ms": round(query_time * 1000, 2),
                "integrity": integrity,
                "size_bytes": page_count * page_size,
                "projects_count": len(projects) if projects else 0
            }

        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    def check_file_system(self) -> Dict[str, Any]:
        """Check file system health."""
        checks = {}

        # Check database directory
        db_dir = os.path.dirname(config.DB_PATH)
        checks["database_directory"] = {
            "path": db_dir,
            "exists": os.path.exists(db_dir),
            "writable": os.access(db_dir, os.W_OK) if os.path.exists(db_dir) else False
        }

        # Check image directory
        checks["image_directory"] = {
            "path": config.IMAGE_DIR,
            "exists": os.path.exists(config.IMAGE_DIR),
            "writable": os.access(config.IMAGE_DIR, os.W_OK) if os.path.exists(config.IMAGE_DIR) else False
        }

        # Check disk space
        try:
            stat = os.statvfs(db_dir if os.path.exists(db_dir) else "/")
            free_bytes = stat.f_bavail * stat.f_frsize
            checks["disk_space"] = {
                "free_bytes": free_bytes,
                "free_mb": round(free_bytes / (1024 * 1024), 2),
                "sufficient": free_bytes > 100 * 1024 * 1024  # 100MB minimum
            }
        except Exception as e:
            checks["disk_space"] = {
                "error": str(e),
                "sufficient": False
            }

        return checks

    def check_performance(self) -> Dict[str, Any]:
        """Check performance metrics."""
        stats = perf_monitor.get_stats()
        slow_queries = perf_monitor.get_slow_queries()

        # Analyze performance
        issues = []
        if slow_queries:
            recent_slow = [q for q in slow_queries if time.time() - q["timestamp"] < 3600]  # Last hour
            if len(recent_slow) > 10:
                issues.append(f"{len(recent_slow)} slow operations in the last hour")

        # Check average response times
        slow_operations = []
        for op_name, op_stats in stats.items():
            if op_stats["avg"] > 0.5:  # Over 500ms average
                slow_operations.append(f"{op_name}: {op_stats['avg']:.2f}s avg")

        if slow_operations:
            issues.extend(slow_operations)

        return {
            "operations_monitored": len(stats),
            "total_slow_queries": len(slow_queries),
            "recent_slow_queries": len([q for q in slow_queries if time.time() - q["timestamp"] < 3600]),
            "issues": issues,
            "status": "healthy" if not issues else "degraded"
        }

    def full_health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check."""
        start_time = time.time()

        health_report = {
            "timestamp": int(time.time() * 1000),
            "version": "enhanced",
            "database": self.check_database(),
            "file_system": self.check_file_system(),
            "performance": self.check_performance(),
            "configuration": {
                "rate_limit_capacity": config.RATE_LIMIT_CAPACITY,
                "rate_limit_interval": config.RATE_LIMIT_INTERVAL,
                "max_message_kb": config.MAX_MESSAGE_KB,
                "max_image_mb": config.MAX_IMAGE_MB,
                "features_enabled": {
                    "enhanced_tools": config.ENABLE_ENHANCED_TOOLS,
                    "chat_improvements": config.ENABLE_CHAT_IMPROVEMENTS,
                    "analytics": config.ENABLE_ANALYTICS,
                    "performance_monitoring": config.ENABLE_PERFORMANCE_MONITORING
                }
            }
        }

        # Determine overall status
        statuses = [
            health_report["database"]["status"],
            health_report["performance"]["status"]
        ]

        # Check file system
        fs_checks = health_report["file_system"]
        fs_healthy = all(
            check.get("exists", False) and check.get("writable", False)
            for check in [fs_checks["database_directory"], fs_checks["image_directory"]]
        )
        if not fs_healthy:
            statuses.append("unhealthy")

        # Determine overall status
        if "unhealthy" in statuses:
            overall_status = "unhealthy"
        elif "degraded" in statuses:
            overall_status = "degraded"
        else:
            overall_status = "healthy"

        health_report["overall_status"] = overall_status
        health_report["check_duration_ms"] = round((time.time() - start_time) * 1000, 2)

        return health_report


def system_diagnostics(db: Database) -> Dict[str, Any]:
    """Run system diagnostics and return detailed information."""
    checker = HealthChecker(db)
    return checker.full_health_check()


def quick_health_check(db: Database) -> Dict[str, Any]:
    """Quick health check for monitoring endpoints."""
    try:
        start_time = time.time()

        # Basic database test
        projects = db.list_projects(limit=1)
        db_time = time.time() - start_time

        # Check if critical paths exist
        paths_ok = all([
            os.path.exists(os.path.dirname(config.DB_PATH)),
            os.path.exists(config.IMAGE_DIR)
        ])

        status = "healthy" if db_time < 1.0 and paths_ok else "degraded"

        return {
            "status": status,
            "timestamp": int(time.time() * 1000),
            "response_time_ms": round(db_time * 1000, 2),
            "database_accessible": True,
            "paths_accessible": paths_ok
        }

    except Exception as e:
        logger.error(f"Quick health check failed: {e}")
        return {
            "status": "unhealthy",
            "timestamp": int(time.time() * 1000),
            "error": str(e),
            "database_accessible": False
        }