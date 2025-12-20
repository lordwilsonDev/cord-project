import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FaDownload, FaStar, FaRobot } from 'react-icons/fa';
import './ListPage.css';
import { swarms } from '../data/marketplaceData';

function SwarmsPage() {
  const [sortBy, setSortBy] = useState('downloads');

  const sortedSwarms = [...swarms].sort((a, b) => {
    if (sortBy === 'downloads') return b.downloads - a.downloads;
    if (sortBy === 'rating') return b.rating - a.rating;
    if (sortBy === 'name') return a.name.localeCompare(b.name);
    return 0;
  });

  return (
    <div className="list-page">
      <div className="page-header">
        <h1 className="page-title">🎯 Swarms Marketplace</h1>
        <p className="page-subtitle">{swarms.length} complete multi-agent workflows</p>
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
        {sortedSwarms.map((swarm) => (
          <Link key={swarm.id} to={`/item/swarm/${swarm.id}`} className="item-card">
            <div className="item-header">
              <h3 className="item-name">{swarm.name}</h3>
              {swarm.verified && <span className="verified-badge">✓</span>}
            </div>
            <p className="item-description">{swarm.description}</p>
            <div className="item-meta">
              <span className="item-author">by {swarm.author}</span>
              <span className="badge badge-success">{swarm.category}</span>
            </div>
            <div className="item-stats">
              <span className="stat-item">
                <FaRobot /> {swarm.agents} agents
              </span>
              <span className="stat-item">
                <FaDownload /> {swarm.downloads}
              </span>
              <span className="stat-item">
                <FaStar /> {swarm.rating}
              </span>
              <span className="stat-item price">{swarm.price}</span>
            </div>
            <div className="item-tags">
              {swarm.tags.map((tag) => (
                <span key={tag} className="tag">#{tag}</span>
              ))}
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

export default SwarmsPage;
