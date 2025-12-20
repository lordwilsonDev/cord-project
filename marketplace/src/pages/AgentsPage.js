import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FaDownload, FaStar, FaFilter } from 'react-icons/fa';
import './ListPage.css';
import { agents } from '../data/marketplaceData';

function AgentsPage() {
  const [filter, setFilter] = useState('all');
  const [sortBy, setSortBy] = useState('downloads');

  const filteredAgents = agents.filter(agent => {
    if (filter === 'all') return true;
    if (filter === 'verified') return agent.verified;
    if (filter === 'free') return agent.price === 'Free';
    return agent.category === filter;
  });

  const sortedAgents = [...filteredAgents].sort((a, b) => {
    if (sortBy === 'downloads') return b.downloads - a.downloads;
    if (sortBy === 'rating') return b.rating - a.rating;
    if (sortBy === 'name') return a.name.localeCompare(b.name);
    return 0;
  });

  return (
    <div className="list-page">
      <div className="page-header">
        <h1 className="page-title">🤖 Agents Marketplace</h1>
        <p className="page-subtitle">{agents.length} pre-built agents ready to deploy</p>
      </div>

      <div className="filters-bar">
        <div className="filter-group">
          <FaFilter />
          <select value={filter} onChange={(e) => setFilter(e.target.value)} className="filter-select">
            <option value="all">All Categories</option>
            <option value="verified">Verified Only</option>
            <option value="free">Free Only</option>
            <option value="Research">Research</option>
            <option value="Development">Development</option>
            <option value="Content">Content</option>
            <option value="Analytics">Analytics</option>
            <option value="Support">Support</option>
          </select>
        </div>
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
        {sortedAgents.map((agent) => (
          <Link key={agent.id} to={`/item/agent/${agent.id}`} className="item-card">
            <div className="item-header">
              <h3 className="item-name">{agent.name}</h3>
              {agent.verified && <span className="verified-badge">✓</span>}
            </div>
            <p className="item-description">{agent.description}</p>
            <div className="item-meta">
              <span className="item-author">by {agent.author}</span>
              <span className="badge badge-primary">{agent.category}</span>
            </div>
            <div className="item-stats">
              <span className="stat-item">
                <FaDownload /> {agent.downloads}
              </span>
              <span className="stat-item">
                <FaStar /> {agent.rating}
              </span>
              <span className="stat-item price">{agent.price}</span>
            </div>
            <div className="item-tags">
              {agent.tags.slice(0, 3).map((tag) => (
                <span key={tag} className="tag">#{tag}</span>
              ))}
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

export default AgentsPage;
