# CORD: Coordination of Resilient Decentralized Intelligence

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)

## 🚀 Overview

CORD is a Domain-Specific Language (DSL) and runtime environment designed to solve the "Coordination Crisis" in multi-agent AI systems. While the industry has made tremendous progress in building capable individual AI agents, the challenge of orchestrating these agents into reliable, scalable swarms remains largely unsolved.

CORD treats **coordination as code** - a declarative, verifiable, and maintainable abstraction layer that sits between your agents and your business logic.

## 🎯 The Problem: The "Babysitting Problem"

Current multi-agent systems suffer from:

- **90% Boilerplate**: Most code is retry logic, error handling, and state management
- **Brittle Coordination**: Changes ripple through tightly coupled imperative code
- **Reliability Degradation**: System reliability = product of component reliabilities
- **No Verification**: Impossible to prove correctness of arbitrary Python loops
- **Poor Observability**: System topology is implicit in code structure

## ✨ The Solution: CORD

CORD provides:

### 1. **Declarative Syntax**
Define *what* your swarm should do, not *how* to manage the coordination:

```cord
swarm "investment_committee" {
  memory {
    ticker: string
    thesis: schema.InvestmentThesis
  }

  flow {
    // Parallel execution
    parallel {
      market_data = scraper.fetch(ticker=memory.ticker)
      sentiment = news_agent.analyze(ticker=memory.ticker)
    }
    
    // Analysis
    thesis = analyst.analyze(market_data, sentiment)
    
    // Conditional routing
    thesis.recommendation match {
      case "BUY"  => executor.trade(action="buy")
      case "SELL" => executor.trade(action="sell")
      case "HOLD" => logger.log("Holding position")
    }
  }

  policy {
    on_error = "circuit_breaker"
    concurrency = 10
  }
}
```

### 2. **Durable Execution**
Built on Temporal.io for:
- Automatic retries with exponential backoff
- State persistence across crashes
- Distributed execution
- Zero data loss

### 3. **Formal Verification**
Static analysis to detect:
- Deadlocks
- Infinite loops
- Resource exhaustion
- Type mismatches

### 4. **Type Safety**
Strict interface contracts prevent "garbage in, garbage out":

```cord
agent "financial_analyst" {
  interface {
    input  = schema.MarketData
    output = schema.InvestmentThesis
  }
  
  constraints {
    timeout = "45s"
    budget  = "$2.00"
    retries = 3
  }
}
```

### 5. **Protocol System**
Standardized interaction patterns:

```cord
protocol "debate" {
  type = "turn_based"
  rounds = 5
  consensus = "majority_vote"
  
  rules {
    forbid_repetition = true
    require_citation = true
  }
}
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│           CORD Language (.cord files)           │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────┐
│              CORD Compiler                      │
│  • Parser (Lark)                                │
│  • Semantic Validator                           │
│  • Type Checker                                 │
│  • Deadlock Detector (Z3)                       │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────┐
│           Transpiler (AST → Code)               │
│  • Python + Temporal Workflows                  │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────┐
│              CORD Runtime                       │
│  • Temporal.io (Durable Execution)              │
│  • State Management (Tuple Space)               │
│  • Protocol Enforcement                         │
│  • MCP Integration                              │
│  • SPIFFE/SPIRE (Identity)                      │
└─────────────────────────────────────────────────┘
```

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/cord-project.git
cd cord-project

# Install dependencies
pip install -r requirements.txt

# Install CORD CLI
pip install -e .

# Verify installation
cord --version
```

## 🚦 Quick Start

### 1. Write Your First Swarm

Create `hello_swarm.cord`:

```cord
agent "greeter" {
  model = "gpt-3.5-turbo"
  role  = "Friendly Greeter"
  
  interface {
    input  = string
    output = string
  }
}

swarm "hello_world" {
  memory {
    name: string
    greeting: string
  }

  flow {
    memory.greeting = greeter.greet(name=memory.name)
    return memory.greeting
  }
}
```

### 2. Compile and Validate

```bash
cord compile hello_swarm.cord
```

### 3. Run the Swarm

```bash
cord run hello_swarm.cord --input '{"name": "Alice"}'
```

### 4. Visualize the Topology

```bash
cord visualize hello_swarm.cord
```

## 📚 Examples

Explore the `/examples` directory:

- **`financial_analyst.cord`** - Investment analysis with parallel data gathering
- **`research_assistant.cord`** - Multi-source research with fact-checking
- **`customer_service.cord`** - Intelligent ticket routing with escalation
- **`code_generation.cord`** - Iterative code generation with testing

## 🔧 Core Concepts

### Agents
Atomic units of intelligence with strict interface contracts.

### Swarms
Collections of agents with defined topology and data flow.

### Protocols
Standardized interaction patterns (debate, voting, auction, etc.).

### Memory
Shared state space for agent collaboration.

### Policies
Global rules for error handling, concurrency, and resource limits.

## 🛡️ Safety & Verification

CORD provides multiple layers of safety:

1. **Compile-Time Checks**
   - Type validation
   - Deadlock detection
   - Resource bound verification

2. **Runtime Enforcement**
   - Budget limits
   - Timeout enforcement
   - Circuit breakers
   - Rate limiting

3. **Identity & Access**
   - SPIFFE/SPIRE integration
   - mTLS between agents
   - Policy-based access control

4. **Observability**
   - Complete execution traces
   - State snapshots
   - Performance metrics

## 🌐 Integration

### Model Context Protocol (MCP)
CORD agents can connect to any MCP-compliant data source:

```cord
agent "data_agent" {
  tools = ["mcp://google-drive", "mcp://slack", "mcp://github"]
}
```

### Agent Protocol
Interoperate with agents from other frameworks:

```cord
agent "external_agent" {
  type = "agent_protocol"
  endpoint = "https://api.example.com/agent"
}
```

## 🎓 Documentation

- [Language Reference](docs/language_reference.md)
- [Runtime Architecture](docs/runtime_architecture.md)
- [Protocol Library](docs/protocols.md)
- [Best Practices](docs/best_practices.md)
- [API Reference](docs/api_reference.md)

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

CORD builds upon the shoulders of giants:

- **Temporal.io** - Durable execution engine
- **Lark** - Parser toolkit
- **Z3** - Constraint solver for verification
- **SPIFFE/SPIRE** - Identity framework
- **Anthropic MCP** - Model Context Protocol

## 📞 Contact

- **Issues**: [GitHub Issues](https://github.com/yourusername/cord-project/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/cord-project/discussions)
- **Email**: cord@example.com

---

**Built with ❤️ for the future of multi-agent AI systems**
