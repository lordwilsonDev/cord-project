import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FaDownload, FaStar } from 'react-icons/fa';
import './ListPage.css';
import { protocols } from '../data/marketplaceData';

function ProtocolsPage() {
  const [sortBy, setSortBy] = useState('downloads');

  const sortedProtocols = [...protocols].sort((a, b) => {
    if (sortBy === 'downloads') return b.downloads - a.downloads;
    if (sortBy === 'rating') return b.rating - a.rating;
    if (sortBy === 'name') return a.name.localeCompare(b.name);
    return 0;
  });

  return (
    <div className="list-page">
      <div className="page-header">
        <h1 className="page-title">🔗 Protocols Marketplace</h1>
        <p className="page-subtitle">{protocols.length} coordination protocols for agent swarms</p>
      </div>

      <div className="filters-bar">
        <div className="filter-group">
          <span>Sort by:</span>
          <select value={sortBy} onChange={(e) => setSortBy(e.target.value)} className="filter-select">
            <option value="downloads">Most Downloaded</option>
            <option value="rating">Highest Rated</option>
            <option value="name">Name</option>
          </select>
        </div>
      </div>

      <div className="items-grid">
        {sortedProtocols.map((protocol) => (
          <Link key={protocol.id} to={`/item/protocol/${protocol.id}`} className="item-card">
            <div className="item-header">
              <h3 className="item-name">{protocol.name}</h3>
              {protocol.verified && <span className="verified-badge">✓</span>}
            </div>
            <p className="item-description">{protocol.description}</p>
            <div className="item-meta">
              <span className="item-author">by {protocol.author}</span>
              <span className="badge badge-info">{protocol.category}</span>
            </div>
            <div className="item-stats">
              <span className="stat-item">
                <FaDownload /> {protocol.downloads}
              </span>
              <span className="stat-item">
                <FaStar /> {protocol.rating}
              </span>
              <span className="stat-item price">{protocol.price}</span>
            </div>
            <div className="item-tags">
              {protocol.tags.map((tag) => (
                <span key={tag} className="tag">#{tag}</span>
              ))}
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

export default ProtocolsPage;
