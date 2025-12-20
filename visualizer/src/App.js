import React, { useState, useCallback, useEffect } from 'react';
import ReactFlow, {
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Panel,
} from 'reactflow';
import 'reactflow/dist/style.css';
import './App.css';
import AgentNode from './components/AgentNode';
import SwarmNode from './components/SwarmNode';
import { parseSwarmFile, layoutNodes } from './utils/parser';
import FileUploader from './components/FileUploader';
import SwarmInfo from './components/SwarmInfo';
import ExecutionPanel from './components/ExecutionPanel';

const nodeTypes = {
  agent: AgentNode,
  swarm: SwarmNode,
};

function App() {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [swarmData, setSwarmData] = useState(null);
  const [executionState, setExecutionState] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);

  const onConnect = useCallback(
    (params) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  const onNodeClick = useCallback((event, node) => {
    setSelectedNode(node);
  }, []);

  const handleFileLoad = useCallback((fileContent) => {
    try {
      const parsed = parseSwarmFile(fileContent);
      setSwarmData(parsed);
      
      const { nodes: layoutedNodes, edges: layoutedEdges } = layoutNodes(
        parsed.agents,
        parsed.swarms,
        parsed.connections
      );
      
      setNodes(layoutedNodes);
      setEdges(layoutedEdges);
    } catch (error) {
      console.error('Error parsing CORD file:', error);
      alert('Error parsing CORD file: ' + error.message);
    }
  }, [setNodes, setEdges]);

  const handleExecutionUpdate = useCallback((state) => {
    setExecutionState(state);
    
    // Update node states based on execution
    setNodes((nds) =>
      nds.map((node) => {
        const agentState = state.agents?.[node.id];
        if (agentState) {
          return {
            ...node,
            data: {
              ...node.data,
              status: agentState.status,
              progress: agentState.progress,
            },
          };
        }
        return node;
      })
    );
  }, [setNodes]);

  return (
    <div className="App">
      <div className="header">
        <div className="logo">
          <h1>🔗 CORD Visualizer</h1>
          <p>Interactive Multi-Agent Swarm Visualization</p>
        </div>
        <FileUploader onFileLoad={handleFileLoad} />
      </div>

      <div className="main-content">
        <div className="flow-container">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={onNodeClick}
            nodeTypes={nodeTypes}
            fitView
            attributionPosition="bottom-left"
          >
            <Background color="#1a1a2e" gap={16} />
            <Controls />
            <MiniMap
              nodeColor={(node) => {
                switch (node.type) {
                  case 'agent':
                    return '#4a9eff';
                  case 'swarm':
                    return '#ff6b6b';
                  default:
                    return '#888';
                }
              }}
              maskColor="rgba(0, 0, 0, 0.6)"
            />
            <Panel position="top-right">
              <div className="legend">
                <h3>Legend</h3>
                <div className="legend-item">
                  <div className="legend-color agent"></div>
                  <span>Agent</span>
                </div>
                <div className="legend-item">
                  <div className="legend-color swarm"></div>
                  <span>Swarm</span>
                </div>
                <div className="legend-item">
                  <div className="legend-color running"></div>
                  <span>Running</span>
                </div>
                <div className="legend-item">
                  <div className="legend-color completed"></div>
                  <span>Completed</span>
                </div>
                <div className="legend-item">
                  <div className="legend-color error"></div>
                  <span>Error</span>
                </div>
              </div>
            </Panel>
          </ReactFlow>
        </div>

        <div className="sidebar">
          {swarmData && (
            <SwarmInfo 
              swarmData={swarmData} 
              selectedNode={selectedNode}
            />
          )}
          
          {executionState && (
            <ExecutionPanel 
              executionState={executionState}
              onUpdate={handleExecutionUpdate}
            />
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
