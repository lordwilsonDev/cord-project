# CORD Tutorial: From Zero to Production-Ready Agent Swarms

## Table of Contents
1. [Introduction](#introduction)
2. [Your First CORD Swarm](#your-first-cord-swarm)
3. [Understanding the Basics](#understanding-the-basics)
4. [Advanced Patterns](#advanced-patterns)
5. [Production Deployment](#production-deployment)
6. [Troubleshooting](#troubleshooting)

---

## Introduction

Welcome to CORD! This tutorial will take you from complete beginner to building production-ready multi-agent AI systems.

### What You'll Learn
- How to define agents declaratively
- How to coordinate multiple agents
- How to handle errors and retries
- How to deploy to production

### Prerequisites
- Basic understanding of AI/LLMs
- Python 3.8+ installed
- 30 minutes of your time

---

## Your First CORD Swarm

### Step 1: Installation

```bash
# Clone or navigate to the CORD project
cd ~/Desktop/cord-project

# Install CORD
pip3 install -e .

# Verify installation
cord version
```

### Step 2: Create Your First Swarm

Create a file called `hello_swarm.cord`:

```cord
# hello_swarm.cord - Your first CORD program!

# Define a simple agent
agent "greeter" {
  model = "gpt-4-turbo"
  role = "Friendly Greeter"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "10s"
    budget = "$0.10"
  }
}

# Define a swarm that uses the agent
swarm "hello_world" {
  memory {
    user_name: string
    greeting: string
  }
  
  flow {
    # Call the greeter agent
    greeting = greeter.greet(memory.user_name)
    
    # Store the result
    memory.greeting = greeting
  }
}

export swarm.hello_world
```

### Step 3: Run Your Swarm

```bash
# Validate the syntax
cord validate hello_swarm.cord

# Run the swarm
cord run hello_swarm.cord --input '{"user_name": "Alice"}'
```

**Congratulations!** 🎉 You just created and ran your first CORD swarm!

---

## Understanding the Basics

### Anatomy of a CORD Program

Every CORD program has three main components:

#### 1. Schemas (Optional but Recommended)

Schemas define the shape of your data:

```cord
schema User {
  id: string
  name: string
  email: string
  age: int
}

schema Report {
  title: string
  content: string
  created_at: string
}
```

#### 2. Agents (The Workers)

Agents are the individual AI units that perform tasks:

```cord
agent "researcher" {
  model = "gpt-4-turbo"        # Which LLM to use
  role = "Research Specialist"  # What the agent does
  
  interface {
    input = string              # What it receives
    output = schema.Report      # What it produces
  }
  
  constraints {
    timeout = "30s"             # Max execution time
    budget = "$0.50"            # Max cost per call
    retries = 3                 # How many retries on failure
  }
  
  tools = [                     # External tools it can use
    "search_web",
    "read_documents"
  ]
}
```

#### 3. Swarms (The Coordinators)

Swarms define how agents work together:

```cord
swarm "research_pipeline" {
  memory {
    topic: string
    report: schema.Report?
  }
  
  flow {
    # Sequential execution
    report = researcher.research(memory.topic)
    memory.report = report
  }
}
```

### Key Concepts

#### Memory
Memory is the shared state between agents:

```cord
memory {
  counter: int = 0           # With default value
  result: string?            # Optional (can be null)
  data: list<string>         # List of strings
}
```

#### Flow Control

**Sequential:**
```cord
flow {
  step1 = agent1.do_something()
  step2 = agent2.do_something_else(step1)
}
```

**Parallel:**
```cord
flow {
  parallel {
    result1 = agent1.task1()
    result2 = agent2.task2()
  }
  # Both complete before continuing
}
```

**Conditional:**
```cord
flow {
  result = agent.analyze(data)
  
  if (result.score > 0.8) {
    high_quality_handler.process(result)
  } else {
    low_quality_handler.process(result)
  }
}
```

**Loops:**
```cord
flow {
  for item in memory.items {
    processed = processor.process(item)
    memory.results.append(processed)
  }
}
```

---

## Advanced Patterns

### Pattern 1: The Pipeline

Chain agents in sequence, each building on the previous:

```cord
swarm "content_pipeline" {
  flow {
    # Research → Write → Edit → Publish
    research = researcher.gather_info(topic)
    draft = writer.create_draft(research)
    final = editor.polish(draft)
    published = publisher.publish(final)
  }
}
```

### Pattern 2: The Router

Route work to specialized agents based on content:

```cord
swarm "customer_service" {
  flow {
    ticket = intake.receive()
    
    ticket.category match {
      case "billing"   => billing_agent.handle(ticket)
      case "technical" => tech_agent.handle(ticket)
      case "sales"     => sales_agent.handle(ticket)
      case _           => general_agent.handle(ticket)
    }
  }
}
```

### Pattern 3: The Consensus

Multiple agents vote on a decision:

```cord
protocol "voting" {
  type = "majority_vote"
  min_votes = 3
}

swarm "content_moderation" {
  flow {
    parallel {
      vote1 = moderator1.review(content)
      vote2 = moderator2.review(content)
      vote3 = moderator3.review(content)
    }
    
    decision = consensus([vote1, vote2, vote3])
  }
}
```

### Pattern 4: The Saga (Transactions)

Handle multi-step processes with rollback:

```cord
swarm "booking_system" {
  flow {
    # Book flight
    action {
      flight = flight_agent.book(details)
    } compensate {
      flight_agent.cancel(flight.id)
    }
    
    # Book hotel
    action {
      hotel = hotel_agent.book(details)
    } compensate {
      hotel_agent.cancel(hotel.id)
    }
    
    # If anything fails, both are cancelled automatically
  }
}
```

### Pattern 5: Human-in-the-Loop

Pause for human approval:

```cord
agent "approver" {
  type = "human"
  interface = "slack_webhook"
  timeout = "24h"
}

swarm "expense_approval" {
  flow {
    analysis = analyzer.review(expense)
    
    if (expense.amount > 1000) {
      # Require human approval for large expenses
      decision = approver.review({
        expense: expense,
        analysis: analysis
      })
      
      if (decision.approved == false) {
        return  # Stop processing
      }
    }
    
    payment.process(expense)
  }
}
```

---

## Production Deployment

### Step 1: Add Monitoring

```cord
swarm "production_swarm" {
  # ... your flow ...
  
  observability {
    trace_all_steps = true
    log_level = "info"
    
    metrics = [
      "execution_time",
      "success_rate",
      "cost_per_execution"
    ]
  }
}
```

### Step 2: Add Error Handling

```cord
swarm "resilient_swarm" {
  # ... your flow ...
  
  policy {
    on_error = "retry_with_backoff"
    max_retries = 3
    
    circuit_breaker {
      failure_threshold = 5
      timeout = "60s"
    }
    
    rate_limit = "100/minute"
    cost_limit = "$10.00"
  }
}
```

### Step 3: Add Security

```cord
swarm "secure_swarm" {
  # ... your flow ...
  
  security {
    require_authentication = true
    encrypt_data = true
    audit_all_access = true
  }
}
```

### Step 4: Deploy with Docker

```bash
# Build the Docker image
docker build -t my-cord-swarm .

# Run the container
docker run -d \
  -e OPENAI_API_KEY=$OPENAI_API_KEY \
  -p 8080:8080 \
  my-cord-swarm
```

### Step 5: Monitor in Production

```bash
# Start the monitoring dashboard
cord dashboard --port 8080

# View in browser
open http://localhost:8080
```

---

## Troubleshooting

### Common Issues

#### Issue: "Agent timeout"

**Solution:** Increase the timeout in constraints:
```cord
constraints {
  timeout = "60s"  # Increase from 30s
}
```

#### Issue: "Schema validation failed"

**Solution:** Check that your data matches the schema:
```cord
# Make sure output matches the schema
schema Report {
  title: string      # Required
  content: string    # Required
  date: string?      # Optional (note the ?)
}
```

#### Issue: "Budget exceeded"

**Solution:** Increase budget or optimize prompts:
```cord
constraints {
  budget = "$1.00"  # Increase budget
}
```

#### Issue: "Deadlock detected"

**Solution:** Add a termination condition:
```cord
flow {
  loop {
    result = agent.process()
    if (result.done) break
  } max_iterations = 10  # Prevent infinite loops
}
```

### Getting Help

1. **Check the docs:** `docs/` folder
2. **Run validation:** `cord validate your_file.cord`
3. **Enable debug logging:** `cord run --debug your_file.cord`
4. **Check the dashboard:** `cord dashboard`

---

## Next Steps

### Learn More

1. **Read the examples:**
   - `examples/financial_analyst.cord` - Financial analysis
   - `examples/ecommerce_order_processing.cord` - E-commerce workflow
   - `examples/healthcare_diagnosis.cord` - Medical diagnosis

2. **Explore advanced features:**
   - Read `docs/ADVANCED_FEATURES.md`
   - Try the protocols in `cord/protocols/`

3. **Build something real:**
   - Start with a simple use case
   - Add complexity gradually
   - Monitor and optimize

### Best Practices

✅ **DO:**
- Use schemas for type safety
- Add timeouts and budgets
- Enable monitoring in production
- Test with `cord validate` before deploying
- Use human-in-the-loop for critical decisions

❌ **DON'T:**
- Skip error handling
- Ignore cost limits
- Deploy without testing
- Create infinite loops without max_iterations
- Store sensitive data in memory without encryption

---

## Conclusion

You now know how to:
- ✅ Create agents and swarms
- ✅ Coordinate multiple agents
- ✅ Handle errors gracefully
- ✅ Deploy to production
- ✅ Monitor and optimize

**Welcome to the world of declarative agent coordination!** 🚀

Now go build something amazing with CORD!
