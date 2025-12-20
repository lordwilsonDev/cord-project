# CORD Agent Library

<div align="center">
  <h2>📚 Pre-Built Agents, Protocols, and Swarms</h2>
  <p>A curated collection of production-ready CORD components</p>
</div>

## Overview

The CORD Agent Library provides a comprehensive collection of pre-built, tested, and documented agents, protocols, and swarms that you can use immediately in your projects.

## Structure

```
library/
├── agents/          # Individual agent definitions
│   ├── research/    # Research and analysis agents
│   ├── content/     # Content creation agents
│   ├── code/        # Code-related agents
│   ├── data/        # Data processing agents
│   └── business/    # Business process agents
├── protocols/       # Coordination protocols
│   ├── consensus/   # Consensus mechanisms
│   ├── negotiation/ # Negotiation protocols
│   └── workflow/    # Workflow patterns
├── swarms/          # Complete multi-agent systems
│   ├── research/    # Research pipelines
│   ├── content/     # Content creation workflows
│   ├── development/ # Software development
│   └── business/    # Business processes
└── schemas/         # Reusable data schemas
```

## Quick Start

### Using an Agent

```bash
# Copy an agent to your project
cp library/agents/research/web_researcher.cord my_project/agents/

# Import in your swarm
swarm "my_swarm" {
  import "agents/web_researcher.cord"
  
  flow {
    results = web_researcher.search(query="AI coordination")
  }
}
```

### Using a Protocol

```bash
# Copy a protocol
cp library/protocols/consensus/voting.cord my_project/protocols/

# Use in your swarm
connection (agent_a, agent_b) {
  use protocol "protocols/voting"
}
```

### Using a Complete Swarm

```bash
# Copy a swarm
cp library/swarms/research/literature_review.cord my_project/

# Run it
cord run literature_review.cord
```

## Agent Categories

### 🔍 Research Agents

| Agent | Description | Model | Cost |
|-------|-------------|-------|------|
| `web_researcher` | Web search and data extraction | GPT-4 | $0.50 |
| `academic_researcher` | Academic paper analysis | Claude-3 | $0.75 |
| `data_analyst` | Statistical analysis and insights | GPT-4 | $0.60 |
| `fact_checker` | Verify claims and sources | GPT-3.5 | $0.20 |
| `summarizer` | Document summarization | Claude-3 | $0.30 |

### ✍️ Content Agents

| Agent | Description | Model | Cost |
|-------|-------------|-------|------|
| `blog_writer` | SEO-optimized blog posts | GPT-4 | $0.80 |
| `social_media_manager` | Social media content | GPT-3.5 | $0.25 |
| `copywriter` | Marketing copy | Claude-3 | $0.50 |
| `editor` | Content editing and proofreading | GPT-4 | $0.40 |
| `translator` | Multi-language translation | GPT-4 | $0.35 |

### 💻 Code Agents

| Agent | Description | Model | Cost |
|-------|-------------|-------|------|
| `code_reviewer` | Code review and suggestions | GPT-4 | $0.70 |
| `bug_fixer` | Automated bug fixing | GPT-4 | $0.90 |
| `test_generator` | Unit test generation | GPT-3.5 | $0.40 |
| `documenter` | Code documentation | GPT-3.5 | $0.30 |
| `refactorer` | Code refactoring | GPT-4 | $0.60 |

### 📊 Data Agents

| Agent | Description | Model | Cost |
|-------|-------------|-------|------|
| `data_cleaner` | Data cleaning and validation | GPT-3.5 | $0.25 |
| `data_transformer` | Data transformation | GPT-3.5 | $0.30 |
| `sql_generator` | SQL query generation | GPT-4 | $0.50 |
| `chart_creator` | Data visualization | GPT-4 | $0.45 |
| `report_generator` | Automated reporting | GPT-4 | $0.70 |

### 💼 Business Agents

| Agent | Description | Model | Cost |
|-------|-------------|-------|------|
| `customer_support` | Customer inquiry handling | GPT-3.5 | $0.20 |
| `sales_assistant` | Sales support and lead qualification | GPT-4 | $0.60 |
| `scheduler` | Meeting and task scheduling | GPT-3.5 | $0.15 |
| `invoice_processor` | Invoice processing | GPT-3.5 | $0.25 |
| `contract_analyzer` | Contract review | GPT-4 | $0.80 |

## Protocol Categories

### 🤝 Consensus Protocols

| Protocol | Description | Use Case |
|----------|-------------|----------|
| `voting` | Democratic voting mechanism | Decision making |
| `consensus` | Unanimous agreement | Critical decisions |
| `weighted_voting` | Expertise-weighted votes | Expert panels |
| `ranked_choice` | Ranked preference voting | Multi-option decisions |

### 💬 Negotiation Protocols

| Protocol | Description | Use Case |
|----------|-------------|----------|
| `auction` | Bidding mechanism | Resource allocation |
| `bargaining` | Back-and-forth negotiation | Price negotiation |
| `mediation` | Third-party mediation | Conflict resolution |

### 🔄 Workflow Protocols

| Protocol | Description | Use Case |
|----------|-------------|----------|
| `pipeline` | Sequential processing | Data pipelines |
| `map_reduce` | Parallel processing | Large-scale processing |
| `round_robin` | Fair distribution | Load balancing |
| `priority_queue` | Priority-based processing | Task management |

## Swarm Templates

### 📚 Research Swarms

#### Literature Review
```
Agents: 4 (Searcher, Analyzer, Synthesizer, Writer)
Duration: ~15 minutes
Cost: ~$2.50
Output: Comprehensive literature review
```

#### Market Research
```
Agents: 5 (Data Collector, Competitor Analyst, Trend Analyzer, Report Generator, Reviewer)
Duration: ~20 minutes
Cost: ~$3.00
Output: Market research report
```

### ✍️ Content Swarms

#### Blog Production
```
Agents: 4 (Researcher, Writer, Editor, SEO Optimizer)
Duration: ~10 minutes
Cost: ~$2.00
Output: SEO-optimized blog post
```

#### Social Media Campaign
```
Agents: 3 (Content Creator, Designer, Scheduler)
Duration: ~8 minutes
Cost: ~$1.50
Output: Multi-platform social media content
```

### 💻 Development Swarms

#### Code Review Pipeline
```
Agents: 4 (Linter, Security Checker, Reviewer, Documenter)
Duration: ~5 minutes
Cost: ~$1.80
Output: Comprehensive code review
```

#### Bug Fix Workflow
```
Agents: 5 (Bug Analyzer, Fixer, Tester, Reviewer, Deployer)
Duration: ~12 minutes
Cost: ~$3.50
Output: Tested and deployed bug fix
```

### 💼 Business Swarms

#### Customer Support
```
Agents: 3 (Classifier, Responder, Escalator)
Duration: ~3 minutes
Cost: ~$0.80
Output: Customer response or escalation
```

#### Invoice Processing
```
Agents: 4 (Extractor, Validator, Approver, Recorder)
Duration: ~5 minutes
Cost: ~$1.20
Output: Processed and recorded invoice
```

## Installation

### Install Entire Library

```bash
# Clone the library
git clone https://github.com/cord-lang/library.git cord-library

# Add to your CORD path
export CORD_LIBRARY_PATH="$HOME/cord-library"

# Use in your swarms
import "@library/agents/research/web_researcher.cord"
```

### Install Specific Components

```bash
# Using CORD CLI
cord library install agents/research/web_researcher
cord library install protocols/consensus/voting
cord library install swarms/research/literature_review

# List installed components
cord library list

# Update components
cord library update
```

## Usage Examples

### Example 1: Research Pipeline

```cord
import "@library/agents/research/web_researcher.cord"
import "@library/agents/research/summarizer.cord"
import "@library/agents/research/fact_checker.cord"

swarm "research_pipeline" {
  memory {
    topic: string
    findings: list
    summary: string
  }
  
  flow {
    # Research phase
    raw_data = web_researcher.search(query=memory.topic)
    
    # Summarize findings
    summary = summarizer.summarize(data=raw_data)
    
    # Verify facts
    verified = fact_checker.verify(summary=summary)
    
    memory.summary = verified
  }
}
```

### Example 2: Content Creation

```cord
import "@library/agents/content/blog_writer.cord"
import "@library/agents/content/editor.cord"
import "@library/protocols/workflow/pipeline.cord"

swarm "blog_creation" {
  memory {
    topic: string
    draft: string
    final: string
  }
  
  flow {
    # Write draft
    draft = blog_writer.write(
      topic=memory.topic,
      length=1500,
      tone="professional"
    )
    
    # Edit and polish
    final = editor.edit(
      content=draft,
      style="AP"
    )
    
    memory.final = final
  }
  
  policy {
    use protocol "@library/protocols/workflow/pipeline"
  }
}
```

### Example 3: Code Review

```cord
import "@library/swarms/development/code_review.cord"

swarm "my_code_review" {
  extends "@library/swarms/development/code_review"
  
  # Override configuration
  config {
    repository = "https://github.com/myorg/myrepo"
    branch = "feature/new-feature"
    reviewers = ["security", "performance", "style"]
  }
}
```

## Customization

### Extending Agents

```cord
import "@library/agents/research/web_researcher.cord"

# Create a specialized version
agent "academic_web_researcher" {
  extends "@library/agents/research/web_researcher"
  
  # Override model
  model = "gpt-4-turbo"
  
  # Add custom instructions
  instructions = """
    Focus on academic sources (.edu, .gov, peer-reviewed journals).
    Prioritize recent publications (last 5 years).
    Include citation information.
  """
  
  # Increase budget for better results
  constraints {
    budget = "$1.00"
  }
}
```

### Customizing Protocols

```cord
import "@library/protocols/consensus/voting.cord"

protocol "weighted_expert_voting" {
  extends "@library/protocols/consensus/voting"
  
  # Add expertise weighting
  weights {
    senior_expert = 3.0
    expert = 2.0
    junior = 1.0
  }
  
  # Require supermajority
  threshold = 0.67
}
```

### Modifying Swarms

```cord
import "@library/swarms/research/literature_review.cord"

swarm "custom_literature_review" {
  extends "@library/swarms/research/literature_review"
  
  # Add a new agent
  agents {
    citation_formatter = agent "citation_formatter" {
      model = "gpt-3.5-turbo"
      role = "Format citations in APA style"
    }
  }
  
  # Modify the flow
  flow {
    # ... existing flow ...
    
    # Add citation formatting step
    formatted = citation_formatter.format(report=final_report)
  }
}
```

## Contributing to the Library

We welcome contributions! To add your agent, protocol, or swarm:

1. **Fork the library repository**
2. **Create your component** following the template
3. **Add documentation** (README, examples, tests)
4. **Submit a pull request**

### Component Template

```cord
# agents/category/my_agent.cord

# Description: Brief description of what this agent does
# Author: Your Name
# Version: 1.0.0
# License: MIT
# Cost: Estimated cost per execution
# Duration: Estimated duration

agent "my_agent" {
  model = "gpt-4"
  role = "Clear role description"
  
  interface {
    input = schema.MyInput
    output = schema.MyOutput
  }
  
  instructions = """
    Detailed instructions for the agent.
    Be specific about expected behavior.
  """
  
  constraints {
    timeout = "60s"
    budget = "$0.50"
    retries = 3
  }
}

# Include example usage
# Example:
# swarm "example" {
#   flow {
#     result = my_agent.process(input=data)
#   }
# }
```

## Testing

All library components include tests:

```bash
# Test a specific agent
cord test library/agents/research/web_researcher.cord

# Test a protocol
cord test library/protocols/consensus/voting.cord

# Test a swarm
cord test library/swarms/research/literature_review.cord

# Run all library tests
cord test library/
```

## Versioning

The library follows semantic versioning:

```
MAJOR.MINOR.PATCH

MAJOR: Breaking changes to interfaces
MINOR: New components or features
PATCH: Bug fixes and improvements
```

### Version Compatibility

| Library Version | CORD Version | Status |
|----------------|--------------|--------|
| 1.x.x | 1.x.x | Stable |
| 2.x.x | 2.x.x | Development |

## Support

- **Documentation**: [docs.cord-lang.org/library](https://docs.cord-lang.org/library)
- **Issues**: [GitHub Issues](https://github.com/cord-lang/library/issues)
- **Discussions**: [GitHub Discussions](https://github.com/cord-lang/library/discussions)
- **Discord**: [Join our community](https://discord.gg/cord)

## License

All library components are licensed under MIT unless otherwise specified.

## Acknowledgments

Thanks to all contributors who have shared their agents, protocols, and swarms with the community!

---

<div align="center">
  <p>Built with ❤️ by the CORD Community</p>
  <p>📚 Making AI Coordination Accessible to Everyone</p>
</div>
