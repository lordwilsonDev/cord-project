import React, { useState, useEffect } from 'react';
import './ExecutionViewer.css';
import { FaPlay, FaPause, FaCheck, FaTimes, FaClock, FaSpinner } from 'react-icons/fa';

function ExecutionViewer({ executionState, onPause, onResume }) {
  const [elapsedTime, setElapsedTime] = useState(0);

  useEffect(() => {
    if (executionState.status === 'running') {
      const interval = setInterval(() => {
        setElapsedTime(prev => prev + 100);
      }, 100);
      return () => clearInterval(interval);
    }
  }, [executionState.status]);

  const formatTime = (ms) => {
    const seconds = Math.floor(ms / 1000);
    const milliseconds = ms % 1000;
    return `${seconds}.${Math.floor(milliseconds / 100)}s`;
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'idle': return <FaClock />;
      case 'running': return <FaSpinner className="spinning" />;
      case 'paused': return <FaPause />;
      case 'completed': return <FaCheck />;
      case 'error': return <FaTimes />;
      default: return <FaClock />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'idle': return '#888';
      case 'running': return '#2196f3';
      case 'paused': return '#ff9800';
      case 'completed': return '#4caf50';
      case 'error': return '#f44336';
      default: return '#888';
    }
  };

  const calculateProgress = () => {
    if (!executionState.agents || executionState.agents.length === 0) return 0;
    const completed = executionState.agents.filter(a => a.status === 'completed').length;
    return (completed / executionState.agents.length) * 100;
  };

  return (
    <div className="execution-viewer">
      <div className="viewer-header">
        <div className="status-indicator" style={{ color: getStatusColor(executionState.status) }}>
          {getStatusIcon(executionState.status)}
          <span className="status-text">{executionState.status.toUpperCase()}</span>
        </div>
        <div className="execution-time">
          <FaClock /> {formatTime(elapsedTime)}
        </div>
        {executionState.status === 'running' && (
          <button className="btn-icon" onClick={onPause} title="Pause execution">
            <FaPause />
          </button>
        )}
        {executionState.status === 'paused' && (
          <button className="btn-icon" onClick={onResume} title="Resume execution">
            <FaPlay />
          </button>
        )}
      </div>

      <div className="progress-section">
        <div className="progress-header">
          <span>Overall Progress</span>
          <span className="progress-percentage">{Math.round(calculateProgress())}%</span>
        </div>
        <div className="progress-bar">
          <div 
            className="progress-fill" 
            style={{ width: `${calculateProgress()}%` }}
          />
        </div>
      </div>

      <div className="agents-section">
        <h3 className="section-title">Agent Execution</h3>
        {executionState.agents && executionState.agents.length > 0 ? (
          <div className="agents-list">
            {executionState.agents.map((agent, index) => (
              <AgentCard key={index} agent={agent} />
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <p>No agents executing</p>
          </div>
        )}
      </div>

      <div className="metrics-section">
        <h3 className="section-title">Execution Metrics</h3>
        <div className="metrics-grid">
          <MetricCard 
            label="Total Agents" 
            value={executionState.agents?.length || 0}
            icon="🤖"
          />
          <MetricCard 
            label="Completed" 
            value={executionState.agents?.filter(a => a.status === 'completed').length || 0}
            icon="✅"
            color="#4caf50"
          />
          <MetricCard 
            label="Running" 
            value={executionState.agents?.filter(a => a.status === 'running').length || 0}
            icon="⚡"
            color="#2196f3"
          />
          <MetricCard 
            label="Failed" 
            value={executionState.agents?.filter(a => a.status === 'error').length || 0}
            icon="❌"
            color="#f44336"
          />
          <MetricCard 
            label="Total Cost" 
            value={executionState.totalCost || '$0.00'}
            icon="💰"
          />
          <MetricCard 
            label="API Calls" 
            value={executionState.apiCalls || 0}
            icon="📡"
          />
        </div>
      </div>
    </div>
  );
}

function AgentCard({ agent }) {
  const getStatusIcon = (status) => {
    switch (status) {
      case 'pending': return '⏳';
      case 'running': return '⚡';
      case 'completed': return '✅';
      case 'error': return '❌';
      default: return '⏸️';
    }
  };

  const getStatusClass = (status) => {
    return `agent-card ${status}`;
  };

  return (
    <div className={getStatusClass(agent.status)}>
      <div className="agent-header">
        <span className="agent-icon">{getStatusIcon(agent.status)}</span>
        <span className="agent-name">{agent.name}</span>
        <span className="agent-status">{agent.status}</span>
      </div>
      
      {agent.progress !== undefined && agent.status === 'running' && (
        <div className="agent-progress">
          <div className="agent-progress-bar">
            <div 
              className="agent-progress-fill" 
              style={{ width: `${agent.progress}%` }}
            />
          </div>
          <span className="agent-progress-text">{agent.progress}%</span>
        </div>
      )}

      <div className="agent-details">
        {agent.model && (
          <div className="agent-detail">
            <span className="detail-label">Model:</span>
            <span className="detail-value">{agent.model}</span>
          </div>
        )}
        {agent.duration && (
          <div className="agent-detail">
            <span className="detail-label">Duration:</span>
            <span className="detail-value">{agent.duration}</span>
          </div>
        )}
        {agent.cost && (
          <div className="agent-detail">
            <span className="detail-label">Cost:</span>
            <span className="detail-value">{agent.cost}</span>
          </div>
        )}
        {agent.error && (
          <div className="agent-error">
            <span className="error-icon">⚠️</span>
            <span className="error-message">{agent.error}</span>
          </div>
        )}
      </div>
    </div>
  );
}

function MetricCard({ label, value, icon, color }) {
  return (
    <div className="metric-card">
      <div className="metric-icon" style={{ color }}>{icon}</div>
      <div className="metric-content">
        <div className="metric-label">{label}</div>
        <div className="metric-value" style={{ color }}>{value}</div>
      </div>
    </div>
  );
}

export default ExecutionViewer;
