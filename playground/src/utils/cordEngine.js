// CORD Engine - Validation and Execution
// This is a simplified mock implementation for the playground
// In production, this would connect to the actual CORD runtime

export function validateCord(code) {
  const errors = [];
  const warnings = [];

  // Basic syntax validation
  const lines = code.split('\n');
  
  // Check for required blocks
  const hasSwarm = /swarm\s+"[^"]+"\s*\{/.test(code);
  const hasAgent = /agent\s+"[^"]+"\s*\{/.test(code);
  
  if (!hasSwarm && !hasAgent) {
    errors.push({
      message: 'No swarm or agent definitions found',
      line: 1,
      suggestion: 'Add at least one swarm or agent block'
    });
  }

  // Check for unclosed braces
  const openBraces = (code.match(/\{/g) || []).length;
  const closeBraces = (code.match(/\}/g) || []).length;
  
  if (openBraces !== closeBraces) {
    errors.push({
      message: `Mismatched braces: ${openBraces} opening, ${closeBraces} closing`,
      suggestion: 'Check that all blocks are properly closed'
    });
  }

  // Check for common issues
  lines.forEach((line, index) => {
    const lineNum = index + 1;
    
    // Check for missing quotes in agent/swarm names
    if (/(?:swarm|agent|protocol)\s+[^"\s]/.test(line)) {
      errors.push({
        message: 'Agent/swarm/protocol names must be quoted',
        line: lineNum,
        suggestion: 'Use quotes around the name, e.g., agent "my_agent"'
      });
    }
    
    // Check for missing = in assignments
    if (/^\s*[a-z_]+\s+[a-z_]+/.test(line) && !line.includes('=') && !line.includes('{')) {
      warnings.push({
        message: 'Possible missing assignment operator',
        line: lineNum,
        suggestion: 'Did you mean to use = for assignment?'
      });
    }
  });

  // Check for budget format
  const budgetMatches = code.match(/budget\s*=\s*"([^"]+)"/g);
  if (budgetMatches) {
    budgetMatches.forEach(match => {
      if (!match.includes('$')) {
        warnings.push({
          message: 'Budget should include currency symbol',
          suggestion: 'Use format like "$0.50"'
        });
      }
    });
  }

  // Check for timeout format
  const timeoutMatches = code.match(/timeout\s*=\s*"([^"]+)"/g);
  if (timeoutMatches) {
    timeoutMatches.forEach(match => {
      if (!/\d+[smh]/.test(match)) {
        warnings.push({
          message: 'Timeout should include time unit',
          suggestion: 'Use format like "30s", "5m", or "1h"'
        });
      }
    });
  }

  return {
    valid: errors.length === 0,
    errors,
    warnings
  };
}

export async function executeCord(code, onLog, onStateUpdate) {
  // Simulate execution with mock logs and state updates
  const delay = (ms) => new Promise(resolve => setTimeout(resolve, ms));
  
  onLog({ 
    type: 'info', 
    message: 'Parsing CORD definition...', 
    timestamp: new Date() 
  });
  await delay(500);

  // Extract swarm and agent names
  const swarmMatch = code.match(/swarm\s+"([^"]+)"/);
  const agentMatches = [...code.matchAll(/agent\s+"([^"]+)"/g)];
  const modelMatches = [...code.matchAll(/model\s*=\s*"([^"]+)"/g)];
  
  // Initialize agents
  const agents = agentMatches.map((match, index) => ({
    name: match[1],
    status: 'pending',
    model: modelMatches[index] ? modelMatches[index][1] : 'gpt-4',
    progress: 0,
    duration: null,
    cost: null,
    error: null
  }));

  onStateUpdate({
    status: 'running',
    agents: agents,
    totalCost: '$0.00',
    apiCalls: 0
  });
  
  if (swarmMatch) {
    onLog({ 
      type: 'info', 
      message: `Found swarm: ${swarmMatch[1]}`, 
      timestamp: new Date() 
    });
    await delay(300);
  }

  if (agentMatches.length > 0) {
    onLog({ 
      type: 'info', 
      message: `Found ${agentMatches.length} agent(s)`, 
      timestamp: new Date() 
    });
    await delay(300);
  }

  onLog({ 
    type: 'info', 
    message: 'Validating swarm topology...', 
    timestamp: new Date() 
  });
  await delay(500);

  onLog({ 
    type: 'success', 
    message: 'Topology validation passed', 
    timestamp: new Date() 
  });
  await delay(300);

  onLog({ 
    type: 'info', 
    message: 'Initializing runtime environment...', 
    timestamp: new Date() 
  });
  await delay(500);

  let totalCost = 0;
  let apiCalls = 0;

  // Simulate agent execution with progress updates
  for (let i = 0; i < agents.length; i++) {
    const agent = agents[i];
    const startTime = Date.now();
    
    // Mark as running
    agents[i].status = 'running';
    onStateUpdate({
      status: 'running',
      agents: [...agents],
      totalCost: `$${totalCost.toFixed(2)}`,
      apiCalls
    });
    
    onLog({ 
      type: 'agent', 
      message: `Executing agent: ${agent.name}`, 
      timestamp: new Date() 
    });
    
    // Simulate progress
    for (let progress = 0; progress <= 100; progress += 20) {
      agents[i].progress = progress;
      onStateUpdate({
        status: 'running',
        agents: [...agents],
        totalCost: `$${totalCost.toFixed(2)}`,
        apiCalls
      });
      await delay(200);
    }
    
    // Complete agent
    const duration = ((Date.now() - startTime) / 1000).toFixed(1);
    const cost = (Math.random() * 0.3 + 0.1).toFixed(2);
    totalCost += parseFloat(cost);
    apiCalls += Math.floor(Math.random() * 3) + 1;
    
    agents[i].status = 'completed';
    agents[i].duration = `${duration}s`;
    agents[i].cost = `$${cost}`;
    
    onStateUpdate({
      status: 'running',
      agents: [...agents],
      totalCost: `$${totalCost.toFixed(2)}`,
      apiCalls
    });
    
    onLog({ 
      type: 'success', 
      message: `Agent ${agent.name} completed successfully (${duration}s, $${cost})`, 
      timestamp: new Date() 
    });
    await delay(300);
  }

  onLog({ 
    type: 'info', 
    message: 'Collecting results...', 
    timestamp: new Date() 
  });
  await delay(500);

  return {
    status: 'completed',
    swarm: swarmMatch ? swarmMatch[1] : 'unknown',
    agents_executed: agentMatches.length,
    total_time: '3.2s',
    total_cost: `$${totalCost.toFixed(2)}`
  };
}
