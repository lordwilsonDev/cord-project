import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { FaDownload, FaStar, FaCode, FaBook, FaArrowLeft, FaCopy, FaCheck } from 'react-icons/fa';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import ReactMarkdown from 'react-markdown';
import './DetailPage.css';
import { agents, protocols, swarms } from '../data/marketplaceData';

function DetailPage() {
  const { type, id } = useParams();
  const [activeTab, setActiveTab] = useState('code');
  const [copied, setCopied] = useState(false);

  // Find the item
  let item;
  let backLink;
  if (type === 'agent') {
    item = agents.find(a => a.id === id);
    backLink = '/agents';
  } else if (type === 'protocol') {
    item = protocols.find(p => p.id === id);
    backLink = '/protocols';
  } else if (type === 'swarm') {
    item = swarms.find(s => s.id === id);
    backLink = '/swarms';
  }

  if (!item) {
    return <div className="detail-page"><h2>Item not found</h2></div>;
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(item.code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleInstall = () => {
    // Simulate installation
    alert(`Installing ${item.name}...\n\nRun: cord install ${type}/${id}`);
  };

  return (
    <div className="detail-page">
      <Link to={backLink} className="back-link">
        <FaArrowLeft /> Back to {type}s
      </Link>

      <div className="detail-header">
        <div className="detail-title-section">
          <h1 className="detail-title">
            {item.name}
            {item.verified && <span className="verified-badge-large">✓ Verified</span>}
          </h1>
          <p className="detail-description">{item.description}</p>
          <div className="detail-meta">
            <span className="meta-item">by <strong>{item.author}</strong></span>
            <span className="meta-divider">•</span>
            <span className="meta-item badge badge-primary">{item.category}</span>
            <span className="meta-divider">•</span>
            <span className="meta-item"><FaDownload /> {item.downloads} downloads</span>
            <span className="meta-divider">•</span>
            <span className="meta-item"><FaStar /> {item.rating}/5.0</span>
          </div>
        </div>
        <div className="detail-actions">
          <button className="btn btn-primary btn-large" onClick={handleInstall}>
            <FaDownload /> Install
          </button>
          <div className="detail-price">{item.price}</div>
        </div>
      </div>

      <div className="detail-tags">
        {item.tags.map((tag) => (
          <span key={tag} className="tag-large">#{tag}</span>
        ))}
      </div>

      <div className="detail-content">
        <div className="tabs">
          <button 
            className={`tab ${activeTab === 'code' ? 'active' : ''}`}
            onClick={() => setActiveTab('code')}
          >
            <FaCode /> Code
          </button>
          <button 
            className={`tab ${activeTab === 'readme' ? 'active' : ''}`}
            onClick={() => setActiveTab('readme')}
          >
            <FaBook /> Documentation
          </button>
        </div>

        <div className="tab-content">
          {activeTab === 'code' && (
            <div className="code-section">
              <div className="code-header">
                <span className="code-title">{item.name}.cord</span>
                <button className="btn btn-secondary btn-small" onClick={handleCopy}>
                  {copied ? <><FaCheck /> Copied!</> : <><FaCopy /> Copy</>}
                </button>
              </div>
              <SyntaxHighlighter 
                language="javascript" 
                style={vscDarkPlus}
                customStyle={{
                  margin: 0,
                  borderRadius: '0 0 12px 12px',
                  fontSize: '14px'
                }}
              >
                {item.code}
              </SyntaxHighlighter>
            </div>
          )}

          {activeTab === 'readme' && (
            <div className="readme-section">
              <ReactMarkdown>{item.readme}</ReactMarkdown>
            </div>
          )}
        </div>
      </div>

      {type === 'swarm' && (
        <div className="swarm-info">
          <h3>Swarm Configuration</h3>
          <div className="info-grid">
            <div className="info-item">
              <div className="info-label">Agents</div>
              <div className="info-value">{item.agents}</div>
            </div>
            <div className="info-item">
              <div className="info-label">Category</div>
              <div className="info-value">{item.category}</div>
            </div>
            <div className="info-item">
              <div className="info-label">Rating</div>
              <div className="info-value">{item.rating}/5.0</div>
            </div>
          </div>
        </div>
      )}

      {type === 'agent' && item.model && (
        <div className="agent-info">
          <h3>Agent Configuration</h3>
          <div className="info-grid">
            <div className="info-item">
              <div className="info-label">Model</div>
              <div className="info-value">{item.model}</div>
            </div>
            <div className="info-item">
              <div className="info-label">Category</div>
              <div className="info-value">{item.category}</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default DetailPage;
