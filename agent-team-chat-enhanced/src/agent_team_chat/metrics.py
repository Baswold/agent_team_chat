"""
Metrics and monitoring for Agent Team Chat.

Provides Prometheus-compatible metrics export and basic system monitoring.
"""

import time
from typing import Dict, Any
from collections import defaultdict
import threading


class MetricsCollector:
    """Simple metrics collector for monitoring."""

    def __init__(self):
        self._lock = threading.Lock()
        self._counters: Dict[str, int] = defaultdict(int)
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, list] = defaultdict(list)
        self._start_time = time.time()

    def inc_counter(self, name: str, value: int = 1) -> None:
        """Increment a counter metric."""
        with self._lock:
            self._counters[name] += value

    def set_gauge(self, name: str, value: float) -> None:
        """Set a gauge metric."""
        with self._lock:
            self._gauges[name] = value

    def observe(self, name: str, value: float) -> None:
        """Record a histogram observation."""
        with self._lock:
            self._histograms[name].append(value)
            # Keep only last 1000 observations
            if len(self._histograms[name]) > 1000:
                self._histograms[name] = self._histograms[name][-1000:]

    def get_metrics(self) -> Dict[str, Any]:
        """Get all metrics as a dictionary."""
        with self._lock:
            uptime = time.time() - self._start_time

            # Calculate histogram statistics
            histogram_stats = {}
            for name, values in self._histograms.items():
                if values:
                    sorted_values = sorted(values)
                    n = len(sorted_values)
                    histogram_stats[name] = {
                        "count": n,
                        "sum": sum(values),
                        "min": sorted_values[0],
                        "max": sorted_values[-1],
                        "avg": sum(values) / n,
                        "p50": sorted_values[n // 2],
                        "p95": sorted_values[int(n * 0.95)],
                        "p99": sorted_values[int(n * 0.99)] if n > 10 else sorted_values[-1],
                    }

            return {
                "uptime_seconds": uptime,
                "counters": dict(self._counters),
                "gauges": dict(self._gauges),
                "histograms": histogram_stats,
                "timestamp": time.time(),
            }

    def export_prometheus(self) -> str:
        """Export metrics in Prometheus text format."""
        metrics = self.get_metrics()
        lines = []

        # Uptime
        lines.append("# HELP agent_team_chat_uptime_seconds Server uptime in seconds")
        lines.append("# TYPE agent_team_chat_uptime_seconds gauge")
        lines.append(f"agent_team_chat_uptime_seconds {metrics['uptime_seconds']}")

        # Counters
        for name, value in metrics["counters"].items():
            safe_name = name.replace(".", "_").replace("-", "_")
            lines.append(f"# HELP agent_team_chat_{safe_name}_total Total count")
            lines.append(f"# TYPE agent_team_chat_{safe_name}_total counter")
            lines.append(f"agent_team_chat_{safe_name}_total {value}")

        # Gauges
        for name, value in metrics["gauges"].items():
            safe_name = name.replace(".", "_").replace("-", "_")
            lines.append(f"# HELP agent_team_chat_{safe_name} Current value")
            lines.append(f"# TYPE agent_team_chat_{safe_name} gauge")
            lines.append(f"agent_team_chat_{safe_name} {value}")

        # Histograms
        for name, stats in metrics["histograms"].items():
            safe_name = name.replace(".", "_").replace("-", "_")
            lines.append(f"# HELP agent_team_chat_{safe_name}_seconds Timing histogram")
            lines.append(f"# TYPE agent_team_chat_{safe_name}_seconds summary")
            lines.append(f"agent_team_chat_{safe_name}_seconds_count {stats['count']}")
            lines.append(f"agent_team_chat_{safe_name}_seconds_sum {stats['sum']}")
            lines.append(f'agent_team_chat_{safe_name}_seconds{{quantile="0.5"}} {stats["p50"]}')
            lines.append(f'agent_team_chat_{safe_name}_seconds{{quantile="0.95"}} {stats["p95"]}')
            lines.append(f'agent_team_chat_{safe_name}_seconds{{quantile="0.99"}} {stats["p99"]}')

        return "\n".join(lines) + "\n"


# Global metrics collector
_metrics = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    """Get the global metrics collector instance."""
    return _metrics
