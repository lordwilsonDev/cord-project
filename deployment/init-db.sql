-- CORD Database Initialization Script

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Swarm executions table
CREATE TABLE IF NOT EXISTS swarm_executions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    swarm_name VARCHAR(255) NOT NULL,
    status VARCHAR(50) NOT NULL,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Agent executions table
CREATE TABLE IF NOT EXISTS agent_executions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    swarm_execution_id UUID REFERENCES swarm_executions(id) ON DELETE CASCADE,
    agent_name VARCHAR(255) NOT NULL,
    status VARCHAR(50) NOT NULL,
    input JSONB,
    output JSONB,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration_ms INTEGER,
    cost_usd DECIMAL(10, 4),
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- State snapshots table
CREATE TABLE IF NOT EXISTS state_snapshots (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    swarm_execution_id UUID REFERENCES swarm_executions(id) ON DELETE CASCADE,
    snapshot_data JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Metrics table
CREATE TABLE IF NOT EXISTS metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    metric_name VARCHAR(255) NOT NULL,
    metric_value DECIMAL(20, 4) NOT NULL,
    labels JSONB,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Events table (for audit log)
CREATE TABLE IF NOT EXISTS events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID,
    user_id VARCHAR(255),
    event_data JSONB,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Agents catalog table
CREATE TABLE IF NOT EXISTS agents_catalog (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    author VARCHAR(255),
    category VARCHAR(100),
    model VARCHAR(100),
    code TEXT NOT NULL,
    readme TEXT,
    tags TEXT[],
    downloads INTEGER DEFAULT 0,
    rating DECIMAL(3, 2),
    price VARCHAR(50) DEFAULT 'Free',
    verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Protocols catalog table
CREATE TABLE IF NOT EXISTS protocols_catalog (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    author VARCHAR(255),
    category VARCHAR(100),
    code TEXT NOT NULL,
    readme TEXT,
    tags TEXT[],
    downloads INTEGER DEFAULT 0,
    rating DECIMAL(3, 2),
    price VARCHAR(50) DEFAULT 'Free',
    verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Swarms catalog table
CREATE TABLE IF NOT EXISTS swarms_catalog (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    author VARCHAR(255),
    category VARCHAR(100),
    agent_count INTEGER,
    code TEXT NOT NULL,
    readme TEXT,
    tags TEXT[],
    downloads INTEGER DEFAULT 0,
    rating DECIMAL(3, 2),
    price VARCHAR(50) DEFAULT 'Free',
    verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_swarm_executions_status ON swarm_executions(status);
CREATE INDEX idx_swarm_executions_started_at ON swarm_executions(started_at DESC);
CREATE INDEX idx_agent_executions_swarm_id ON agent_executions(swarm_execution_id);
CREATE INDEX idx_agent_executions_status ON agent_executions(status);
CREATE INDEX idx_agent_executions_started_at ON agent_executions(started_at DESC);
CREATE INDEX idx_state_snapshots_swarm_id ON state_snapshots(swarm_execution_id);
CREATE INDEX idx_metrics_name_timestamp ON metrics(metric_name, timestamp DESC);
CREATE INDEX idx_events_type_timestamp ON events(event_type, timestamp DESC);
CREATE INDEX idx_agents_catalog_category ON agents_catalog(category);
CREATE INDEX idx_agents_catalog_downloads ON agents_catalog(downloads DESC);
CREATE INDEX idx_protocols_catalog_category ON protocols_catalog(category);
CREATE INDEX idx_swarms_catalog_category ON swarms_catalog(category);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at triggers
CREATE TRIGGER update_swarm_executions_updated_at BEFORE UPDATE ON swarm_executions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agent_executions_updated_at BEFORE UPDATE ON agent_executions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agents_catalog_updated_at BEFORE UPDATE ON agents_catalog
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_protocols_catalog_updated_at BEFORE UPDATE ON protocols_catalog
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_swarms_catalog_updated_at BEFORE UPDATE ON swarms_catalog
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data
INSERT INTO agents_catalog (name, description, author, category, model, code, readme, tags, downloads, rating, verified)
VALUES 
    ('Research Assistant', 'Intelligent research agent with web scraping capabilities', 'CORD Team', 'Research', 'gpt-4', 
     'agent "research_assistant" { model = "gpt-4" }', '# Research Assistant\n\nA powerful research agent.', 
     ARRAY['research', 'analysis'], 1250, 4.8, true),
    ('Code Reviewer', 'Automated code review agent', 'CORD Team', 'Development', 'gpt-4', 
     'agent "code_reviewer" { model = "gpt-4" }', '# Code Reviewer\n\nReviews code for quality.', 
     ARRAY['code', 'review'], 890, 4.7, true);

INSERT INTO protocols_catalog (name, description, author, category, code, readme, tags, downloads, rating, verified)
VALUES 
    ('Debate Protocol', 'Turn-based debate system for agent consensus', 'CORD Team', 'Coordination', 
     'protocol "debate" { type = "turn_based" }', '# Debate Protocol\n\nEnables structured debates.', 
     ARRAY['debate', 'consensus'], 580, 4.7, true);

INSERT INTO swarms_catalog (name, description, author, category, agent_count, code, readme, tags, downloads, rating, verified)
VALUES 
    ('Research Pipeline', 'Complete research workflow with scraping, analysis, and reporting', 'CORD Team', 'Research', 3, 
     'swarm "research_pipeline" { }', '# Research Pipeline\n\nEnd-to-end research automation.', 
     ARRAY['research', 'pipeline'], 450, 4.8, true);

COMMIT;
