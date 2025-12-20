# CORD Language Reference

## Table of Contents

1. [Introduction](#introduction)
2. [Basic Syntax](#basic-syntax)
3. [Agent Definitions](#agent-definitions)
4. [Swarm Definitions](#swarm-definitions)
5. [Protocol Definitions](#protocol-definitions)
6. [Schema Definitions](#schema-definitions)
7. [Type System](#type-system)
8. [Flow Control](#flow-control)
9. [Memory Management](#memory-management)
10. [Policy Configuration](#policy-configuration)

## Introduction

CORD (Coordination of Resilient Decentralized Intelligence) is a declarative Domain-Specific Language designed for defining multi-agent AI systems. This reference provides comprehensive documentation of the language syntax and semantics.

## Basic Syntax

### Comments

```cord
// Single-line comment

/*
  Multi-line comment
  Can span multiple lines
*/
```

### Imports

```cord
import "path/to/file.cord"
import "schemas/common.cord" as common
```

## Agent Definitions

Agents are the fundamental units of computation in CORD. Each agent represents an autonomous entity with specific capabilities.

### Basic Agent

```cord
agent "agent_name" {
  model = "gpt-4"
  role  = "Description of agent's role"
  
  interface {
    input  = schema.InputType
    output = schema.OutputType
  }
  
  constraints {
    timeout = "30s"
    budget  = "$1.00"
    retries = 3
  }
  
  tools = ["tool1", "tool2"]
}
```

### Agent Properties

#### `model` (required)
Specifies the LLM model to use.

```cord
model = "gpt-4-turbo"
model = "claude-3-opus"
model = "gpt-3.5-turbo"
```

#### `role` (optional)
Describes the agent's purpose and behavior.

```cord
role = "Financial Analyst specializing in tech stocks"
```

#### `type` (optional)
Specifies special agent types.

```cord
type = "human"           // Requires human input
type = "agent_protocol"  // External agent via Agent Protocol
```

#### `interface` (required)
Defines input and output types.

```cord
interface {
  input  = string
  output = schema.CustomType
}
```

#### `constraints` (optional)
Sets operational limits.

```cord
constraints {
  timeout     = "45s"      // Maximum execution time
  budget      = "$2.00"    // Maximum API cost
  retries     = 3          // Number of retry attempts
  max_tokens  = 4000       // Maximum token usage
}
```

#### `tools` (optional)
Lists available tools/functions.

```cord
tools = ["web_search", "calculator", "mcp://google-drive"]
```

## Swarm Definitions

Swarms define the coordination logic between multiple agents.

### Basic Swarm

```cord
swarm "swarm_name" {
  memory {
    variable1: type1
    variable2: type2
  }

  flow {
    // Coordination logic here
  }

  policy {
    // Global policies
  }
}
```

### Memory Block

Defines shared state accessible to all agents in the swarm.

```cord
memory {
  user_input: string
  results: list<schema.Result>
  counter: int
  config: map<string, string>
}
```

Access memory variables:

```cord
flow {
  memory.user_input = "Hello"
  result = agent.process(input=memory.user_input)
}
```

### Flow Block

Defines the execution logic and data flow.

```cord
flow {
  // Sequential execution
  result1 = agent1.action(input=data)
  result2 = agent2.action(input=result1)
  
  // Parallel execution
  parallel {
    result_a = agent_a.action()
    result_b = agent_b.action()
  }
  
  // Conditional logic
  if condition {
    // statements
  } else {
    // statements
  }
  
  // Pattern matching
  result match {
    case "option1" => action1()
    case "option2" => action2()
  }
  
  // Loops
  for item in list {
    process(item)
  }
  
  while condition {
    // statements
  }
  
  return final_result
}
```

### Policy Block

Defines global policies for error handling and resource management.

```cord
policy {
  on_error        = "circuit_breaker"      // Error handling strategy
  concurrency     = 10                     // Max parallel executions
  max_iterations  = 5                      // Max loop iterations
  circuit_breaker = "5_errors_per_minute"  // Circuit breaker threshold
  rate_limit      = "100/minute"           // Rate limiting
}
```

#### Error Handling Strategies

- `"retry_with_backoff"` - Exponential backoff retry
- `"circuit_breaker"` - Stop after threshold
- `"escalate_to_human"` - Route to human agent
- `"rollback_and_retry"` - Saga pattern rollback
- `"fail_fast"` - Immediate failure

## Protocol Definitions

Protocols define standardized interaction patterns between agents.

```cord
protocol "protocol_name" {
  type = "turn_based"  // or "auction", "voting", "debate"
  
  rules {
    max_rounds = 5
    timeout_per_turn = "30s"
    require_consensus = true
  }
}
```

### Built-in Protocol Types

#### Turn-Based
```cord
protocol "debate" {
  type = "turn_based"
  rounds = 5
  
  rules {
    forbid_repetition = true
    require_citation = true
  }
}
```

#### Voting
```cord
protocol "consensus" {
  type = "voting"
  consensus = "majority"  // or "unanimous", "plurality"
  
  rules {
    min_voters = 3
    timeout = "60s"
  }
}
```

#### Auction
```cord
protocol "task_auction" {
  type = "auction"
  mechanism = "sealed_bid"  // or "open_bid", "vickrey"
  
  rules {
    min_bid = 0.1
    max_bid = 10.0
    timeout = "30s"
  }
}
```

## Schema Definitions

Schemas define structured data types.

```cord
schema MarketData {
  ticker: string
  price: float
  volume: int
  timestamp: string
  metadata: map<string, string>
}

schema InvestmentThesis {
  recommendation: string  // "BUY", "SELL", "HOLD"
  confidence: float
  reasoning: string
  risk_factors: list<string>
}
```

### Default Values

```cord
schema Config {
  timeout: int = 30
  retries: int = 3
  enabled: bool = true
}
```

## Type System

### Primitive Types

- `string` - Text data
- `int` - Integer numbers
- `float` - Floating-point numbers
- `bool` - Boolean (true/false)
- `file` - File reference
- `image` - Image data
- `embedding` - Vector embedding

### Complex Types

#### List
```cord
list<string>
list<int>
list<schema.CustomType>
```

#### Map
```cord
map<string, int>
map<string, schema.CustomType>
```

#### Optional
```cord
optional<string>
optional<schema.CustomType>
```

### Type References

```cord
schema.TypeName
primitive_type
complex_type<inner_type>
```

## Flow Control

### Sequential Execution

```cord
result1 = agent1.action()
result2 = agent2.action(input=result1)
result3 = agent3.action(input=result2)
```

### Parallel Execution

```cord
parallel {
  result_a = agent_a.action()
  result_b = agent_b.action()
  result_c = agent_c.action()
}

// All results available after parallel block
combined = merge(result_a, result_b, result_c)
```

### Conditional Statements

```cord
if condition {
  // true branch
} else {
  // false branch
}
```

### Pattern Matching

```cord
value match {
  case "option1" => action1()
  case "option2" => action2()
  case "option3" => action3()
}
```

### Loops

#### For Loop
```cord
for item in collection {
  process(item)
}
```

#### While Loop
```cord
while condition {
  // statements
}
```

### Return Statement

```cord
return result
```

## Memory Management

### Reading Memory

```cord
value = memory.variable_name
```

### Writing Memory

```cord
memory.variable_name = value
```

### Memory Scope

Memory is scoped to the swarm execution. Each swarm instance has isolated memory.

## Policy Configuration

### Concurrency Control

```cord
policy {
  concurrency = 10  // Max parallel agent executions
}
```

### Error Handling

```cord
policy {
  on_error = "retry_with_backoff"
}
```

### Resource Limits

```cord
policy {
  max_iterations = 5
  rate_limit = "100/minute"
  circuit_breaker = "5_errors_per_minute"
}
```

## Best Practices

1. **Always define interfaces** - Explicit input/output types prevent errors
2. **Set timeouts** - Prevent runaway executions
3. **Use budgets** - Control API costs
4. **Limit iterations** - Prevent infinite loops
5. **Handle errors** - Define clear error policies
6. **Document roles** - Clear agent descriptions improve behavior
7. **Use schemas** - Structured data is easier to validate
8. **Test incrementally** - Start simple, add complexity gradually

## Examples

See the `/examples` directory for complete working examples:

- `financial_analyst.cord`
- `research_assistant.cord`
- `customer_service.cord`
- `code_generation.cord`
