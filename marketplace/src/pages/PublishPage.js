import React, { useState } from 'react';
import { FaUpload, FaCode, FaBook } from 'react-icons/fa';
import './PublishPage.css';

function PublishPage() {
  const [formData, setFormData] = useState({
    type: 'agent',
    name: '',
    description: '',
    category: 'Research',
    code: '',
    readme: '',
    tags: '',
    price: 'Free'
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    alert('Publishing to marketplace...\n\nYour item will be reviewed and published within 24 hours.');
    console.log('Publishing:', formData);
  };

  return (
    <div className="publish-page">
      <div className="publish-header">
        <h1 className="publish-title">🚀 Publish to Marketplace</h1>
        <p className="publish-subtitle">Share your agents, protocols, and swarms with the community</p>
      </div>

      <form className="publish-form" onSubmit={handleSubmit}>
        <div className="form-section">
          <h2 className="section-title">Basic Information</h2>
          
          <div className="form-group">
            <label className="form-label">Type *</label>
            <select 
              name="type" 
              value={formData.type} 
              onChange={handleChange}
              className="form-input"
              required
            >
              <option value="agent">Agent</option>
              <option value="protocol">Protocol</option>
              <option value="swarm">Swarm</option>
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">Name *</label>
            <input
              type="text"
              name="name"
              value={formData.name}
              onChange={handleChange}
              className="form-input"
              placeholder="e.g., Research Assistant"
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Description *</label>
            <textarea
              name="description"
              value={formData.description}
              onChange={handleChange}
              className="form-textarea"
              placeholder="Describe what your item does and its key features..."
              rows={4}
              required
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Category *</label>
              <select 
                name="category" 
                value={formData.category} 
                onChange={handleChange}
                className="form-input"
                required
              >
                <option value="Research">Research</option>
                <option value="Development">Development</option>
                <option value="Content">Content</option>
                <option value="Analytics">Analytics</option>
                <option value="Support">Support</option>
                <option value="Language">Language</option>
                <option value="Coordination">Coordination</option>
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Price *</label>
              <select 
                name="price" 
                value={formData.price} 
                onChange={handleChange}
                className="form-input"
                required
              >
                <option value="Free">Free</option>
                <option value="$4.99/mo">$4.99/mo</option>
                <option value="$9.99/mo">$9.99/mo</option>
                <option value="$19.99/mo">$19.99/mo</option>
                <option value="$29.99/mo">$29.99/mo</option>
              </select>
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Tags (comma-separated) *</label>
            <input
              type="text"
              name="tags"
              value={formData.tags}
              onChange={handleChange}
              className="form-input"
              placeholder="e.g., research, analysis, automation"
              required
            />
          </div>
        </div>

        <div className="form-section">
          <h2 className="section-title">
            <FaCode /> Code
          </h2>
          <div className="form-group">
            <label className="form-label">CORD Code *</label>
            <textarea
              name="code"
              value={formData.code}
              onChange={handleChange}
              className="form-textarea code-textarea"
              placeholder={`agent "my_agent" {
  model = "gpt-4"
  role = "Assistant"
  
  interface {
    input = string
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget = "$0.50"
  }
}`}
              rows={15}
              required
            />
          </div>
        </div>

        <div className="form-section">
          <h2 className="section-title">
            <FaBook /> Documentation
          </h2>
          <div className="form-group">
            <label className="form-label">README (Markdown) *</label>
            <textarea
              name="readme"
              value={formData.readme}
              onChange={handleChange}
              className="form-textarea"
              placeholder={`# My Agent

Description of your agent...

## Features
- Feature 1
- Feature 2

## Usage
How to use your agent...`}
              rows={12}
              required
            />
          </div>
        </div>

        <div className="form-actions">
          <button type="button" className="btn btn-secondary">
            Save Draft
          </button>
          <button type="submit" className="btn btn-primary">
            <FaUpload /> Publish
          </button>
        </div>
      </form>
    </div>
  );
}

export default PublishPage;
