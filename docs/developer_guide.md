# CORD Developer Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Architecture Overview](#architecture-overview)
3. [Getting Started](#getting-started)
4. [Building Your First Swarm](#building-your-first-swarm)
5. [Advanced Features](#advanced-features)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)
8. [API Reference](#api-reference)

## Introduction

Welcome to the CORD Developer Guide! This guide will help you understand how to build production-ready multi-agent systems using CORD.

### What is CORD?

CORD (Coordination of Resilient Decentralized Intelligence) is a Domain-Specific Language (DSL) designed to solve the "coordination crisis" in multi-agent AI systems. Instead of writing imperative code with manual retry logic, state management, and error handling, CORD lets you declare *what* your swarm should do, and the runtime handles *how* to do it reliably.

### Key Benefits

- **Declarative Syntax**: Focus on business logic, not boilerplate
- **Type Safety**: Catch errors at compile-time
- **Durable Execution**: Automatic retries and state persistence
- **Formal Verification**: Detect deadlocks and infinite loops before deployment
- **Protocol Library**: Reusable coordination patterns

## Architecture Overview

### The CORD Stack

```
┌─────────────────────────────────────────┐
│     Your .cord Files (DSL)              │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│     CORD Compiler                       │
│  • Parser (Lark)                        │
│  • Semantic Validator                   │
│  • Type Checker                         │
│  • Deadlock Detector                    │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│     CORD Runtime                        │
│  • Executor (async)                     │
│  • State Manager                        │
│  • Protocol Engine                      │
│  • Agent Interface                      │
└─────────────────────────────────────────┘
```

### Core Components

#### 1. Compiler

- **Parser**: Converts `.cord` files to Abstract Syntax Trees (AST)
- **Validator**: Performs semantic validation and type checking
- **Type System**: Ensures data flows correctly between agents

#### 2. Runtime

- **Executor**: Runs swarms with durable execution guarantees
- **State Manager**: Persists state for crash recovery
- **Agent Interface**: Standard interface for all agent types

#### 3. Protocol Library

- **Debate**: Turn-based argumentation
- **Voting**: Consensus mechanisms
- **Auction**: Task allocation
- **Handoff**: Agent-to-agent delegation

## Getting Started

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/cord-project.git
cd cord-project

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install CORD
pip install -e .

# Verify installation
cord --version
```

### Project Structure

```
my-cord-project/
├── swarms/          # Swarm definitions (.cord files)
├── agents/          # Agent implementations (Python)
├── schemas/         # Data schemas
├── protocols/       # Custom protocols
├── tests/           # Test files
└── README.md
```

### Initialize a New Project

```bash
cord init my-project
cd my-project
```

## Building Your First Swarm

### Step 1: Define an Agent

Create `swarms/greeter.cord`:

```cord
agent "greeter" {
  model = "gpt-3.5-turbo"
  role  = "Friendly Greeter"
  
  interface {
    input  = string
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget  = "$0.50"
    retries = 3
  }
}
```

**Key Points:**
- `model`: The LLM to use
- `role`: Describes the agent's behavior
- `interface`: Defines input/output types
- `constraints`: Sets operational limits

### Step 2: Define a Swarm

```cord
swarm "greeting_service" {
  memory {
    user_name: string
    greeting: string
  }

  flow {
    memory.greeting = greeter.greet(name=memory.user_name)
    return memory.greeting
  }
  
  policy {
    on_error = "retry_with_backoff"
    max_iterations = 5
  }
}
```

**Key Points:**
- `memory`: Shared state for the swarm
- `flow`: Execution logic
- `policy`: Error handling and resource limits

### Step 3: Compile and Validate

```bash
cord compile swarms/greeter.cord
```

This will:
1. Parse the syntax
2. Validate semantics
3. Check types
4. Detect potential issues

### Step 4: Implement the Agent

Create `agents/greeter.py`:

```python
import asyncio
from cord.runtime.agent_interface import AgentInterface, AgentConfig, AgentType

class GreeterAgent(AgentInterface):
    async def execute(self, request):
        name = request.arguments.get('name', 'World')
        greeting = f"Hello, {name}! Welcome to CORD!"
        
        return AgentResponse(
            success=True,
            result=greeting
        )
```

### Step 5: Run the Swarm

```python
import asyncio
from cord.compiler.parser import CordParser
from cord.runtime.executor import SwarmExecutor
from agents.greeter import GreeterAgent

async def main():
    # Parse the CORD file
    parser = CordParser()
    ast = parser.parse_file('swarms/greeter.cord')
    
    # Get the swarm definition
    swarm_def = ast.definitions[1]  # The swarm
    
    # Create agent instances
    greeter = GreeterAgent(AgentConfig(
        name="greeter",
        agent_type=AgentType.LLM,
        model="gpt-3.5-turbo"
    ))
    
    # Create executor
    executor = SwarmExecutor(swarm_def, agents={'greeter': greeter})
    
    # Run the swarm
    result = await executor.execute({'user_name': 'Alice'})
    
    print(f"Result: {result.result}")
    print(f"Execution time: {result.execution_time:.2f}s")

asyncio.run(main())
```

## Advanced Features

### Parallel Execution

```cord
flow {
  // Execute multiple agents in parallel
  parallel {
    data1 = agent1.fetch()
    data2 = agent2.fetch()
    data3 = agent3.fetch()
  }
  
  // All results available here
  combined = merge(data1, data2, data3)
}
```

### Conditional Routing

```cord
flow {
  analysis = analyst.analyze(data=memory.input)
  
  analysis.recommendation match {
    case "approve" => approver.approve()
    case "reject"  => rejector.reject()
    case "review"  => reviewer.review()
  }
}
```

### Loops with Safety

```cord
flow {
  counter = 0
  
  while counter < 10 {
    result = processor.process(iteration=counter)
    counter = counter + 1
  }
}

policy {
  max_iterations = 10  // Safety limit
}
```

### Human-in-the-Loop

```cord
agent "approver" {
  type = "human"
  interface = "slack_webhook"
  
  interface {
    input  = schema.ApprovalRequest
    output = schema.ApprovalDecision
  }
  
  constraints {
    timeout = "24h"  // Wait for human response
  }
}
```

### Custom Schemas

```cord
schema MarketData {
  ticker: string
  price: float
  volume: int
  timestamp: string
}

schema InvestmentThesis {
  recommendation: string
  confidence: float
  reasoning: string
  risk_factors: list<string>
}
```

### Using Protocols

```cord
import "protocols/debate.cord"

swarm "research_debate" {
  flow {
    // Use debate protocol
    result = debate.execute(
      participants=[analyst1, analyst2, analyst3],
      topic=memory.research_question
    )
  }
}
```

## Best Practices

### 1. Always Define Interfaces

✅ **Good:**
```cord
agent "analyzer" {
  interface {
    input  = schema.RawData
    output = schema.Analysis
  }
}
```

❌ **Bad:**
```cord
agent "analyzer" {
  // No interface - runtime errors likely
}
```

### 2. Set Appropriate Timeouts

✅ **Good:**
```cord
constraints {
  timeout = "45s"  // Reasonable for LLM call
}
```

❌ **Bad:**
```cord
constraints {
  timeout = "5m"  // Too long, blocks other work
}
```

### 3. Use Budgets to Control Costs

```cord
constraints {
  budget = "$2.00"  // Prevents runaway costs
}
```

### 4. Always Set max_iterations

```cord
policy {
  max_iterations = 10  // Prevents infinite loops
}
```

### 5. Handle Errors Explicitly

```cord
policy {
  on_error = "circuit_breaker"  // Stop after threshold
  circuit_breaker = "5_errors_per_minute"
}
```

### 6. Use Meaningful Names

✅ **Good:**
```cord
agent "financial_analyst" { ... }
agent "risk_assessor" { ... }
```

❌ **Bad:**
```cord
agent "agent1" { ... }
agent "agent2" { ... }
```

### 7. Document Complex Logic

```cord
flow {
  // First, gather data from multiple sources in parallel
  parallel {
    market_data = scraper.fetch()
    news_data = news_agent.fetch()
  }
  
  // Then analyze the combined data
  analysis = analyst.analyze(market_data, news_data)
  
  // Finally, make a decision based on confidence
  if analysis.confidence > 0.8 {
    executor.execute(analysis)
  }
}
```

## Troubleshooting

### Common Issues

#### 1. Parsing Errors

**Error:** `SyntaxError: Failed to parse CORD code`

**Solution:** Check for:
- Missing closing braces `}`
- Incorrect string quotes (use `"` not `'`)
- Invalid keywords

#### 2. Validation Errors

**Error:** `Agent 'xyz' is not defined`

**Solution:** Ensure all referenced agents are defined before use.

#### 3. Type Mismatches

**Error:** `Type mismatch: cannot assign int to string`

**Solution:** Check that agent outputs match expected inputs.

#### 4. Infinite Loop Warnings

**Warning:** `Loop may not terminate`

**Solution:** Add `max_iterations` to your policy block.

### Debugging Tips

1. **Use Verbose Mode:**
   ```bash
   cord compile swarm.cord --verbose
   ```

2. **Visualize Your Swarm:**
   ```bash
   cord visualize swarm.cord
   ```

3. **Check Validation:**
   ```bash
   cord validate swarm.cord
   ```

4. **Test Incrementally:**
   - Start with a simple swarm
   - Add one agent at a time
   - Test after each addition

## API Reference

### CLI Commands

```bash
# Initialize project
cord init <project-name>

# Compile CORD file
cord compile <file.cord>

# Validate CORD file
cord validate <file.cord>

# Run swarm
cord run <file.cord> --input '{"key": "value"}'

# Visualize topology
cord visualize <file.cord>

# Show version
cord version
```

### Python API

#### Parsing

```python
from cord.compiler.parser import CordParser

parser = CordParser()
ast = parser.parse_file('swarm.cord')
```

#### Validation

```python
from cord.compiler.validator import CordValidator

validator = CordValidator()
result = validator.validate(ast)

if result.is_valid:
    print("Valid!")
else:
    print(result)
```

#### Execution

```python
from cord.runtime.executor import SwarmExecutor

executor = SwarmExecutor(swarm_def, agents)
result = await executor.execute(initial_memory)
```

#### Agent Creation

```python
from cord.runtime.agent_interface import AgentFactory, AgentConfig, AgentType

config = AgentConfig(
    name="my_agent",
    agent_type=AgentType.LLM,
    model="gpt-4"
)

agent = AgentFactory.create_agent(config, llm_client=client)
```

## Next Steps

1. **Explore Examples**: Check the `/examples` directory
2. **Read the Language Reference**: See `docs/language_reference.md`
3. **Join the Community**: GitHub Discussions
4. **Contribute**: See `CONTRIBUTING.md`

## Resources

- [Language Reference](language_reference.md)
- [Protocol Library](protocols.md)
- [API Reference](api_reference.md)
- [GitHub Repository](https://github.com/yourusername/cord-project)
- [Examples](../examples/)

---

**Happy Coordinating! 🚀**
