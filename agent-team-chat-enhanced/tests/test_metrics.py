"""Tests for metrics module."""

import pytest
from agent_team_chat.metrics import MetricsCollector, get_metrics_collector


def test_counter():
    """Test counter increments."""
    collector = MetricsCollector()
    collector.inc_counter("test_counter")
    collector.inc_counter("test_counter", 5)

    metrics = collector.get_metrics()
    assert metrics["counters"]["test_counter"] == 6


def test_gauge():
    """Test gauge setting."""
    collector = MetricsCollector()
    collector.set_gauge("test_gauge", 42.5)

    metrics = collector.get_metrics()
    assert metrics["gauges"]["test_gauge"] == 42.5


def test_histogram():
    """Test histogram observations."""
    collector = MetricsCollector()
    for i in range(100):
        collector.observe("test_histogram", float(i))

    metrics = collector.get_metrics()
    stats = metrics["histograms"]["test_histogram"]

    assert stats["count"] == 100
    assert stats["min"] == 0.0
    assert stats["max"] == 99.0
    assert stats["avg"] == 49.5
    assert 40 <= stats["p50"] <= 60
    assert stats["p95"] >= 90


def test_prometheus_export():
    """Test Prometheus format export."""
    collector = MetricsCollector()
    collector.inc_counter("requests", 100)
    collector.set_gauge("active_users", 5)
    collector.observe("request_duration", 0.5)

    prometheus = collector.export_prometheus()

    assert "agent_team_chat_uptime_seconds" in prometheus
    assert "agent_team_chat_requests_total 100" in prometheus
    assert "agent_team_chat_active_users 5" in prometheus
    assert "agent_team_chat_request_duration_seconds" in prometheus


def test_global_collector():
    """Test global metrics collector."""
    collector = get_metrics_collector()
    assert isinstance(collector, MetricsCollector)
