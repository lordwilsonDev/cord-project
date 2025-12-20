# CORD Quick Start Guide

Get up and running with CORD in 5 minutes!

## Installation

```bash
# Install CORD
pip install cord-lang

# Verify installation
cord --version
```

## Create Your First Project

```bash
# Initialize a new project
cord init hello-cord
cd hello-cord
```

## Your First Swarm

The project comes with a sample swarm in `swarms/hello_world.cord`:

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

swarm "hello_world" {
  memory {
    name: string
    greeting: string
  }

  flow {
    memory.greeting = greeter.greet(name=memory.name)
    return memory.greeting
  }
  
  policy {
    on_error = "retry_with_backoff"
    max_iterations = 5
  }
}
```

## Compile and Validate

```bash
# Compile the swarm
cord compile swarms/hello_world.cord

# Validate it
cord validate swarms/hello_world.cord
```

## Visualize the Topology

```bash
cord visualize swarms/hello_world.cord
```

Output:
```
============================================================
SWARM TOPOLOGY
============================================================

AGENT: greeter
  Model: gpt-3.5-turbo
  Role: Friendly Greeter

SWARM: hello_world
  Memory Variables: 2
  Flow Statements: 2
============================================================
```

## What's Next?

### Learn the Language

Read the [Language Reference](language_reference.md) to understand:
- Agent definitions
- Swarm coordination
- Type system
- Flow control
- Protocols

### Explore Examples

Check out the `/examples` directory:
- `financial_analyst.cord` - Investment analysis with parallel data gathering
- `research_assistant.cord` - Multi-source research with fact-checking
- `customer_service.cord` - Intelligent ticket routing
- `code_generation.cord` - Iterative code generation with testing

### Build Something Real

Follow the [Developer Guide](developer_guide.md) to:
- Implement custom agents
- Create complex workflows
- Use protocols for coordination
- Deploy to production

## Common Patterns

### Pattern 1: Parallel Data Gathering

```cord
flow {
  parallel {
    data1 = source1.fetch()
    data2 = source2.fetch()
    data3 = source3.fetch()
  }
  
  combined = merge(data1, data2, data3)
}
```

### Pattern 2: Conditional Routing

```cord
flow {
  classification = classifier.classify(input=memory.data)
  
  classification.category match {
    case "urgent"   => urgent_handler.handle()
    case "normal"   => normal_handler.handle()
    case "low"      => low_handler.handle()
  }
}
```

### Pattern 3: Human Approval

```cord
agent "approver" {
  type = "human"
  
  constraints {
    timeout = "24h"
  }
}

flow {
  proposal = agent.generate_proposal()
  decision = approver.review(proposal=proposal)
  
  if decision.approved {
    executor.execute(proposal)
  }
}
```

## Getting Help

- **Documentation**: [docs/](../docs/)
- **Examples**: [examples/](../examples/)
- **Issues**: [GitHub Issues](https://github.com/yourusername/cord-project/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/cord-project/discussions)

## Tips for Success

1. ✅ Always define agent interfaces
2. ✅ Set timeouts and budgets
3. ✅ Use `max_iterations` to prevent infinite loops
4. ✅ Test incrementally
5. ✅ Use meaningful names
6. ✅ Handle errors explicitly

Happy building! 🚀
