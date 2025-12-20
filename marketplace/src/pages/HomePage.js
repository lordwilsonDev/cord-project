import React from 'react';
import { Link } from 'react-router-dom';
import { FaRobot, FaNetworkWired, FaLayerGroup, FaDownload, FaStar, FaArrowRight } from 'react-icons/fa';
import { motion } from 'framer-motion';
import './HomePage.css';
import { agents, protocols, swarms, categories, stats } from '../data/marketplaceData';

function HomePage() {
  const featuredAgents = agents.slice(0, 3);
  const featuredProtocols = protocols.slice(0, 2);
  const featuredSwarms = swarms.slice(0, 2);

  return (
    <div className="home-page">
      {/* Hero Section */}
      <motion.section 
        className="hero"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <h1 className="hero-title">
          Discover Pre-Built <span className="gradient-text">AI Agents</span>
        </h1>
        <p className="hero-subtitle">
          Browse, share, and deploy production-ready agents, protocols, and swarms
        </p>
        <div className="hero-stats">
          <div className="stat">
            <div className="stat-value">{stats.totalAgents}</div>
            <div className="stat-label">Agents</div>
          </div>
          <div className="stat">
            <div className="stat-value">{stats.totalProtocols}</div>
            <div className="stat-label">Protocols</div>
          </div>
          <div className="stat">
            <div className="stat-value">{stats.totalSwarms}</div>
            <div className="stat-label">Swarms</div>
          </div>
          <div className="stat">
            <div className="stat-value">{stats.totalDownloads.toLocaleString()}</div>
            <div className="stat-label">Downloads</div>
          </div>
        </div>
      </motion.section>

      {/* Categories */}
      <section className="categories-section">
        <h2 className="section-title">Browse by Category</h2>
        <div className="categories-grid">
          {categories.map((category, index) => (
            <motion.div
              key={category.name}
              className="category-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
            >
              <div className="category-icon">{category.icon}</div>
              <div className="category-name">{category.name}</div>
              <div className="category-count">{category.count} items</div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Featured Agents */}
      <section className="featured-section">
        <div className="section-header">
          <h2 className="section-title">
            <FaRobot /> Featured Agents
          </h2>
          <Link to="/agents" className="view-all">
            View All <FaArrowRight />
          </Link>
        </div>
        <div className="items-grid">
          {featuredAgents.map((agent) => (
            <ItemCard key={agent.id} item={agent} type="agent" />
          ))}
        </div>
      </section>

      {/* Featured Protocols */}
      <section className="featured-section">
        <div className="section-header">
          <h2 className="section-title">
            <FaNetworkWired /> Featured Protocols
          </h2>
          <Link to="/protocols" className="view-all">
            View All <FaArrowRight />
          </Link>
        </div>
        <div className="items-grid">
          {featuredProtocols.map((protocol) => (
            <ItemCard key={protocol.id} item={protocol} type="protocol" />
          ))}
        </div>
      </section>

      {/* Featured Swarms */}
      <section className="featured-section">
        <div className="section-header">
          <h2 className="section-title">
            <FaLayerGroup /> Featured Swarms
          </h2>
          <Link to="/swarms" className="view-all">
            View All <FaArrowRight />
          </Link>
        </div>
        <div className="items-grid">
          {featuredSwarms.map((swarm) => (
            <ItemCard key={swarm.id} item={swarm} type="swarm" />
          ))}
        </div>
      </section>
    </div>
  );
}

function ItemCard({ item, type }) {
  return (
    <Link to={`/item/${type}/${item.id}`} className="item-card">
      <div className="item-header">
        <h3 className="item-name">{item.name}</h3>
        {item.verified && <span className="verified-badge">✓</span>}
      </div>
      <p className="item-description">{item.description}</p>
      <div className="item-meta">
        <span className="item-author">by {item.author}</span>
        <span className="item-category badge badge-primary">{item.category}</span>
      </div>
      <div className="item-stats">
        <span className="stat-item">
          <FaDownload /> {item.downloads}
        </span>
        <span className="stat-item">
          <FaStar /> {item.rating}
        </span>
        <span className="stat-item price">{item.price}</span>
      </div>
      <div className="item-tags">
        {item.tags.slice(0, 3).map((tag) => (
          <span key={tag} className="tag">#{tag}</span>
        ))}
      </div>
    </Link>
  );
}

export default HomePage;
