# CORD Docker Deployment Guide

<div align="center">
  <h3>🐳 Complete Docker Setup for CORD Platform</h3>
  <p>Production-ready containerized deployment with monitoring, tracing, and high availability</p>
</div>

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Services](#services)
- [Configuration](#configuration)
- [Monitoring](#monitoring)
- [Scaling](#scaling)
- [Troubleshooting](#troubleshooting)
- [Production Deployment](#production-deployment)

## Overview

The CORD Docker setup provides a complete, production-ready environment with:

- **CORD Runtime** - Core orchestration engine
- **PostgreSQL** - Persistent data storage
- **Redis** - Caching and message queue
- **Temporal** - Durable execution engine
- **Prometheus** - Metrics collection
- **Grafana** - Metrics visualization
- **Jaeger** - Distributed tracing
- **Nginx** - Reverse proxy and load balancer
- **Web UIs** - Visualizer, Playground, Marketplace

## Architecture

```
┌──────────────────────────────────────────────────┐
│                    Nginx (Port 80)                      │
│              Reverse Proxy & Load Balancer              │
└──────────────────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                │                 │
   ┌────┴────┐    ┌────┴────┐    ┌────┴────┐
   │ Visualizer│    │Playground│    │Marketplace│
   │  (React) │    │  (React) │    │  (React)  │
   └──────────┘    └──────────┘    └────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                │                 │
   ┌────┴────┐    ┌────┴────┐    ┌────┴────┐
   │  CORD   │    │ Grafana │    │  Jaeger  │
   │ Runtime │    │Dashboard│    │ Tracing │
   └────┬────┘    └────┬────┘    └──────────┘
        │                │
        │         ┌──────┴──────┐
        │         │  Prometheus  │
        │         │   Metrics    │
        │         └─────────────┘
        │
   ┌────┼────────────────────────────────────────┐
   │    │                                            │
┌──┴────┴──┐  ┌──────────┐  ┌──────────┐
│PostgreSQL│  │  Redis   │  │ Temporal │
│ Database │  │  Cache   │  │  Engine  │
└──────────┘  └──────────┘  └──────────┘
```

## Prerequisites

### Required Software

- **Docker** >= 20.10
- **Docker Compose** >= 2.0
- **Git**

### System Requirements

- **CPU**: 4+ cores recommended
- **RAM**: 8GB minimum, 16GB recommended
- **Disk**: 20GB free space
- **OS**: Linux, macOS, or Windows with WSL2

### Installation

#### macOS

```bash
brew install docker docker-compose
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install docker.io docker-compose
sudo usermod -aG docker $USER
```

#### Windows

Install [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop)

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/cord.git
cd cord
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
nano .env
```

**Important**: Set your LLM API keys:

```bash
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Start All Services

```bash
docker-compose up -d
```

This will:
- Build all Docker images
- Start all services
- Initialize the database
- Set up networking

### 4. Verify Deployment

```bash
docker-compose ps
```

All services should show "Up" status.

### 5. Access the Platform

| Service | URL | Description |
|---------|-----|-------------|
| **Visualizer** | http://localhost/visualizer | Interactive swarm visualization |
| **Playground** | http://localhost/playground | Web-based CORD IDE |
| **Marketplace** | http://localhost/marketplace | Agent marketplace |
| **API** | http://localhost/api | REST API |
| **Monitoring** | http://localhost:8080 | CORD dashboard |
| **Grafana** | http://localhost:3001 | Metrics (admin/admin) |
| **Prometheus** | http://localhost:9090 | Raw metrics |
| **Jaeger** | http://localhost:16686 | Distributed tracing |
| **Temporal UI** | http://localhost:8088 | Workflow engine |

## Services

### CORD Runtime

**Container**: `cord-runtime`  
**Ports**: 8000 (API), 8080 (Dashboard)  
**Health**: http://localhost:8000/health

The core orchestration engine that executes CORD swarms.

```bash
# View logs
docker-compose logs -f cord-runtime

# Restart
docker-compose restart cord-runtime

# Execute command
docker-compose exec cord-runtime cord --version
```

### PostgreSQL

**Container**: `cord-postgres`  
**Port**: 5432  
**Database**: `cord`  
**User**: `cord`

Persistent storage for execution history, state, and catalog.

```bash
# Connect to database
docker-compose exec postgres psql -U cord -d cord

# Backup database
docker-compose exec postgres pg_dump -U cord cord > backup.sql

# Restore database
cat backup.sql | docker-compose exec -T postgres psql -U cord cord
```

### Redis

**Container**: `cord-redis`  
**Port**: 6379

Caching layer and message queue.

```bash
# Connect to Redis
docker-compose exec redis redis-cli

# Monitor commands
docker-compose exec redis redis-cli MONITOR

# Get stats
docker-compose exec redis redis-cli INFO
```

### Temporal

**Container**: `cord-temporal`  
**Ports**: 7233 (gRPC), 8233 (HTTP)

Durable execution engine for reliable workflows.

```bash
# View Temporal logs
docker-compose logs -f temporal

# Access Temporal CLI
docker-compose exec temporal temporal workflow list
```

### Monitoring Stack

#### Prometheus

```bash
# Check targets
curl http://localhost:9090/api/v1/targets

# Query metrics
curl 'http://localhost:9090/api/v1/query?query=cord_agent_executions_total'
```

#### Grafana

- **URL**: http://localhost:3001
- **Username**: admin
- **Password**: admin (change on first login)

Pre-configured dashboards:
- CORD Overview
- Agent Performance
- System Metrics

#### Jaeger

- **URL**: http://localhost:16686

View distributed traces of swarm executions.

## Configuration

### Environment Variables

Edit `.env` file:

```bash
# Database
POSTGRES_PASSWORD=your_secure_password

# API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Security
SECRET_KEY=your_random_secret_key
JWT_SECRET=your_jwt_secret

# Cost Control
MAX_COST_PER_EXECUTION=10.00
MAX_COST_PER_DAY=100.00
```

### Resource Limits

Edit `docker-compose.yml` to add resource constraints:

```yaml
services:
  cord-runtime:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

### Volumes

Persistent data is stored in Docker volumes:

```bash
# List volumes
docker volume ls | grep cord

# Inspect volume
docker volume inspect cord-project_postgres-data

# Backup volume
docker run --rm -v cord-project_postgres-data:/data -v $(pwd):/backup \
  alpine tar czf /backup/postgres-backup.tar.gz /data

# Restore volume
docker run --rm -v cord-project_postgres-data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/postgres-backup.tar.gz -C /
```

## Monitoring

### Health Checks

```bash
# Check all services
docker-compose ps

# Check specific service health
curl http://localhost:8000/health

# View health check logs
docker inspect --format='{{json .State.Health}}' cord-runtime | jq
```

### Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f cord-runtime

# Last 100 lines
docker-compose logs --tail=100 cord-runtime

# Since timestamp
docker-compose logs --since 2024-01-01T00:00:00 cord-runtime
```

### Metrics

Access Prometheus metrics:

```bash
# CORD Runtime metrics
curl http://localhost:8000/metrics

# Prometheus targets
curl http://localhost:9090/api/v1/targets
```

## Scaling

### Horizontal Scaling

Scale CORD Runtime workers:

```bash
docker-compose up -d --scale cord-runtime=3
```

Update Nginx configuration to load balance:

```nginx
upstream cord_runtime {
    server cord-runtime-1:8000;
    server cord-runtime-2:8000;
    server cord-runtime-3:8000;
}
```

### Vertical Scaling

Increase resources in `docker-compose.yml`:

```yaml
services:
  cord-runtime:
    deploy:
      resources:
        limits:
          cpus: '4.0'
          memory: 8G
```

## Troubleshooting

### Common Issues

#### Services Won't Start

```bash
# Check logs
docker-compose logs

# Check disk space
df -h

# Check Docker daemon
sudo systemctl status docker
```

#### Database Connection Errors

```bash
# Verify PostgreSQL is running
docker-compose ps postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Test connection
docker-compose exec postgres pg_isready -U cord
```

#### Out of Memory

```bash
# Check memory usage
docker stats

# Increase Docker memory limit (Docker Desktop)
# Settings > Resources > Memory

# Clean up unused resources
docker system prune -a
```

#### Port Conflicts

```bash
# Check what's using a port
lsof -i :8000

# Change port in docker-compose.yml
ports:
  - "8001:8000"  # Use 8001 instead
```

### Reset Everything

```bash
# Stop all services
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Clean rebuild
docker-compose build --no-cache
docker-compose up -d
```

## Production Deployment

### Security Checklist

- [ ] Change all default passwords
- [ ] Enable SSL/TLS (see SSL section below)
- [ ] Set strong `SECRET_KEY` and `JWT_SECRET`
- [ ] Configure firewall rules
- [ ] Enable authentication on all services
- [ ] Use secrets management (Docker Secrets, Vault)
- [ ] Regular security updates
- [ ] Enable audit logging

### SSL/TLS Setup

1. **Generate certificates** (or use Let's Encrypt):

```bash
mkdir -p deployment/ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout deployment/ssl/key.pem \
  -out deployment/ssl/cert.pem
```

2. **Update `.env`**:

```bash
SSL_ENABLED=true
SSL_CERT_PATH=/etc/nginx/ssl/cert.pem
SSL_KEY_PATH=/etc/nginx/ssl/key.pem
```

3. **Uncomment SSL block** in `deployment/nginx.conf`

4. **Restart Nginx**:

```bash
docker-compose restart nginx
```

### Backup Strategy

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups/cord-$(date +%Y%m%d-%H%M%S)"
mkdir -p $BACKUP_DIR

# Backup database
docker-compose exec -T postgres pg_dump -U cord cord > $BACKUP_DIR/database.sql

# Backup volumes
docker run --rm -v cord-project_cord-data:/data -v $BACKUP_DIR:/backup \
  alpine tar czf /backup/cord-data.tar.gz /data

# Backup configuration
cp .env $BACKUP_DIR/
cp docker-compose.yml $BACKUP_DIR/

echo "Backup completed: $BACKUP_DIR"
```

### Monitoring & Alerts

Set up Alertmanager with Prometheus:

```yaml
# deployment/alertmanager.yml
route:
  receiver: 'email'

receivers:
  - name: 'email'
    email_configs:
      - to: 'ops@example.com'
        from: 'alertmanager@example.com'
        smarthost: 'smtp.example.com:587'
```

### High Availability

For production HA setup:

1. **Multiple CORD Runtime instances** (load balanced)
2. **PostgreSQL replication** (primary + replicas)
3. **Redis Sentinel** (automatic failover)
4. **Temporal cluster** (multiple nodes)
5. **External load balancer** (AWS ALB, GCP LB)

## Commands Reference

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart service
docker-compose restart <service>

# View logs
docker-compose logs -f <service>

# Execute command
docker-compose exec <service> <command>

# Scale service
docker-compose up -d --scale <service>=<count>

# Rebuild service
docker-compose build <service>

# Pull latest images
docker-compose pull

# Check status
docker-compose ps

# View resource usage
docker stats
```

## Support

For issues and questions:
- **Documentation**: https://cord-lang.org/docs
- **GitHub Issues**: https://github.com/yourusername/cord/issues
- **Discord**: https://discord.gg/cord

---

<div align="center">
  <p>Built with ❤️ by the CORD Team</p>
  <p>🐳 Making Multi-Agent AI Production-Ready</p>
</div>
