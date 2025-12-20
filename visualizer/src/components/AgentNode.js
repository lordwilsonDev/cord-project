import React, { memo } from 'react';
import { Handle, Position } from 'reactflow';
import './AgentNode.css';

const AgentNode = ({ data }) => {
  const getStatusColor = (status) => {
    switch (status) {
      case 'running':
        return '#ffd93d';
      case 'completed':
        return '#6bcf7f';
      case 'error':
        return '#ff4757';
      case 'pending':
        return '#888';
      default:
        return '#4a9eff';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'running':
        return '⚡';
      case 'completed':
        return '✓';
      case 'error':
        return '✗';
      case 'pending':
        return '⏸';
      default:
        return '🤖';
    }
  };

  return (
    <div className="agent-node" style={{ borderColor: getStatusColor(data.status) }}>
      <Handle type="target" position={Position.Top} />
      
      <div className="agent-header">
        <span className="agent-icon">{getStatusIcon(data.status)}</span>
        <span className="agent-name">{data.label}</span>
      </div>
      
      <div className="agent-body">
        <div className="agent-info">
          <span className="info-label">Model:</span>
          <span className="info-value">{data.model || 'N/A'}</span>
        </div>
        <div className="agent-info">
          <span className="info-label">Role:</span>
          <span className="info-value">{data.role || 'N/A'}</span>
        </div>
        {data.timeout && (
          <div className="agent-info">
            <span className="info-label">Timeout:</span>
            <span className="info-value">{data.timeout}</span>
          </div>
        )}
        {data.budget && (
          <div className="agent-info">
            <span className="info-label">Budget:</span>
            <span className="info-value">{data.budget}</span>
          </div>
        )}
      </div>
      
      {data.status === 'running' && data.progress !== undefined && (
        <div className="agent-progress">
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${data.progress}%` }}
            />
          </div>
          <span className="progress-text">{data.progress}%</span>
        </div>
      )}
      
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
};

export default memo(AgentNode);
