import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { FaSearch, FaPlus, FaRobot, FaNetworkWired, FaLayerGroup, FaHome } from 'react-icons/fa';
import './Header.css';

function Header() {
  const [searchQuery, setSearchQuery] = useState('');
  const location = useLocation();

  const isActive = (path) => location.pathname === path;

  return (
    <header className="header">
      <div className="header-container">
        <Link to="/" className="logo">
          <span className="logo-icon">🎯</span>
          <span className="logo-text">CORD Marketplace</span>
        </Link>

        <nav className="nav">
          <Link to="/" className={`nav-link ${isActive('/') ? 'active' : ''}`}>
            <FaHome /> Home
          </Link>
          <Link to="/agents" className={`nav-link ${isActive('/agents') ? 'active' : ''}`}>
            <FaRobot /> Agents
          </Link>
          <Link to="/protocols" className={`nav-link ${isActive('/protocols') ? 'active' : ''}`}>
            <FaNetworkWired /> Protocols
          </Link>
          <Link to="/swarms" className={`nav-link ${isActive('/swarms') ? 'active' : ''}`}>
            <FaLayerGroup /> Swarms
          </Link>
        </nav>

        <div className="header-actions">
          <div className="search-box">
            <FaSearch className="search-icon" />
            <input
              type="text"
              placeholder="Search agents, protocols, swarms..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="search-input"
            />
          </div>
          <Link to="/publish" className="btn btn-primary">
            <FaPlus /> Publish
          </Link>
        </div>
      </div>
    </header>
  );
}

export default Header;
