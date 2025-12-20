"""Metrics collection and reporting for CORD swarms."""

import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from collections import defaultdict
import json
from datetime import datetime


@dataclass
class Metric:
    """A single metric data point."""
    name: str
    value: float
    timestamp: float
    labels: Dict[str, str] = field(default_factory=dict)
    

class MetricsCollector:
    """Collects and aggregates metrics from swarm execution."""
    
    def __init__(self):
        self.metrics: List[Metric] = []
        self.counters: Dict[str, float] = defaultdict(float)
        self.gauges: Dict[str, float] = {}
        self.histograms: Dict[str, List[float]] = defaultdict(list)
        self.start_time = time.time()
        
    def increment(self, name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Increment a counter metric."""
        key = self._make_key(name, labels)
        self.counters[key] += value
        self.metrics.append(Metric(
            name=name,
            value=value,
            timestamp=time.time(),
            labels=labels or {}
        ))
        
    def gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Set a gauge metric."""
        key = self._make_key(name, labels)
        self.gauges[key] = value
        self.metrics.append(Metric(
            name=name,
            value=value,
            timestamp=time.time(),
            labels=labels or {}
        ))
        
    def histogram(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Record a histogram value."""
        key = self._make_key(name, labels)
        self.histograms[key].append(value)
        self.metrics.append(Metric(
            name=name,
            value=value,
            timestamp=time.time(),
            labels=labels or {}
        ))
        
    def timing(self, name: str, duration: float, labels: Optional[Dict[str, str]] = None):
        """Record a timing metric."""
        self.histogram(f"{name}_duration_seconds", duration, labels)
        
    def _make_key(self, name: str, labels: Optional[Dict[str, str]]) -> str:
        """Create a unique key for a metric."""
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
        
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of all metrics."""
        uptime = time.time() - self.start_time
        
        summary = {
            "uptime_seconds": uptime,
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "histograms": {}
        }
        
        # Calculate histogram statistics
        for key, values in self.histograms.items():
            if values:
                sorted_values = sorted(values)
                n = len(sorted_values)
                summary["histograms"][key] = {
                    "count": n,
                    "sum": sum(values),
                    "min": sorted_values[0],
                    "max": sorted_values[-1],
                    "mean": sum(values) / n,
                    "p50": sorted_values[n // 2],
                    "p95": sorted_values[int(n * 0.95)] if n > 1 else sorted_values[0],
                    "p99": sorted_values[int(n * 0.99)] if n > 1 else sorted_values[0],
                }
                
        return summary
        
    def export_prometheus(self) -> str:
        """Export metrics in Prometheus format."""
        lines = []
        
        # Export counters
        for key, value in self.counters.items():
            lines.append(f"{key} {value}")
            
        # Export gauges
        for key, value in self.gauges.items():
            lines.append(f"{key} {value}")
            
        # Export histogram summaries
        for key, values in self.histograms.items():
            if values:
                lines.append(f"{key}_count {len(values)}")
                lines.append(f"{key}_sum {sum(values)}")
                
        return "\n".join(lines)
        
    def export_json(self) -> str:
        """Export metrics as JSON."""
        return json.dumps(self.get_summary(), indent=2)
        
    def reset(self):
        """Reset all metrics."""
        self.metrics.clear()
        self.counters.clear()
        self.gauges.clear()
        self.histograms.clear()
        self.start_time = time.time()


class SwarmMetrics:
    """Standard metrics for swarm execution."""
    
    # Agent metrics
    AGENT_CALLS = "cord_agent_calls_total"
    AGENT_ERRORS = "cord_agent_errors_total"
    AGENT_DURATION = "cord_agent_duration_seconds"
    AGENT_RETRIES = "cord_agent_retries_total"
    
    # Swarm metrics
    SWARM_EXECUTIONS = "cord_swarm_executions_total"
    SWARM_FAILURES = "cord_swarm_failures_total"
    SWARM_DURATION = "cord_swarm_duration_seconds"
    
    # Message metrics
    MESSAGES_SENT = "cord_messages_sent_total"
    MESSAGES_RECEIVED = "cord_messages_received_total"
    MESSAGE_SIZE = "cord_message_size_bytes"
    
    # Cost metrics
    COST_TOTAL = "cord_cost_total_usd"
    TOKENS_USED = "cord_tokens_used_total"
    
    # State metrics
    STATE_SIZE = "cord_state_size_bytes"
    STATE_OPERATIONS = "cord_state_operations_total"
