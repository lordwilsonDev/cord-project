import React, { useEffect, useRef } from 'react';
import './OutputPanel.css';

function OutputPanel({ output }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [output]);

  const getIcon = (type) => {
    switch (type) {
      case 'info': return '💬';
      case 'success': return '✅';
      case 'error': return '❌';
      case 'warning': return '⚠️';
      case 'agent': return '🤖';
      default: return '📝';
    }
  };

  const formatTime = (date) => {
    return date.toLocaleTimeString('en-US', { 
      hour12: false, 
      hour: '2-digit', 
      minute: '2-digit', 
      second: '2-digit' 
    });
  };

  return (
    <div className="output-panel">
      {output.length === 0 ? (
        <div className="empty-state">
          <p>🚀 Click "Run" to execute your CORD swarm</p>
          <p className="hint">Output logs will appear here in real-time</p>
        </div>
      ) : (
        <div className="output-list">
          {output.map((log, index) => (
            <div key={index} className={`output-item ${log.type}`}>
              <span className="output-icon">{getIcon(log.type)}</span>
              <span className="output-time">{formatTime(log.timestamp)}</span>
              <span className="output-message">{log.message}</span>
              {log.data && (
                <pre className="output-data">{JSON.stringify(log.data, null, 2)}</pre>
              )}
            </div>
          ))}
          <div ref={endRef} />
        </div>
      )}
    </div>
  );
}

export default OutputPanel;
