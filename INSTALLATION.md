# CORD Installation & Quick Start Guide

## 🚀 Installation

### Prerequisites

- Python 3.9 or higher
- pip package manager
- (Optional) Docker for sandbox features
- (Optional) Node.js for VS Code extension

### Basic Installation

```bash
# Clone or navigate to the project
cd ~/Desktop/cord-project

# Install dependencies
pip install -r requirements.txt

# Install CORD in development mode
pip install -e .
```

### With Optional Features

```bash
# For LangChain integration
pip install langchain

# For AutoGen integration
pip install pyautogen

# For Temporal backend
pip install temporalio

# For Docker sandboxing
pip install docker

# For all optional features
pip install -r requirements-full.txt
```

---

## 🎯 Quick Start

### 1. Create Your First Swarm

Create a file `my_swarm.cord`:

```cord
agent "analyzer" {
  model = "gpt-4"
  role = "Data Analyst"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget = "$0.50"
  }
}

swarm "simple_analysis" {
  memory {
    query: string
    result: string
  }
  
  flow {
    result = analyzer.analyze(memory.query)
    memory.result = result
  }
}
```

### 2. Validate Your Swarm

```bash
cord validate my_swarm.cord
```

### 3. Run Your Swarm

```bash
cord run my_swarm.cord
```

---

## 📊 Enable Monitoring Dashboard

```python
from cord.monitoring import Dashboard, MetricsCollector

# Create metrics collector
metrics = MetricsCollector()

# Start dashboard on port 8080
dashboard = Dashboard(port=8080, metrics_collector=metrics)
dashboard.start()

print("Dashboard running at http://localhost:8080")
```

Visit `http://localhost:8080` to see real-time monitoring!

---

## 🔒 Enable Security Features

```python
from cord.security import IdentityManager, PolicyEngine, Policy, Effect

# Setup identity management
identity_mgr = IdentityManager(rotation_interval=3600)

# Issue identities for agents
identity = identity_mgr.issue_identity(
    agent_id="analyzer",
    permissions={"execute", "read"}
)

# Setup policy engine
policy_engine = PolicyEngine()

# Add policies
policy_engine.add_policy(Policy(
    name="allow_analysts",
    effect=Effect.ALLOW,
    principals=["agent:analyzer"],
    actions=["execute"],
    resources=["swarm:*"]
))

# Check permissions
allowed = policy_engine.evaluate(
    principal="agent:analyzer",
    action="execute",
    resource="swarm:simple_analysis"
)
```

---

## ⚡ Enable Optimization Features

```python
from cord.optimization import (
    CircuitBreaker,
    RateLimiter,
    CostTracker,
    SwarmOptimizer
)

# Circuit breaker for fault tolerance
breaker = CircuitBreaker("api_calls")

# Rate limiter
limiter = RateLimiter("requests")

# Cost tracking with budget
cost_tracker = CostTracker(budget_limit=100.0)

# AI-powered optimizer
optimizer = SwarmOptimizer()

# Use them in your code
if await limiter.acquire_async():
    try:
        result = await breaker.call_async(your_function)
        cost_tracker.record_cost("agent1", "call", 0.05)
    except Exception as e:
        print(f"Error: {e}")
```

---

## 🛠️ Install VS Code Extension

```bash
# Navigate to extension directory
cd vscode-extension

# Install dependencies
npm install

# Compile TypeScript
npm run compile

# Install extension
code --install-extension .
```

Now open any `.cord` file in VS Code to get:
- Syntax highlighting
- Code snippets (type `agent`, `swarm`, etc.)
- Auto-completion

---

## 📚 Example: Complete Setup

Here's a complete example with all features enabled:

```python
import asyncio
from cord.monitoring import Dashboard, MetricsCollector, SwarmTracer
from cord.security import IdentityManager, PolicyEngine
from cord.optimization import CircuitBreaker, RateLimiter, CostTracker, SwarmOptimizer

async def main():
    # 1. Setup Monitoring
    metrics = MetricsCollector()
    tracer = SwarmTracer()
    dashboard = Dashboard(port=8080, metrics_collector=metrics)
    dashboard.start()
    print("✅ Dashboard started at http://localhost:8080")
    
    # 2. Setup Security
    identity_mgr = IdentityManager()
    policy_engine = PolicyEngine()
    print("✅ Security initialized")
    
    # 3. Setup Optimization
    breaker = CircuitBreaker("api")
    limiter = RateLimiter("requests")
    cost_tracker = CostTracker(budget_limit=100.0)
    optimizer = SwarmOptimizer()
    print("✅ Optimization features enabled")
    
    # 4. Register agents
    dashboard.register_agent("analyzer", status="active")
    identity_mgr.issue_identity("analyzer", permissions={"execute"})
    print("✅ Agents registered")
    
    # 5. Run your swarm
    print("\\n🚀 CORD is ready!")
    print("   - Dashboard: http://localhost:8080")
    print("   - Monitoring: Enabled")
    print("   - Security: Enabled")
    print("   - Optimization: Enabled")
    
    # Keep running
    await asyncio.sleep(3600)

if __name__ == "__main__":
    asyncio.run(main())
```

Save as `setup_cord.py` and run:

```bash
python setup_cord.py
```

---

## 🧪 Run Tests

```bash
# Run all tests
pytest

# Run specific test module
pytest tests/test_parser.py

# Run with coverage
pytest --cov=cord tests/
```

---

## 📖 Documentation

- **Getting Started**: `docs/quickstart.md`
- **Language Reference**: `docs/language_reference.md`
- **Developer Guide**: `docs/developer_guide.md`
- **Advanced Features**: `docs/ADVANCED_FEATURES.md`
- **Examples**: `examples/`

---

## 🎓 Learning Path

### Beginner
1. Read `docs/quickstart.md`
2. Try `examples/financial_analyst.cord`
3. Create a simple swarm
4. Enable the dashboard

### Intermediate
1. Read `docs/language_reference.md`
2. Try `examples/research_assistant.cord`
3. Add security policies
4. Enable cost tracking

### Advanced
1. Read `docs/ADVANCED_FEATURES.md`
2. Try `examples/advanced_features_demo.cord`
3. Integrate with LangChain/MCP
4. Use the optimizer for tuning

---

## 🐛 Troubleshooting

### Dashboard won't start
```bash
# Check if port 8080 is available
lsof -i :8080

# Use a different port
dashboard = Dashboard(port=8081)
```

### Import errors
```bash
# Reinstall in development mode
pip install -e .

# Check Python version
python --version  # Should be 3.9+
```

### VS Code extension not working
```bash
# Rebuild extension
cd vscode-extension
npm run compile

# Reload VS Code
# Press Cmd+Shift+P -> "Developer: Reload Window"
```

---

## 🌟 Next Steps

1. **Explore Examples**: Check out `examples/` directory
2. **Read Documentation**: Deep dive into `docs/`
3. **Enable Features**: Turn on monitoring, security, optimization
4. **Build Your Swarm**: Create production-ready multi-agent systems
5. **Join Community**: Share your swarms and get help

---

## 📞 Support

- **Documentation**: `docs/`
- **Examples**: `examples/`
- **Issues**: Create an issue on GitHub
- **Community**: Join the CORD community forum

---

## 🎉 You're Ready!

CORD is now installed and ready to use. Start building production-ready multi-agent AI systems with:

✅ Real-time monitoring  
✅ Security & identity management  
✅ Cost tracking & optimization  
✅ Circuit breakers & rate limiting  
✅ AI-powered performance tuning  
✅ VS Code integration  

**Happy building! 🚀**
