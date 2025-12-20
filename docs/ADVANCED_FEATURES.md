# CORD Advanced Features Guide

This guide covers all the advanced features added to CORD for production-ready multi-agent systems.

## Table of Contents

1. [Monitoring & Observability](#monitoring--observability)
2. [Security & Identity](#security--identity)
3. [Optimization & Performance](#optimization--performance)
4. [Integrations](#integrations)
5. [Developer Tools](#developer-tools)

---

## Monitoring & Observability

### Real-Time Dashboard

CORD includes a built-in web dashboard for monitoring swarm execution in real-time.

**Features:**
- Live metrics visualization
- Agent status tracking
- Swarm execution monitoring
- Cost tracking
- Performance analytics

**Usage:**

```python
from cord.monitoring import Dashboard, MetricsCollector

# Create metrics collector
metrics = MetricsCollector()

# Start dashboard
dashboard = Dashboard(port=8080, metrics_collector=metrics)
dashboard.start()

# Dashboard will be available at http://localhost:8080
```

### Metrics Collection

Track detailed metrics about your swarm execution:

```python
from cord.monitoring import MetricsCollector, SwarmMetrics

metrics = MetricsCollector()

# Record metrics
metrics.increment(SwarmMetrics.AGENT_CALLS, labels={"agent": "analyzer"})
metrics.timing("agent_duration", 2.5, labels={"agent": "analyzer"})
metrics.gauge("active_agents", 5)

# Get summary
summary = metrics.get_summary()
print(summary)

# Export to Prometheus
prometheus_format = metrics.export_prometheus()
```

### Distributed Tracing

Trace requests across your entire swarm:

```python
from cord.monitoring import SwarmTracer, TracingContext

tracer = SwarmTracer()

# Start a trace
with TracingContext(tracer, "swarm_execution") as span:
    span.set_attribute("swarm_name", "trading_system")
    
    # Child spans
    with TracingContext(tracer, "agent_call", parent_span=span) as child:
        child.set_attribute("agent", "analyzer")
        # ... agent execution ...
        child.add_event("analysis_complete")

# Visualize trace
print(tracer.visualize_trace(span.trace_id))

# Export to Jaeger
jaeger_format = tracer.export_trace_jaeger(span.trace_id)
```

---

## Security & Identity

### Agent Identity Management

Cryptographic identities for all agents with automatic rotation:

```python
from cord.security import IdentityManager, AgentIdentity

# Create identity manager
identity_mgr = IdentityManager(rotation_interval=3600)

# Issue identity
identity = identity_mgr.issue_identity(
    agent_id="analyzer",
    permissions={"execute", "read"},
    ttl=3600,
    metadata={"role": "analyst"}
)

# Verify identity
is_valid = identity_mgr.verify_identity("analyzer", identity.public_key)

# Check permissions
can_execute = identity_mgr.check_permission("analyzer", "execute")

# Rotate keys
new_identity = identity_mgr.rotate_identity("analyzer")
```

### Policy Engine

Fine-grained access control with policy-based authorization:

```python
from cord.security import PolicyEngine, Policy, Effect, StandardPolicies

engine = PolicyEngine()

# Add policies
engine.add_policy(Policy(
    name="allow_analysts",
    effect=Effect.ALLOW,
    principals=["agent:analyst_*"],
    actions=["read", "analyze"],
    resources=["data:*"],
    priority=10
))

# Evaluate access
allowed = engine.evaluate(
    principal="agent:analyst_1",
    action="read",
    resource="data:market_data",
    context={"time": "business_hours"}
)

# Use standard policies
engine.add_policy(StandardPolicies.require_approval_for_write())
engine.add_policy(StandardPolicies.budget_limit(max_cost=100.0))

# Audit log
audit_log = engine.get_audit_log(limit=100)
```

### Sandbox Execution

Isolated execution environments for untrusted code:

```python
from cord.security import Sandbox, SandboxConfig, DockerSandbox

# Basic sandbox
config = SandboxConfig(
    max_memory_mb=512,
    max_execution_time=60,
    network_enabled=False
)

with Sandbox(config) as sandbox:
    # Execute Python code
    result = sandbox.execute_python("""
import json
data = {"result": 42}
print(json.dumps(data))
    """)
    
    print(result["stdout"])  # {"result": 42}
    
    # Write and read files
    sandbox.write_file("data.txt", "Hello, World!")
    content = sandbox.read_file("data.txt")

# Docker-based sandbox (stronger isolation)
with DockerSandbox(config) as sandbox:
    result = sandbox.execute_python("print('Hello from Docker!')")
```

---

## Optimization & Performance

### Circuit Breaker

Prevent cascading failures with circuit breaker pattern:

```python
from cord.optimization import CircuitBreaker, CircuitBreakerConfig

config = CircuitBreakerConfig(
    failure_threshold=5,
    success_threshold=2,
    timeout=60.0
)

breaker = CircuitBreaker("api_calls", config)

# Wrap function calls
try:
    result = breaker.call(risky_function, arg1, arg2)
except CircuitBreakerOpenError:
    print("Circuit is open, service unavailable")

# Async version
result = await breaker.call_async(async_function, arg1, arg2)

# Get statistics
stats = breaker.get_stats()
print(f"Failure rate: {stats['failure_rate']:.2%}")
```

### Rate Limiting

Control request rates with token bucket algorithm:

```python
from cord.optimization import RateLimiter, AdaptiveRateLimiter, RateLimitConfig

config = RateLimitConfig(
    max_requests=100,
    time_window=60.0,
    burst_size=10
)

limiter = RateLimiter("api_calls", config)

# Acquire tokens
if limiter.acquire(tokens=1, block=True, timeout=5.0):
    # Make API call
    make_api_call()
else:
    print("Rate limit exceeded")

# Async version
if await limiter.acquire_async(tokens=1, timeout=5.0):
    await make_api_call()

# Adaptive rate limiter (adjusts based on success/failure)
adaptive = AdaptiveRateLimiter("smart_api", config)
adaptive.record_success()  # Increases rate
adaptive.record_failure()  # Decreases rate
```

### Cost Tracking

Track and enforce budget limits:

```python
from cord.optimization import CostTracker, ModelPricing

tracker = CostTracker(budget_limit=100.0)

# Record costs
tracker.record_cost(
    agent_id="analyzer",
    operation="analyze",
    cost=0.05,
    tokens_used=1000,
    model="gpt-4"
)

# Calculate costs automatically
cost = ModelPricing.calculate_cost(
    model="gpt-4",
    input_tokens=500,
    output_tokens=200
)
tracker.record_cost("agent1", "completion", cost, 700, "gpt-4")

# Check budget
remaining = tracker.get_remaining_budget()
if tracker.is_budget_exceeded():
    print("Budget exceeded!")

# Get summary
summary = tracker.get_summary()
print(f"Total cost: ${summary['total_cost']:.2f}")
print(f"Cost per hour: ${summary['cost_per_hour']:.2f}")

# Export reports
csv_report = tracker.export_csv()
json_report = tracker.export_json()
```

### Swarm Optimizer

AI-powered optimization suggestions:

```python
from cord.optimization import SwarmOptimizer

optimizer = SwarmOptimizer()

# Record executions
optimizer.record_execution(
    swarm_name="trading_system",
    duration=45.2,
    cost=2.50,
    success=True,
    agent_timings={
        "analyzer": 20.1,
        "executor": 15.3,
        "validator": 9.8
    }
)

# Analyze performance
metrics = optimizer.analyze_performance("trading_system")
print(f"Success rate: {metrics.success_rate:.2%}")
print(f"Bottlenecks: {metrics.bottlenecks}")

# Get optimization suggestions
suggestions = optimizer.suggest_optimizations("trading_system")
for suggestion in suggestions:
    print(f"\n{suggestion.type}: {suggestion.description}")
    print(f"Expected improvement: {suggestion.expected_improvement}%")
    print(f"Implementation: {suggestion.implementation}")

# Auto-tune timeouts
recommended_timeout = optimizer.auto_tune_timeouts("analyzer")

# Detect anomalies
anomalies = optimizer.detect_anomalies("trading_system")
for anomaly in anomalies:
    print(f"[{anomaly['severity']}] {anomaly['description']}")

# Predict execution time
predicted_time, confidence = optimizer.predict_execution_time("trading_system")
print(f"Predicted: {predicted_time:.1f}s (confidence: {confidence:.0%})")

# Generate report
report = optimizer.export_report("trading_system")
print(report)
```

---

## Integrations

### LangChain Adapter

Use LangChain agents in CORD:

```python
from cord.integrations import LangChainAdapter
from langchain.agents import create_react_agent

# Create LangChain agent
langchain_agent = create_react_agent(...)

# Wrap with adapter
adapter = LangChainAdapter(langchain_agent)

# Use in CORD
result = await adapter.execute({"query": "What is the weather?"})
print(result["output"])

# Get available tools
tools = adapter.get_tools()
```

### Model Context Protocol (MCP)

Connect to MCP servers:

```python
from cord.integrations import MCPClient, MCPAgent

# Connect to MCP server
async with MCPClient("https://api.example.com/mcp", api_key="...") as client:
    # Discover capabilities
    capabilities = await client.discover_capabilities()
    print(f"Available tools: {len(client.get_tools())}")
    
    # Call a tool
    result = await client.call_tool(
        "search",
        {"query": "AI agents", "limit": 10}
    )
    
    # Read resources
    resources = await client.list_resources()
    data = await client.read_resource("documents/report.pdf")

# Create MCP-powered agent
agent = MCPAgent(client, "mcp_agent_1")
result = await agent.execute({
    "tool": "search",
    "parameters": {"query": "machine learning"}
})
```

---

## Developer Tools

### VS Code Extension

Install the CORD VS Code extension for:

- **Syntax highlighting** for .cord files
- **Code snippets** for common patterns
- **IntelliSense** for CORD keywords
- **Commands** for validation and visualization

**Installation:**

```bash
cd vscode-extension
npm install
npm run compile
code --install-extension .
```

**Available Commands:**

- `CORD: Validate Swarm` - Validate current .cord file
- `CORD: Visualize Swarm` - Generate topology diagram
- `CORD: Run Swarm` - Execute the swarm

### Code Snippets

Type these prefixes in VS Code:

- `agent` - Create agent definition
- `swarm` - Create swarm definition
- `protocol` - Create protocol definition
- `parallel` - Parallel execution block
- `match` - Conditional flow
- `connection` - Agent connection with protocol

---

## Complete Example

Here's a complete example using all advanced features:

```python
import asyncio
from cord.monitoring import Dashboard, MetricsCollector, SwarmTracer
from cord.security import IdentityManager, PolicyEngine, Sandbox
from cord.optimization import CircuitBreaker, RateLimiter, CostTracker, SwarmOptimizer
from cord.integrations import MCPClient

async def main():
    # Setup monitoring
    metrics = MetricsCollector()
    tracer = SwarmTracer()
    dashboard = Dashboard(port=8080, metrics_collector=metrics)
    dashboard.start()
    
    # Setup security
    identity_mgr = IdentityManager()
    policy_engine = PolicyEngine()
    
    # Setup optimization
    breaker = CircuitBreaker("api_calls")
    limiter = RateLimiter("requests")
    cost_tracker = CostTracker(budget_limit=100.0)
    optimizer = SwarmOptimizer()
    
    # Execute swarm with all features
    with tracer.start_trace("swarm_execution") as span:
        span.set_attribute("swarm", "trading_system")
        
        # Check permissions
        if policy_engine.evaluate("agent1", "execute", "swarm:trading"):
            # Rate limit
            if await limiter.acquire_async():
                # Circuit breaker
                try:
                    result = await breaker.call_async(execute_swarm)
                    
                    # Record metrics
                    metrics.increment("swarm_executions")
                    cost_tracker.record_cost("swarm", "execution", 2.50)
                    
                    # Record for optimization
                    optimizer.record_execution(
                        "trading_system",
                        duration=45.0,
                        cost=2.50,
                        success=True,
                        agent_timings={"agent1": 20.0}
                    )
                    
                except Exception as e:
                    span.set_attribute("error", str(e))
                    metrics.increment("swarm_failures")
    
    # Generate optimization report
    report = optimizer.export_report("trading_system")
    print(report)
    
    # View dashboard at http://localhost:8080
    print("Dashboard running at http://localhost:8080")
    await asyncio.sleep(3600)  # Keep running

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Best Practices

1. **Always use monitoring** in production - Enable dashboard and metrics
2. **Implement circuit breakers** for external API calls
3. **Set budget limits** to prevent runaway costs
4. **Use sandboxes** for untrusted code execution
5. **Enable tracing** for debugging complex swarms
6. **Review optimization suggestions** regularly
7. **Rotate identities** frequently for security
8. **Define clear policies** for access control
9. **Monitor anomalies** for early problem detection
10. **Use rate limiting** to respect API quotas

---

## Next Steps

- Read the [Developer Guide](developer_guide.md)
- Explore [Example Swarms](../examples/)
- Check the [API Reference](api_reference.md)
- Join the [Community Forum](https://community.cord-lang.org)
