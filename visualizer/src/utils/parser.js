import dagre from 'dagre';

/**
 * Parse a CORD file and extract agents, swarms, and connections
 */
export const parseSwarmFile = (fileContent) => {
  const agents = [];
  const swarms = [];
  const connections = [];
  const schemas = [];

  // Simple regex-based parser (in production, use proper parser)
  const agentRegex = /agent\s+"([^"]+)"\s*\{([^}]+)\}/g;
  const swarmRegex = /swarm\s+"([^"]+)"\s*\{/g;
  
  // Extract agents
  let match;
  while ((match = agentRegex.exec(fileContent)) !== null) {
    const name = match[1];
    const body = match[2];
    
    const modelMatch = body.match(/model\s*=\s*"([^"]+)"/);
    const roleMatch = body.match(/role\s*=\s*"([^"]+)"/);
    const timeoutMatch = body.match(/timeout\s*=\s*"([^"]+)"/);
    const budgetMatch = body.match(/budget\s*=\s*"([^"]+)"/);
    const retriesMatch = body.match(/retries\s*=\s*(\d+)/);
    
    agents.push({
      name,
      model: modelMatch ? modelMatch[1] : null,
      role: roleMatch ? roleMatch[1] : null,
      timeout: timeoutMatch ? timeoutMatch[1] : null,
      budget: budgetMatch ? budgetMatch[1] : null,
      retries: retriesMatch ? parseInt(retriesMatch[1]) : null,
    });
  }
  
  // Extract swarms
  while ((match = swarmRegex.exec(fileContent)) !== null) {
    const name = match[1];
    swarms.push({
      name,
      agentCount: agents.length,
      flowType: 'sequential', // Simplified
    });
  }
  
  // Extract connections from flow (simplified)
  const flowRegex = /flow\s*\{([^}]+)\}/g;
  while ((match = flowRegex.exec(fileContent)) !== null) {
    const flowBody = match[1];
    
    // Look for agent calls: agent_name.method()
    const callRegex = /(\w+)\.(\w+)\(/g;
    let callMatch;
    const calledAgents = [];
    
    while ((callMatch = callRegex.exec(flowBody)) !== null) {
      const agentName = callMatch[1];
      if (!calledAgents.includes(agentName)) {
        calledAgents.push(agentName);
      }
    }
    
    // Create sequential connections
    for (let i = 0; i < calledAgents.length - 1; i++) {
      connections.push({
        from: calledAgents[i],
        to: calledAgents[i + 1],
        type: 'sequential',
      });
    }
  }
  
  return { agents, swarms, connections, schemas };
};

/**
 * Layout nodes using Dagre for automatic positioning
 */
export const layoutNodes = (agents, swarms, connections) => {
  const dagreGraph = new dagre.graphlib.Graph();
  dagreGraph.setDefaultEdgeLabel(() => ({}));
  dagreGraph.setGraph({ rankdir: 'TB', ranksep: 100, nodesep: 80 });

  const nodes = [];
  const edges = [];
  
  // Add agent nodes
  agents.forEach((agent, idx) => {
    const nodeId = `agent-${agent.name}`;
    const node = {
      id: nodeId,
      type: 'agent',
      position: { x: 0, y: 0 },
      data: {
        label: agent.name,
        model: agent.model,
        role: agent.role,
        timeout: agent.timeout,
        budget: agent.budget,
        retries: agent.retries,
        status: 'idle',
      },
    };
    
    nodes.push(node);
    dagreGraph.setNode(nodeId, { width: 200, height: 150 });
  });
  
  // Add swarm nodes
  swarms.forEach((swarm, idx) => {
    const nodeId = `swarm-${swarm.name}`;
    const node = {
      id: nodeId,
      type: 'swarm',
      position: { x: 0, y: 0 },
      data: {
        label: swarm.name,
        agentCount: swarm.agentCount,
        flowType: swarm.flowType,
      },
    };
    
    nodes.push(node);
    dagreGraph.setNode(nodeId, { width: 220, height: 120 });
  });
  
  // Add edges
  connections.forEach((conn, idx) => {
    const sourceId = `agent-${conn.from}`;
    const targetId = `agent-${conn.to}`;
    
    // Check if both nodes exist
    const sourceExists = nodes.some(n => n.id === sourceId);
    const targetExists = nodes.some(n => n.id === targetId);
    
    if (sourceExists && targetExists) {
      const edge = {
        id: `edge-${idx}`,
        source: sourceId,
        target: targetId,
        type: 'smoothstep',
        animated: conn.type === 'sequential',
        style: { stroke: '#4a9eff', strokeWidth: 2 },
      };
      
      edges.push(edge);
      dagreGraph.setEdge(sourceId, targetId);
    }
  });
  
  // Calculate layout
  dagre.layout(dagreGraph);
  
  // Apply calculated positions
  nodes.forEach((node) => {
    const nodeWithPosition = dagreGraph.node(node.id);
    if (nodeWithPosition) {
      node.position = {
        x: nodeWithPosition.x - nodeWithPosition.width / 2,
        y: nodeWithPosition.y - nodeWithPosition.height / 2,
      };
    }
  });
  
  return { nodes, edges };
};

/**
 * Simulate execution state updates
 */
export const simulateExecution = (agents, onUpdate) => {
  let currentStep = 0;
  const totalSteps = agents.length;
  
  const interval = setInterval(() => {
    if (currentStep >= totalSteps) {
      clearInterval(interval);
      onUpdate({
        status: 'completed',
        agents: agents.reduce((acc, agent) => {
          acc[agent.name] = { status: 'completed', progress: 100 };
          return acc;
        }, {}),
        metrics: {
          'Total Time': '45.2s',
          'Success Rate': '100%',
          'Total Cost': '$2.35',
        },
        logs: [
          { timestamp: Date.now(), level: 'success', message: 'All agents completed successfully' },
        ],
      });
      return;
    }
    
    const currentAgent = agents[currentStep];
    const agentStates = {};
    
    agents.forEach((agent, idx) => {
      if (idx < currentStep) {
        agentStates[agent.name] = { status: 'completed', progress: 100 };
      } else if (idx === currentStep) {
        agentStates[agent.name] = { status: 'running', progress: 50 };
      } else {
        agentStates[agent.name] = { status: 'pending', progress: 0 };
      }
    });
    
    onUpdate({
      status: 'running',
      agents: agentStates,
      startTime: Date.now() - (currentStep * 5000),
      duration: currentStep * 5000,
      logs: [
        { timestamp: Date.now(), level: 'info', message: `Executing ${currentAgent.name}...` },
      ],
    });
    
    currentStep++;
  }, 3000);
  
  return () => clearInterval(interval);
};
