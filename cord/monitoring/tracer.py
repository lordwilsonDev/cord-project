"""Distributed tracing for CORD swarms using OpenTelemetry."""

import time
import uuid
from typing import Dict, Optional, Any, List
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class Span:
    """A trace span representing a unit of work."""
    trace_id: str
    span_id: str
    parent_span_id: Optional[str]
    name: str
    start_time: float
    end_time: Optional[float] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[Dict[str, Any]] = field(default_factory=list)
    status: str = "ok"  # ok, error
    
    def finish(self, status: str = "ok"):
        """Mark the span as finished."""
        self.end_time = time.time()
        self.status = status
        
    def add_event(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        """Add an event to the span."""
        self.events.append({
            "name": name,
            "timestamp": time.time(),
            "attributes": attributes or {}
        })
        
    def set_attribute(self, key: str, value: Any):
        """Set a span attribute."""
        self.attributes[key] = value
        
    @property
    def duration(self) -> Optional[float]:
        """Get the span duration in seconds."""
        if self.end_time:
            return self.end_time - self.start_time
        return None
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert span to dictionary."""
        return {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "parent_span_id": self.parent_span_id,
            "name": self.name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": self.duration,
            "attributes": self.attributes,
            "events": self.events,
            "status": self.status
        }


class SwarmTracer:
    """Distributed tracer for CORD swarms."""
    
    def __init__(self):
        self.spans: Dict[str, Span] = {}
        self.active_spans: Dict[str, str] = {}  # thread_id -> span_id
        self.traces: Dict[str, List[Span]] = {}  # trace_id -> spans
        
    def start_trace(self, name: str, attributes: Optional[Dict[str, Any]] = None) -> Span:
        """Start a new trace (root span)."""
        trace_id = str(uuid.uuid4())
        span_id = str(uuid.uuid4())
        
        span = Span(
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=None,
            name=name,
            start_time=time.time(),
            attributes=attributes or {}
        )
        
        self.spans[span_id] = span
        if trace_id not in self.traces:
            self.traces[trace_id] = []
        self.traces[trace_id].append(span)
        
        return span
        
    def start_span(self, name: str, parent_span: Span, attributes: Optional[Dict[str, Any]] = None) -> Span:
        """Start a child span."""
        span_id = str(uuid.uuid4())
        
        span = Span(
            trace_id=parent_span.trace_id,
            span_id=span_id,
            parent_span_id=parent_span.span_id,
            name=name,
            start_time=time.time(),
            attributes=attributes or {}
        )
        
        self.spans[span_id] = span
        self.traces[parent_span.trace_id].append(span)
        
        return span
        
    def get_trace(self, trace_id: str) -> List[Span]:
        """Get all spans for a trace."""
        return self.traces.get(trace_id, [])
        
    def export_trace_json(self, trace_id: str) -> str:
        """Export a trace as JSON."""
        spans = self.get_trace(trace_id)
        return json.dumps([span.to_dict() for span in spans], indent=2)
        
    def export_trace_jaeger(self, trace_id: str) -> Dict[str, Any]:
        """Export a trace in Jaeger format."""
        spans = self.get_trace(trace_id)
        if not spans:
            return {}
            
        # Convert to Jaeger format
        jaeger_spans = []
        for span in spans:
            jaeger_span = {
                "traceID": span.trace_id.replace("-", ""),
                "spanID": span.span_id.replace("-", "")[:16],
                "operationName": span.name,
                "startTime": int(span.start_time * 1000000),  # microseconds
                "duration": int((span.duration or 0) * 1000000),
                "tags": [{"key": k, "value": v, "type": "string"} for k, v in span.attributes.items()],
                "logs": [{"timestamp": int(e["timestamp"] * 1000000), "fields": [{"key": "event", "value": e["name"]}]} for e in span.events]
            }
            
            if span.parent_span_id:
                jaeger_span["references"] = [{
                    "refType": "CHILD_OF",
                    "traceID": span.trace_id.replace("-", ""),
                    "spanID": span.parent_span_id.replace("-", "")[:16]
                }]
                
            jaeger_spans.append(jaeger_span)
            
        return {
            "data": [{
                "traceID": spans[0].trace_id.replace("-", ""),
                "spans": jaeger_spans,
                "processes": {
                    "p1": {
                        "serviceName": "cord-swarm",
                        "tags": []
                    }
                }
            }]
        }
        
    def visualize_trace(self, trace_id: str) -> str:
        """Generate ASCII visualization of a trace."""
        spans = sorted(self.get_trace(trace_id), key=lambda s: s.start_time)
        if not spans:
            return "No spans found for trace"
            
        lines = []
        lines.append(f"Trace: {trace_id}")
        lines.append("=" * 80)
        
        # Build tree structure
        root_spans = [s for s in spans if s.parent_span_id is None]
        
        def print_span(span: Span, indent: int = 0):
            prefix = "  " * indent + "├─ "
            duration_str = f"{span.duration*1000:.2f}ms" if span.duration else "running"
            status_icon = "✓" if span.status == "ok" else "✗"
            lines.append(f"{prefix}{status_icon} {span.name} ({duration_str})")
            
            # Print children
            children = [s for s in spans if s.parent_span_id == span.span_id]
            for child in sorted(children, key=lambda s: s.start_time):
                print_span(child, indent + 1)
                
        for root in root_spans:
            print_span(root)
            
        return "\n".join(lines)


class TracingContext:
    """Context manager for tracing."""
    
    def __init__(self, tracer: SwarmTracer, name: str, parent_span: Optional[Span] = None, attributes: Optional[Dict[str, Any]] = None):
        self.tracer = tracer
        self.name = name
        self.parent_span = parent_span
        self.attributes = attributes
        self.span: Optional[Span] = None
        
    def __enter__(self) -> Span:
        if self.parent_span:
            self.span = self.tracer.start_span(self.name, self.parent_span, self.attributes)
        else:
            self.span = self.tracer.start_trace(self.name, self.attributes)
        return self.span
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.span:
            status = "error" if exc_type else "ok"
            self.span.finish(status)
            if exc_type:
                self.span.set_attribute("error", str(exc_val))
