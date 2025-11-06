"""
Performance monitoring and optimization utilities.
"""
import functools
import logging
import time
from typing import Any, Callable, Dict, List

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """Monitor and track performance metrics."""

    def __init__(self):
        self.metrics = {}
        self.slow_queries = []

    def record_timing(self, operation: str, duration: float):
        """Record timing for an operation."""
        if operation not in self.metrics:
            self.metrics[operation] = []

        self.metrics[operation].append(duration)

        # Log slow operations
        if duration > 1.0:  # Over 1 second
            self.slow_queries.append({
                'operation': operation,
                'duration': duration,
                'timestamp': time.time()
            })
            logger.warning(f"Slow operation: {operation} took {duration:.2f}s")

    def get_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        stats = {}
        for operation, timings in self.metrics.items():
            if timings:
                stats[operation] = {
                    'count': len(timings),
                    'avg': sum(timings) / len(timings),
                    'min': min(timings),
                    'max': max(timings),
                    'total': sum(timings)
                }
        return stats

    def get_slow_queries(self) -> List[Dict[str, Any]]:
        """Get list of slow queries."""
        return self.slow_queries.copy()


# Global performance monitor instance
perf_monitor = PerformanceMonitor()


def timing_decorator(operation_name: str = None):
    """Decorator to time function execution."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            op_name = operation_name or f"{func.__module__}.{func.__name__}"
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start_time
                perf_monitor.record_timing(op_name, duration)
        return wrapper
    return decorator


def optimize_query_plan(db_connection):
    """Optimize SQLite query plans."""
    try:
        # Update table statistics
        db_connection.execute("ANALYZE;")

        # Optimize query planner
        db_connection.execute("PRAGMA optimize;")

        # Check for missing indexes
        cursor = db_connection.execute("""
            SELECT name, sql FROM sqlite_master
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
        """)

        tables = cursor.fetchall()
        for table in tables:
            table_name = table[0]

            # Check if table needs indexes based on query patterns
            cursor = db_connection.execute(f"""
                SELECT COUNT(*) FROM {table_name}
            """)
            row_count = cursor.fetchone()[0]

            if row_count > 1000:  # Only for tables with significant data
                logger.info(f"Table {table_name} has {row_count} rows - consider indexing")

    except Exception as e:
        logger.error(f"Error optimizing query plan: {e}")


def cache_frequently_accessed_data():
    """Cache frequently accessed data to reduce database hits."""
    # This could be implemented with Redis or in-memory cache
    # For now, just return a simple dict-based cache structure
    return {
        'projects': {},
        'agent_status': {},
        'recent_messages': {}
    }


class DatabaseOptimizer:
    """Database optimization utilities."""

    @staticmethod
    def add_missing_indexes(db_connection):
        """Add missing indexes for common query patterns."""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_messages_role_time ON messages(role, created_at DESC);",
            "CREATE INDEX IF NOT EXISTS idx_agent_status_project_agent ON agent_status(project_id, agent);",
            "CREATE INDEX IF NOT EXISTS idx_webhooks_project_active ON webhooks(project_id, active);",
            "CREATE INDEX IF NOT EXISTS idx_floor_control_project ON floor_control(project_id, expires_at);",
            "CREATE INDEX IF NOT EXISTS idx_docs_title_version ON docs(title, version DESC);",
            "CREATE INDEX IF NOT EXISTS idx_doc_chunks_doc_index ON doc_chunks(doc_id, chunk_index);"
        ]

        for index_sql in indexes:
            try:
                db_connection.execute(index_sql)
                logger.debug(f"Added index: {index_sql}")
            except Exception as e:
                logger.warning(f"Could not add index: {e}")

    @staticmethod
    def vacuum_database(db_connection):
        """Vacuum database to reclaim space and optimize."""
        try:
            db_connection.execute("VACUUM;")
            logger.info("Database vacuumed successfully")
        except Exception as e:
            logger.error(f"Error vacuuming database: {e}")

    @staticmethod
    def get_database_stats(db_connection) -> Dict[str, Any]:
        """Get database statistics."""
        stats = {}

        try:
            # Database size
            cursor = db_connection.execute("PRAGMA page_count;")
            page_count = cursor.fetchone()[0]
            cursor = db_connection.execute("PRAGMA page_size;")
            page_size = cursor.fetchone()[0]
            stats['size_bytes'] = page_count * page_size

            # Table counts
            cursor = db_connection.execute("""
                SELECT name FROM sqlite_master
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
            """)
            tables = [row[0] for row in cursor.fetchall()]

            for table in tables:
                cursor = db_connection.execute(f"SELECT COUNT(*) FROM {table}")
                stats[f'{table}_count'] = cursor.fetchone()[0]

            # Index usage stats
            cursor = db_connection.execute("""
                SELECT name FROM sqlite_master
                WHERE type='index' AND name NOT LIKE 'sqlite_%'
            """)
            stats['index_count'] = len(cursor.fetchall())

        except Exception as e:
            logger.error(f"Error getting database stats: {e}")
            stats['error'] = str(e)

        return stats