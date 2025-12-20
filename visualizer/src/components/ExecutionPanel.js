import React from 'react';
import './ExecutionPanel.css';

const ExecutionPanel = ({ executionState, onUpdate }) => {
  if (!executionState) return null;

  const formatTime = (ms) => {
    if (ms < 1000) return `${ms}ms`;
    return `${(ms / 1000).toFixed(2)}s`;
  };

  return (
    <div className="execution-panel">
      <h2 className="panel-title">⚡ Execution Status</h2>
      
      <div className="status-section">
        <div className="status-item">
          <span className="status-label">Status:</span>
          <span className={`status-badge ${executionState.status}`}>
            {executionState.status}
          </span>
        </div>
        
        {executionState.startTime && (
          <div className="status-item">
            <span className="status-label">Started:</span>
            <span className="status-value">
              {new Date(executionState.startTime).toLocaleTimeString()}
            </span>
          </div>
        )}
        
        {executionState.duration && (
          <div className="status-item">
            <span className="status-label">Duration:</span>
            <span className="status-value">
              {formatTime(executionState.duration)}
            </span>
          </div>
        )}
      </div>

      {executionState.metrics && (
        <div className="metrics-section">
          <h3>Metrics</h3>
          <div className="metrics-grid">
            {Object.entries(executionState.metrics).map(([key, value]) => (
              <div key={key} className="metric-item">
                <span className="metric-label">{key}:</span>
                <span className="metric-value">{value}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {executionState.logs && executionState.logs.length > 0 && (
        <div className="logs-section">
          <h3>📜 Logs</h3>
          <div className="logs-container">
            {executionState.logs.map((log, idx) => (
              <div key={idx} className={`log-entry ${log.level}`}>
                <span className="log-time">
                  {new Date(log.timestamp).toLocaleTimeString()}
                </span>
                <span className="log-message">{log.message}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ExecutionPanel;
