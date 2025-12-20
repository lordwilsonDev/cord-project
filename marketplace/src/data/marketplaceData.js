// Mock data for the marketplace

export const agents = [
  {
    id: 'agent-1',
    name: 'Research Assistant',
    description: 'Intelligent research agent that gathers and synthesizes information from multiple sources',
    author: 'CORD Team',
    category: 'Research',
    model: 'gpt-4',
    downloads: 1250,
    rating: 4.8,
    price: 'Free',
    tags: ['research', 'analysis', 'data-gathering'],
    verified: true,
    code: `agent "research_assistant" {
  model = "gpt-4"
  role = "Research Specialist"
  
  interface {
    input = { topic: string, depth: string }
    output = { findings: list, summary: string }
  }
  
  constraints {
    timeout = "60s"
    budget = "$0.50"
    retries = 3
  }
}`,
    readme: '# Research Assistant\n\nA powerful research agent that can gather information from multiple sources and provide comprehensive summaries.\n\n## Features\n- Multi-source data gathering\n- Intelligent synthesis\n- Citation tracking\n- Configurable depth'
  },
  {
    id: 'agent-2',
    name: 'Code Reviewer',
    description: 'Automated code review agent that checks for bugs, style issues, and best practices',
    author: 'DevTools Inc',
    category: 'Development',
    model: 'gpt-4',
    downloads: 890,
    rating: 4.6,
    price: 'Free',
    tags: ['code', 'review', 'quality'],
    verified: true,
    code: `agent "code_reviewer" {
  model = "gpt-4"
  role = "Senior Code Reviewer"
  
  interface {
    input = { code: string, language: string }
    output = { issues: list, suggestions: list, score: float }
  }
  
  constraints {
    timeout = "45s"
    budget = "$0.30"
  }
}`,
    readme: '# Code Reviewer\n\nAutomated code review with best practices checking.'
  },
  {
    id: 'agent-3',
    name: 'Content Writer',
    description: 'Creative writing agent for blog posts, articles, and marketing copy',
    author: 'ContentAI',
    category: 'Content',
    model: 'gpt-4',
    downloads: 2100,
    rating: 4.9,
    price: '$9.99/mo',
    tags: ['writing', 'content', 'marketing'],
    verified: true,
    code: `agent "content_writer" {
  model = "gpt-4"
  role = "Content Strategist"
  
  interface {
    input = { topic: string, tone: string, length: int }
    output = string
  }
  
  constraints {
    timeout = "90s"
    budget = "$1.00"
  }
}`,
    readme: '# Content Writer\n\nProfessional content creation for all your needs.'
  },
  {
    id: 'agent-4',
    name: 'Data Analyst',
    description: 'Statistical analysis and data visualization agent',
    author: 'DataCorp',
    category: 'Analytics',
    model: 'gpt-4',
    downloads: 650,
    rating: 4.7,
    price: 'Free',
    tags: ['data', 'analytics', 'statistics'],
    verified: false,
    code: `agent "data_analyst" {
  model = "gpt-4"
  role = "Data Scientist"
  
  interface {
    input = { data: list, analysis_type: string }
    output = { insights: list, visualizations: list }
  }
  
  constraints {
    timeout = "120s"
    budget = "$0.75"
  }
}`,
    readme: '# Data Analyst\n\nAdvanced statistical analysis and insights.'
  },
  {
    id: 'agent-5',
    name: 'Customer Support',
    description: 'Intelligent customer support agent with knowledge base integration',
    author: 'SupportAI',
    category: 'Support',
    model: 'gpt-3.5-turbo',
    downloads: 1800,
    rating: 4.5,
    price: 'Free',
    tags: ['support', 'customer-service', 'helpdesk'],
    verified: true,
    code: `agent "customer_support" {
  model = "gpt-3.5-turbo"
  role = "Support Specialist"
  
  interface {
    input = { query: string, context: map }
    output = { response: string, escalate: bool }
  }
  
  constraints {
    timeout = "30s"
    budget = "$0.15"
  }
}`,
    readme: '# Customer Support\n\n24/7 intelligent customer support.'
  },
  {
    id: 'agent-6',
    name: 'Translation Agent',
    description: 'Multi-language translation with context awareness',
    author: 'LinguaAI',
    category: 'Language',
    model: 'gpt-4',
    downloads: 1450,
    rating: 4.8,
    price: 'Free',
    tags: ['translation', 'language', 'localization'],
    verified: true,
    code: `agent "translator" {
  model = "gpt-4"
  role = "Professional Translator"
  
  interface {
    input = { text: string, source_lang: string, target_lang: string }
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget = "$0.20"
  }
}`,
    readme: '# Translation Agent\n\nAccurate multi-language translation.'
  }
];

export const protocols = [
  {
    id: 'protocol-1',
    name: 'Debate Protocol',
    description: 'Turn-based debate system with voting and consensus mechanisms',
    author: 'CORD Team',
    category: 'Coordination',
    downloads: 580,
    rating: 4.7,
    price: 'Free',
    tags: ['debate', 'consensus', 'voting'],
    verified: true,
    code: `protocol "debate" {
  type = "turn_based"
  rounds = 5
  consensus = "majority_vote"
  
  rules {
    forbid_repetition = true
    require_citation = true
    timeout_per_turn = "30s"
  }
}`,
    readme: '# Debate Protocol\n\nStructured debate with consensus building.'
  },
  {
    id: 'protocol-2',
    name: 'Auction Protocol',
    description: 'Bidding system for task allocation among agents',
    author: 'MarketAI',
    category: 'Coordination',
    downloads: 320,
    rating: 4.5,
    price: 'Free',
    tags: ['auction', 'bidding', 'allocation'],
    verified: false,
    code: `protocol "auction" {
  type = "sealed_bid"
  duration = "60s"
  winner_selection = "lowest_cost"
  
  rules {
    min_bidders = 2
    allow_rebid = false
  }
}`,
    readme: '# Auction Protocol\n\nEfficient task allocation through bidding.'
  },
  {
    id: 'protocol-3',
    name: 'Handoff Protocol',
    description: 'Seamless task handoff between specialized agents',
    author: 'CORD Team',
    category: 'Coordination',
    downloads: 890,
    rating: 4.9,
    price: 'Free',
    tags: ['handoff', 'routing', 'workflow'],
    verified: true,
    code: `protocol "handoff" {
  type = "sequential"
  require_acknowledgment = true
  
  rules {
    max_handoffs = 5
    timeout = "10s"
    on_reject = "escalate"
  }
}`,
    readme: '# Handoff Protocol\n\nSmooth agent-to-agent transitions.'
  }
];

export const swarms = [
  {
    id: 'swarm-1',
    name: 'Research Pipeline',
    description: 'Complete research workflow from data gathering to report generation',
    author: 'CORD Team',
    category: 'Research',
    agents: 3,
    downloads: 450,
    rating: 4.8,
    price: 'Free',
    tags: ['research', 'pipeline', 'automation'],
    verified: true,
    code: `swarm "research_pipeline" {
  memory {
    topic: string
    report: string
  }

  flow {
    data = researcher.gather(topic=memory.topic)
    analysis = analyst.analyze(data=data)
    report = writer.write(analysis=analysis)
    memory.report = report
  }

  policy {
    on_error = "retry_with_backoff"
    max_retries = 3
  }
}`,
    readme: '# Research Pipeline\n\nEnd-to-end research automation.'
  },
  {
    id: 'swarm-2',
    name: 'Customer Service Hub',
    description: 'Multi-agent customer support system with routing and escalation',
    author: 'SupportAI',
    category: 'Support',
    agents: 5,
    downloads: 720,
    rating: 4.6,
    price: '$19.99/mo',
    tags: ['support', 'routing', 'escalation'],
    verified: true,
    code: `swarm "customer_service" {
  memory {
    ticket: string
    response: string
  }

  flow {
    category = classifier.classify(memory.ticket)
    
    category match {
      case "billing" => response = billing_agent.handle(memory.ticket)
      case "technical" => response = tech_agent.handle(memory.ticket)
      default => response = general_agent.handle(memory.ticket)
    }
    
    memory.response = response
  }
}`,
    readme: '# Customer Service Hub\n\nIntelligent ticket routing and resolution.'
  },
  {
    id: 'swarm-3',
    name: 'Content Factory',
    description: 'Automated content creation pipeline with SEO optimization',
    author: 'ContentAI',
    category: 'Content',
    agents: 4,
    downloads: 890,
    rating: 4.9,
    price: '$29.99/mo',
    tags: ['content', 'seo', 'automation'],
    verified: true,
    code: `swarm "content_factory" {
  memory {
    topic: string
    content: string
  }

  flow {
    outline = planner.create_outline(memory.topic)
    draft = writer.write(outline=outline)
    optimized = seo_agent.optimize(draft=draft)
    memory.content = optimized
  }
}`,
    readme: '# Content Factory\n\nScalable content production.'
  }
];

export const categories = [
  { name: 'Research', icon: '🔍', count: 45 },
  { name: 'Development', icon: '💻', count: 67 },
  { name: 'Content', icon: '✍️', count: 89 },
  { name: 'Analytics', icon: '📊', count: 34 },
  { name: 'Support', icon: '💬', count: 56 },
  { name: 'Language', icon: '🌍', count: 23 },
  { name: 'Coordination', icon: '🤝', count: 12 }
];

export const stats = {
  totalAgents: 234,
  totalProtocols: 45,
  totalSwarms: 89,
  totalDownloads: 15600,
  activeUsers: 1200
};
