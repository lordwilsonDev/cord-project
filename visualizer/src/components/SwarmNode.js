import React, { memo } from 'react';
import { Handle, Position } from 'reactflow';
import './SwarmNode.css';

const SwarmNode = ({ data }) => {
  return (
    <div className="swarm-node">
      <Handle type="target" position={Position.Top} />
      
      <div className="swarm-header">
        <span className="swarm-icon">🔗</span>
        <span className="swarm-name">{data.label}</span>
      </div>
      
      <div className="swarm-body">
        {data.agentCount && (
          <div className="swarm-stat">
            <span className="stat-icon">🤖</span>
            <span className="stat-value">{data.agentCount} agents</span>
          </div>
        )}
        {data.flowType && (
          <div className="swarm-stat">
            <span className="stat-icon">⚡</span>
            <span className="stat-value">{data.flowType}</span>
          </div>
        )}
      </div>
      
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
};

export default memo(SwarmNode);
