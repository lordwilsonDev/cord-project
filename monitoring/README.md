# CORD Production Monitoring Setup

<div align="center">
  <h2>📊 Complete Observability Stack</h2>
  <p>Enterprise-grade monitoring, alerting, and visualization for CORD</p>
</div>

## Overview

This directory contains a complete production monitoring setup for CORD with:

- **Prometheus** - Metrics collection and alerting
- **Grafana** - Visualization and dashboards
- **Alertmanager** - Alert routing and notification
- **Jaeger** - Distributed tracing
- **Loki** - Log aggregation (optional)

## Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    CORD Runtime                           │
│  (Exposes /metrics endpoint with Prometheus format)       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ (scrapes every 15s)
                         ▼
┌────────────────────────────────────────────────────────────┐
│                      Prometheus                            │
│  - Stores metrics (30 day retention)                       │
│  - Evaluates alert rules                                   │
│  - Sends alerts to Alertmanager                            │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
┌────────────┐  ┌────────────┐  ┌────────────┐
│  Grafana   │  │Alertmanager│  │   Jaeger   │
│(Dashboards)│  │ (Alerts)  │  │  (Traces) │
└────────────┘  └────────────┘  └────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────┐
│              Notification Channels                        │
│  - Slack (#cord-alerts, #cord-critical)                   │
│  - PagerDuty (critical only)                              │
│  - Email (cost alerts)                                    │
└────────────────────────────────────────────────────────────┘
```

## Quick Start

### 1. Using Docker Compose

The easiest way to get started:

```bash
# From the project root
cd deployment
docker-compose up -d
```

This starts all monitoring services automatically.

### 2. Using Kubernetes

```bash
# From the project root
kubectl apply -f k8s/monitoring.yaml
```

### 3. Access Dashboards

- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Alertmanager**: http://localhost:9093
- **Jaeger**: http://localhost:16686

## Grafana Dashboards

We provide 4 pre-built dashboards:

### 1. CORD Platform Overview (`cord-overview.json`)

**Metrics:**
- Active swarms count
- Total agents count
- Success rate (gauge)
- API cost (last hour)
- Swarm execution rate (graph)
- Agent execution duration (p95)
- Error rate by type
- API cost by model (pie chart)

**Use Case:** High-level health check and KPIs

### 2. CORD Agents Performance (`cord-agents.json`)

**Metrics:**
- Agent execution count
- Agent success rate
- Agent duration (p50, p95, p99)
- Token usage by agent
- Cost per execution
- Retry rate
- Timeout rate

**Use Case:** Deep dive into individual agent performance

### 3. CORD Cost Analysis (`cord-costs.json`)

**Metrics:**
- Total cost (24h)
- Cost per hour
- Projected monthly cost
- Budget utilization (gauge)
- Cost over time
- Cost by model/swarm/agent
- Token usage
- Cost efficiency

**Use Case:** Financial monitoring and optimization

### 4. CORD Error Analysis (`cord-errors.json`)

**Metrics:**
- Total errors (1h)
- Error rate
- Circuit breakers open
- Failed swarms
- Errors by agent/swarm
- Error types distribution
- Circuit breaker state
- Recent error logs

**Use Case:** Troubleshooting and reliability monitoring

## Prometheus Alerts

We provide 25+ alert rules across 6 categories:

### Swarm Alerts

| Alert | Threshold | Severity | Description |
|-------|-----------|----------|-------------|
| HighSwarmFailureRate | >10% for 5m | Critical | Too many swarm failures |
| SwarmExecutionStalled | 0 for 10m | Warning | No executions detected |
| LongRunningSwarm | >1 hour | Warning | Swarm running too long |

### Agent Alerts

| Alert | Threshold | Severity | Description |
|-------|-----------|----------|-------------|
| HighAgentErrorRate | >20% for 5m | Warning | Agent errors too high |
| AgentTimeout | >0.1/s for 5m | Warning | Agent timeouts detected |
| HighAgentRetryRate | >50% for 10m | Warning | Too many retries |
| SlowAgentExecution | p95 >60s for 10m | Warning | Agent too slow |

### Cost Alerts

| Alert | Threshold | Severity | Description |
|-------|-----------|----------|-------------|
| HighCostRate | >$10/hour for 5m | Warning | Cost rate too high |
| BudgetExceeded | >$100/day | Critical | Daily budget exceeded |
| UnexpectedCostSpike | 2x increase | Warning | Sudden cost increase |
| ExpensiveAgent | >$1/exec for 15m | Warning | Agent too expensive |

### Performance Alerts

| Alert | Threshold | Severity | Description |
|-------|-----------|----------|-------------|
| HighMemoryUsage | >80% for 5m | Warning | Memory usage high |
| HighCPUUsage | >80% for 10m | Warning | CPU usage high |
| DatabaseConnectionPoolExhausted | >90% for 5m | Critical | DB connections low |
| HighDatabaseLatency | p95 >1s for 10m | Warning | DB queries slow |

### Circuit Breaker Alerts

| Alert | Threshold | Severity | Description |
|-------|-----------|----------|-------------|
| CircuitBreakerOpen | Open for 5m | Critical | Circuit breaker tripped |
| HighCircuitBreakerTripRate | >0.1/s for 5m | Warning | Frequent trips |

### System Alerts

| Alert | Threshold | Severity | Description |
|-------|-----------|----------|-------------|
| ServiceDown | Down for 1m | Critical | Service unavailable |
| HighErrorRate | >1/s for 5m | Warning | Too many errors |
| RateLimitExceeded | >0.1/s for 5m | Warning | Rate limits hit |
| DiskSpaceLow | <10% free | Critical | Low disk space |

## Alertmanager Configuration

### Notification Channels

**Slack:**
- `#cord-alerts` - Default alerts
- `#cord-critical` - Critical alerts only
- `#cord-warnings` - Warning alerts
- `#cord-costs` - Cost-related alerts

**PagerDuty:**
- Critical alerts only
- 24/7 on-call rotation

**Email:**
- Cost alerts to finance team
- Critical alerts to engineering leads

### Alert Routing

```yaml
Severity: Critical → Slack + PagerDuty
Severity: Warning → Slack only
Alertname: HighCost → Slack + Email
```

### Grouping & Throttling

- **Group Wait**: 10s (wait before sending first alert)
- **Group Interval**: 10s (wait before sending batch)
- **Repeat Interval**: 12h (resend if not resolved)

## Metrics Reference

### Swarm Metrics

```python
# Counter: Total swarm executions
cord_swarm_executions_total{swarm_name="research_pipeline"}

# Counter: Successful executions
cord_swarm_executions_success{swarm_name="research_pipeline"}

# Counter: Failed executions
cord_swarm_executions_failed{swarm_name="research_pipeline"}

# Gauge: Currently active swarms
cord_swarm_executions_active

# Histogram: Execution duration
cord_swarm_execution_duration_seconds{swarm_name="research_pipeline"}
```

### Agent Metrics

```python
# Counter: Total agent executions
cord_agent_executions_total{agent_name="researcher", swarm_name="research_pipeline"}

# Counter: Successful executions
cord_agent_executions_success{agent_name="researcher"}

# Counter: Agent errors
cord_agent_errors_total{agent_name="researcher", error_type="timeout"}

# Counter: Retries
cord_agent_retries_total{agent_name="researcher"}

# Counter: Timeouts
cord_agent_timeouts_total{agent_name="researcher"}

# Histogram: Execution duration
cord_agent_duration_seconds{agent_name="researcher"}

# Counter: Token usage
cord_agent_tokens_total{agent_name="researcher", token_type="input"}

# Counter: Cost
cord_agent_cost_total{agent_name="researcher", model="gpt-4"}
```

### Cost Metrics

```python
# Counter: Total API cost
cord_api_cost_total{model="gpt-4", swarm_name="research_pipeline"}

# Gauge: Current budget utilization
cord_budget_utilization_percent

# Counter: Budget exceeded events
cord_budget_exceeded_total
```

### Circuit Breaker Metrics

```python
# Gauge: Circuit breaker state (0=closed, 1=half-open, 2=open)
cord_circuit_breaker_state{agent_name="researcher"}

# Counter: Circuit breaker trips
cord_circuit_breaker_trips_total{agent_name="researcher"}

# Counter: Rejected requests
cord_circuit_breaker_rejected_total{agent_name="researcher"}
```

### System Metrics

```python
# Counter: Total errors
cord_errors_total{error_type="validation_error"}

# Counter: Rate limit exceeded
cord_rate_limit_exceeded_total

# Gauge: Database connections
cord_db_connections_active
cord_db_connections_max

# Histogram: Database query duration
cord_db_query_duration_seconds
```

## Setup Instructions

### 1. Configure Slack Notifications

```bash
# Create Slack webhook
# Go to: https://api.slack.com/apps
# Create app → Incoming Webhooks → Add to Workspace

# Set environment variable
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/YOUR/WEBHOOK/URL"

# Or add to .env file
echo "SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL" >> .env
```

### 2. Configure PagerDuty

```bash
# Get PagerDuty integration key
# Go to: Services → Service Directory → Your Service → Integrations
# Add integration → Prometheus

export PAGERDUTY_SERVICE_KEY="your-service-key"
```

### 3. Configure Email Alerts

```bash
# SMTP configuration
export SMTP_USERNAME="alerts@cord-lang.org"
export SMTP_PASSWORD="your-password"
```

### 4. Import Grafana Dashboards

**Option 1: Automatic (Docker Compose)**

Dashboards are automatically imported on startup.

**Option 2: Manual Import**

1. Open Grafana (http://localhost:3001)
2. Login (admin/admin)
3. Go to Dashboards → Import
4. Upload JSON files from `monitoring/grafana/dashboards/`

### 5. Configure Prometheus Targets

Edit `monitoring/prometheus/prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'cord-runtime'
    static_configs:
      - targets: ['cord-runtime:8000']
    metrics_path: '/metrics'
    scrape_interval: 15s
```

## Customization

### Adding Custom Metrics

```python
# In your CORD code
from prometheus_client import Counter, Histogram

# Define metric
custom_metric = Counter(
    'cord_custom_metric_total',
    'Description of custom metric',
    ['label1', 'label2']
)

# Increment metric
custom_metric.labels(label1='value1', label2='value2').inc()
```

### Adding Custom Alerts

Edit `monitoring/prometheus/alerts.yml`:

```yaml
groups:
  - name: custom_alerts
    rules:
      - alert: CustomAlert
        expr: custom_metric > 100
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Custom alert triggered"
          description: "Metric value: {{ $value }}"
```

### Creating Custom Dashboards

1. Create dashboard in Grafana UI
2. Export as JSON
3. Save to `monitoring/grafana/dashboards/`
4. Add to provisioning config

## Troubleshooting

### Prometheus Not Scraping Metrics

```bash
# Check Prometheus targets
curl http://localhost:9090/targets

# Check CORD metrics endpoint
curl http://localhost:8000/metrics

# Check Prometheus logs
docker logs cord-prometheus
```

### Alerts Not Firing

```bash
# Check alert rules
curl http://localhost:9090/api/v1/rules

# Check Alertmanager
curl http://localhost:9093/api/v2/alerts

# Test alert
curl -X POST http://localhost:9093/api/v1/alerts -d '[{"labels":{"alertname":"test"}}]'
```

### Grafana Dashboards Not Loading

```bash
# Check Grafana logs
docker logs cord-grafana

# Verify datasource
curl http://admin:admin@localhost:3001/api/datasources

# Re-import dashboard
curl -X POST http://admin:admin@localhost:3001/api/dashboards/import \
  -H "Content-Type: application/json" \
  -d @monitoring/grafana/dashboards/cord-overview.json
```

### Slack Notifications Not Working

```bash
# Test webhook
curl -X POST $SLACK_WEBHOOK_URL \
  -H 'Content-Type: application/json' \
  -d '{"text":"Test message from CORD"}'

# Check Alertmanager config
docker exec cord-alertmanager cat /etc/alertmanager/config.yml

# Check Alertmanager logs
docker logs cord-alertmanager
```

## Best Practices

### 1. Alert Fatigue Prevention

- Set appropriate thresholds (not too sensitive)
- Use `for` duration to avoid flapping
- Group related alerts
- Use inhibit rules to suppress redundant alerts

### 2. Dashboard Organization

- Start with overview dashboard
- Create role-specific dashboards (dev, ops, finance)
- Use consistent color schemes
- Add annotations for deployments

### 3. Metric Naming

- Follow Prometheus naming conventions
- Use consistent labels
- Include units in metric names (`_seconds`, `_bytes`)
- Use counters for cumulative values
- Use gauges for current values

### 4. Cost Optimization

- Set retention period appropriately (30 days default)
- Use recording rules for expensive queries
- Downsample old data
- Monitor Prometheus resource usage

### 5. Security

- Enable authentication on all services
- Use TLS for external access
- Rotate webhook URLs regularly
- Restrict network access
- Audit alert configurations

## Production Checklist

- [ ] Prometheus configured with appropriate retention
- [ ] All alert rules tested and validated
- [ ] Alertmanager connected to notification channels
- [ ] Slack channels created and configured
- [ ] PagerDuty integration tested
- [ ] Grafana dashboards imported and verified
- [ ] Authentication enabled on all services
- [ ] TLS certificates configured
- [ ] Backup strategy for Prometheus data
- [ ] Runbooks created for common alerts
- [ ] On-call rotation established
- [ ] Alert escalation policy defined

## Support

For monitoring issues:

1. Check service logs
2. Review this documentation
3. Test individual components
4. Open GitHub issue
5. Contact DevOps team

---

<div align="center">
  <p>Built with ❤️ by the CORD Team</p>
  <p>📊 Making AI Coordination Observable</p>
</div>
