export const EXAMPLES = [
  {
    title: "Hello World",
    description: "Simple greeting agent to get started",
    code: `# Hello World Example
# A simple CORD swarm with one agent

swarm "hello_world" {
  memory {
    greeting: string
  }

  flow {
    greeting = greeter.say_hello()
    memory.greeting = greeting
  }

  policy {
    on_error = "retry"
    max_retries = 3
  }
}

agent "greeter" {
  model = "gpt-4"
  role = "Friendly Assistant"
  
  interface {
    output = string
  }
  
  constraints {
    timeout = "10s"
    budget = "$0.10"
  }
}
`
  },
  {
    title: "Research Pipeline",
    description: "Multi-agent research workflow with analysis",
    code: `# Research Pipeline Example
# Demonstrates sequential agent coordination

swarm "research_pipeline" {
  memory {
    topic: string
    data: list
    analysis: string
    report: string
  }

  flow {
    # Step 1: Gather data
    data = researcher.gather(topic=memory.topic)
    
    # Step 2: Analyze findings
    analysis = analyst.analyze(data=data)
    
    # Step 3: Write report
    report = writer.write(analysis=analysis)
    
    memory.report = report
  }

  policy {
    on_error = "retry_with_backoff"
    max_retries = 3
    timeout = "5m"
  }
}

agent "researcher" {
  model = "gpt-4"
  role = "Research Specialist"
  
  interface {
    input = { topic: string }
    output = list
  }
  
  constraints {
    timeout = "60s"
    budget = "$0.50"
  }
}

agent "analyst" {
  model = "gpt-4"
  role = "Data Analyst"
  
  interface {
    input = { data: list }
    output = string
  }
  
  constraints {
    timeout = "45s"
    budget = "$0.75"
  }
}

agent "writer" {
  model = "gpt-4"
  role = "Technical Writer"
  
  interface {
    input = { analysis: string }
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget = "$0.50"
  }
}
`
  },
  {
    title: "Parallel Processing",
    description: "Execute multiple agents in parallel",
    code: `# Parallel Processing Example
# Demonstrates concurrent agent execution

swarm "parallel_analysis" {
  memory {
    document: string
    results: map
  }

  flow {
    # Run multiple analyses in parallel
    results = parallel {
      sentiment = sentiment_analyzer.analyze(memory.document)
      entities = entity_extractor.extract(memory.document)
      summary = summarizer.summarize(memory.document)
    }
    
    memory.results = results
  }

  policy {
    on_error = "continue"
    concurrency = 3
  }
}

agent "sentiment_analyzer" {
  model = "gpt-3.5-turbo"
  role = "Sentiment Analyst"
  
  interface {
    input = string
    output = { score: float, label: string }
  }
  
  constraints {
    timeout = "20s"
    budget = "$0.10"
  }
}

agent "entity_extractor" {
  model = "gpt-3.5-turbo"
  role = "Entity Extractor"
  
  interface {
    input = string
    output = list
  }
  
  constraints {
    timeout = "20s"
    budget = "$0.10"
  }
}

agent "summarizer" {
  model = "gpt-3.5-turbo"
  role = "Summarizer"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "20s"
    budget = "$0.10"
  }
}
`
  },
  {
    title: "Conditional Routing",
    description: "Route tasks based on agent decisions",
    code: `# Conditional Routing Example
# Demonstrates decision-based workflow branching

swarm "customer_support" {
  memory {
    ticket: string
    category: string
    response: string
  }

  flow {
    # Classify the ticket
    category = classifier.classify(memory.ticket)
    
    # Route based on category
    category match {
      case "billing" => {
        response = billing_agent.handle(memory.ticket)
      }
      case "technical" => {
        response = tech_agent.handle(memory.ticket)
      }
      case "sales" => {
        response = sales_agent.handle(memory.ticket)
      }
      default => {
        response = general_agent.handle(memory.ticket)
      }
    }
    
    memory.response = response
  }

  policy {
    on_error = "escalate_to_human"
    max_retries = 2
  }
}

agent "classifier" {
  model = "gpt-3.5-turbo"
  role = "Ticket Classifier"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "10s"
    budget = "$0.05"
  }
}

agent "billing_agent" {
  model = "gpt-4"
  role = "Billing Specialist"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget = "$0.25"
  }
}

agent "tech_agent" {
  model = "gpt-4"
  role = "Technical Support"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "45s"
    budget = "$0.50"
  }
}

agent "sales_agent" {
  model = "gpt-4"
  role = "Sales Representative"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget = "$0.25"
  }
}

agent "general_agent" {
  model = "gpt-3.5-turbo"
  role = "General Support"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "20s"
    budget = "$0.15"
  }
}
`
  },
  {
    title: "Human-in-the-Loop",
    description: "Include human approval in the workflow",
    code: `# Human-in-the-Loop Example
# Demonstrates human approval gates

swarm "content_moderation" {
  memory {
    content: string
    ai_decision: string
    final_decision: string
  }

  flow {
    # AI makes initial decision
    ai_decision = moderator.review(memory.content)
    
    # If flagged, require human review
    ai_decision match {
      case "flagged" => {
        final_decision = human_reviewer.review({
          content: memory.content,
          ai_reason: ai_decision
        })
      }
      case "approved" => {
        final_decision = "approved"
      }
    }
    
    memory.final_decision = final_decision
  }

  policy {
    on_error = "escalate_to_human"
  }
}

agent "moderator" {
  model = "gpt-4"
  role = "Content Moderator"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "15s"
    budget = "$0.20"
  }
}

agent "human_reviewer" {
  type = "human"
  interface = "slack_webhook"
  
  constraints {
    timeout = "24h"
  }
}
`
  }
];
