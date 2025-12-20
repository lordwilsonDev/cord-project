import React from 'react';
import './SwarmInfo.css';

const SwarmInfo = ({ swarmData, selectedNode }) => {
  if (!swarmData) return null;

  return (
    <div className="swarm-info">
      <h2 className="info-title">📊 Swarm Information</h2>
      
      <div className="info-section">
        <h3>Overview</h3>
        <div className="info-item">
          <span className="label">Total Agents:</span>
          <span className="value">{swarmData.agents?.length || 0}</span>
        </div>
        <div className="info-item">
          <span className="label">Total Swarms:</span>
          <span className="value">{swarmData.swarms?.length || 0}</span>
        </div>
        <div className="info-item">
          <span className="label">Connections:</span>
          <span className="value">{swarmData.connections?.length || 0}</span>
        </div>
      </div>

      {selectedNode && (
        <div className="info-section selected-node">
          <h3>🎯 Selected: {selectedNode.data.label}</h3>
          
          {selectedNode.type === 'agent' && (
            <>
              <div className="info-item">
                <span className="label">Type:</span>
                <span className="value">Agent</span>
              </div>
              {selectedNode.data.model && (
                <div className="info-item">
                  <span className="label">Model:</span>
                  <span className="value">{selectedNode.data.model}</span>
                </div>
              )}
              {selectedNode.data.role && (
                <div className="info-item">
                  <span className="label">Role:</span>
                  <span className="value">{selectedNode.data.role}</span>
                </div>
              )}
              {selectedNode.data.timeout && (
                <div className="info-item">
                  <span className="label">Timeout:</span>
                  <span className="value">{selectedNode.data.timeout}</span>
                </div>
              )}
              {selectedNode.data.budget && (
                <div className="info-item">
                  <span className="label">Budget:</span>
                  <span className="value">{selectedNode.data.budget}</span>
                </div>
              )}
              {selectedNode.data.retries && (
                <div className="info-item">
                  <span className="label">Retries:</span>
                  <span className="value">{selectedNode.data.retries}</span>
                </div>
              )}
            </>
          )}
          
          {selectedNode.type === 'swarm' && (
            <>
              <div className="info-item">
                <span className="label">Type:</span>
                <span className="value">Swarm</span>
              </div>
              {selectedNode.data.agentCount && (
                <div className="info-item">
                  <span className="label">Agents:</span>
                  <span className="value">{selectedNode.data.agentCount}</span>
                </div>
              )}
              {selectedNode.data.flowType && (
                <div className="info-item">
                  <span className="label">Flow Type:</span>
                  <span className="value">{selectedNode.data.flowType}</span>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {swarmData.agents && swarmData.agents.length > 0 && (
        <div className="info-section">
          <h3>🤖 Agents</h3>
          <div className="agent-list">
            {swarmData.agents.map((agent, idx) => (
              <div key={idx} className="agent-item">
                <div className="agent-name">{agent.name}</div>
                <div className="agent-details">
                  {agent.model && <span className="badge">{agent.model}</span>}
                  {agent.role && <span className="badge role">{agent.role}</span>}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default SwarmInfo;
