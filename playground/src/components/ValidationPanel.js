import React from 'react';
import './ValidationPanel.css';

function ValidationPanel({ validation }) {
  if (validation.valid && validation.warnings.length === 0) {
    return (
      <div className="validation-panel">
        <div className="validation-success">
          <div className="success-icon">✅</div>
          <div>
            <h3>No Issues Found</h3>
            <p>Your CORD code is valid and ready to run!</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="validation-panel">
      {validation.errors.length > 0 && (
        <div className="validation-section">
          <h3 className="section-title error">❌ Errors ({validation.errors.length})</h3>
          <div className="issue-list">
            {validation.errors.map((error, index) => (
              <div key={index} className="issue-item error">
                <div className="issue-header">
                  <span className="issue-type">ERROR</span>
                  {error.line && <span className="issue-location">Line {error.line}</span>}
                </div>
                <div className="issue-message">{error.message}</div>
                {error.suggestion && (
                  <div className="issue-suggestion">
                    💡 Suggestion: {error.suggestion}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {validation.warnings.length > 0 && (
        <div className="validation-section">
          <h3 className="section-title warning">⚠️ Warnings ({validation.warnings.length})</h3>
          <div className="issue-list">
            {validation.warnings.map((warning, index) => (
              <div key={index} className="issue-item warning">
                <div className="issue-header">
                  <span className="issue-type">WARNING</span>
                  {warning.line && <span className="issue-location">Line {warning.line}</span>}
                </div>
                <div className="issue-message">{warning.message}</div>
                {warning.suggestion && (
                  <div className="issue-suggestion">
                    💡 Suggestion: {warning.suggestion}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default ValidationPanel;
