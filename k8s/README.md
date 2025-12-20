# CORD Kubernetes Deployment

<div align="center">
  <h3>☸️ Production-Ready Kubernetes Manifests for CORD</h3>
  <p>Deploy the complete CORD platform on any Kubernetes cluster</p>
</div>

## Overview

This directory contains comprehensive Kubernetes manifests for deploying the CORD platform in production. The deployment includes:

- **CORD Runtime** - Core orchestration engine with auto-scaling
- **PostgreSQL** - Persistent state storage
- **Redis** - Caching and message queue
- **Temporal** - Durable workflow execution
- **Prometheus** - Metrics collection
- **Grafana** - Visualization and dashboards
- **Jaeger** - Distributed tracing
- **Web Applications** - Visualizer, Playground, Marketplace
- **Nginx** - Reverse proxy and load balancer

## Architecture

```
┌──────────────────────────────────────────────────┐
│                  Internet / Users                      │
└──────────────────────┬───────────────────────────┘
                       │
                       │ LoadBalancer
                       │
         ┌─────────────┼─────────────┐
         │   Nginx Ingress (2 replicas)   │
         └─────────────┬─────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
   ┌────┼────┐   ┌────┼────┐   ┌────┼────┐
   │ Runtime │   │ Web Apps │   │ Monitor │
   │ (3-10)  │   │ (2 each) │   │  Stack  │
   └────┬────┘   └──────────┘   └──────────┘
        │
        │ Connects to
        │
   ┌────┼────────────────────────────────┐
   │    │                                │
┌──┼──┐ ┌┼──┐ ┌────────┐ ┌────────┼────┐
│ PG │ │ R │ │Temporal│ │ Jaeger │     │
│ SQL│ │edis │Workflow│ │ Tracing│     │
└────┘ └───┘ └────────┘ └─────────────┘
```

## Quick Start

### Prerequisites

1. **Kubernetes Cluster** (v1.24+)
   - Minikube (local development)
   - GKE, EKS, AKS (cloud)
   - Self-hosted cluster

2. **kubectl** configured and connected

3. **Storage Class** available (for PersistentVolumes)

4. **Docker Images** built and pushed:
   ```bash
   cd /path/to/cord-project
   
   # Build images
   docker build -t cord/runtime:latest -f deployment/Dockerfile.runtime .
   docker build -t cord/visualizer:latest -f deployment/Dockerfile.visualizer ./visualizer
   docker build -t cord/playground:latest -f deployment/Dockerfile.playground ./playground
   docker build -t cord/marketplace:latest -f deployment/Dockerfile.marketplace ./marketplace
   
   # Push to registry (replace with your registry)
   docker tag cord/runtime:latest your-registry/cord/runtime:latest
   docker push your-registry/cord/runtime:latest
   # ... repeat for other images
   ```

### Deployment Steps

#### 1. Create Namespace

```bash
kubectl apply -f namespace.yaml
```

#### 2. Configure Secrets

**IMPORTANT:** Edit `secrets.yaml` with your actual credentials:

```bash
# Generate strong passwords
openssl rand -base64 32  # For POSTGRES_PASSWORD
openssl rand -base64 32  # For REDIS_PASSWORD
openssl rand -base64 64  # For JWT_SECRET

# Edit secrets.yaml
vim secrets.yaml

# Apply
kubectl apply -f secrets.yaml
```

#### 3. Apply Configuration

```bash
kubectl apply -f configmap.yaml
```

#### 4. Deploy Infrastructure

```bash
# Database
kubectl apply -f postgres.yaml

# Cache
kubectl apply -f redis.yaml

# Workflow Engine
kubectl apply -f temporal.yaml

# Wait for infrastructure to be ready
kubectl wait --for=condition=ready pod -l app=postgres -n cord-system --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis -n cord-system --timeout=300s
kubectl wait --for=condition=ready pod -l app=temporal -n cord-system --timeout=300s
```

#### 5. Deploy CORD Runtime

```bash
kubectl apply -f cord-runtime.yaml

# Wait for runtime to be ready
kubectl wait --for=condition=ready pod -l app=cord-runtime -n cord-system --timeout=300s
```

#### 6. Deploy Web Applications

```bash
kubectl apply -f web-apps.yaml
```

#### 7. Deploy Monitoring Stack

```bash
kubectl apply -f monitoring.yaml
```

#### 8. Deploy Ingress

```bash
kubectl apply -f ingress.yaml
```

#### 9. Verify Deployment

```bash
# Check all pods
kubectl get pods -n cord-system

# Check services
kubectl get svc -n cord-system

# Check ingress
kubectl get ingress -n cord-system

# View logs
kubectl logs -f deployment/cord-runtime -n cord-system
```

### One-Command Deployment

```bash
# Deploy everything
kubectl apply -f .

# Or in order
for file in namespace.yaml secrets.yaml configmap.yaml postgres.yaml redis.yaml temporal.yaml cord-runtime.yaml web-apps.yaml monitoring.yaml ingress.yaml; do
  kubectl apply -f $file
  sleep 5
done
```

## Accessing Services

### Get LoadBalancer IP

```bash
kubectl get svc nginx-ingress-service -n cord-system
```

### Access URLs

Once deployed, access services at:

- **API**: `http://<EXTERNAL-IP>/api`
- **Dashboard**: `http://<EXTERNAL-IP>/dashboard`
- **Visualizer**: `http://<EXTERNAL-IP>/visualizer`
- **Playground**: `http://<EXTERNAL-IP>/playground`
- **Marketplace**: `http://<EXTERNAL-IP>/marketplace`
- **Grafana**: `http://<EXTERNAL-IP>/grafana` (admin/admin)
- **Jaeger**: `http://<EXTERNAL-IP>/jaeger`
- **Temporal UI**: Port-forward: `kubectl port-forward svc/temporal-ui-service 8088:8080 -n cord-system`

### Port Forwarding (for testing)

```bash
# API
kubectl port-forward svc/cord-runtime-service 8000:8000 -n cord-system

# Dashboard
kubectl port-forward svc/cord-runtime-service 8080:8080 -n cord-system

# Grafana
kubectl port-forward svc/grafana-service 3000:3000 -n cord-system

# Prometheus
kubectl port-forward svc/prometheus-service 9090:9090 -n cord-system
```

## Configuration

### Environment Variables

Edit `configmap.yaml` to change:
- Database connection settings
- Redis configuration
- Temporal settings
- Feature flags
- Logging levels

### Secrets Management

**Production Best Practices:**

1. **Use External Secrets Operator**:
   ```bash
   helm repo add external-secrets https://charts.external-secrets.io
   helm install external-secrets external-secrets/external-secrets -n external-secrets-system --create-namespace
   ```

2. **Integrate with Cloud Secret Managers**:
   - AWS Secrets Manager
   - Google Secret Manager
   - Azure Key Vault
   - HashiCorp Vault

3. **Never commit secrets to Git**

### Resource Limits

Adjust resource requests/limits in each manifest:

```yaml
resources:
  requests:
    memory: "512Mi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "2000m"
```

### Auto-Scaling

CORD Runtime includes HorizontalPodAutoscaler:

```yaml
minReplicas: 3
maxReplicas: 10
targetCPUUtilizationPercentage: 70
```

Adjust in `cord-runtime.yaml`.

## Monitoring

### Prometheus Metrics

Access Prometheus:
```bash
kubectl port-forward svc/prometheus-service 9090:9090 -n cord-system
```

Open: `http://localhost:9090`

### Grafana Dashboards

Access Grafana:
```bash
kubectl port-forward svc/grafana-service 3000:3000 -n cord-system
```

Open: `http://localhost:3000` (admin/admin)

**Pre-configured Datasources:**
- Prometheus (metrics)
- Jaeger (traces)

### Distributed Tracing

Access Jaeger UI:
```bash
kubectl port-forward svc/jaeger-query 16686:16686 -n cord-system
```

Open: `http://localhost:16686`

### Logs

```bash
# View runtime logs
kubectl logs -f deployment/cord-runtime -n cord-system

# View all logs
kubectl logs -f -l app=cord-runtime -n cord-system --all-containers=true

# Stream logs from all pods
kubectl logs -f --selector="app in (cord-runtime,postgres,redis)" -n cord-system
```

## Scaling

### Manual Scaling

```bash
# Scale runtime
kubectl scale deployment cord-runtime --replicas=5 -n cord-system

# Scale web apps
kubectl scale deployment visualizer --replicas=3 -n cord-system
```

### Auto-Scaling

HPA is configured for CORD Runtime. To enable for other services:

```bash
kubectl autoscale deployment visualizer --cpu-percent=70 --min=2 --max=5 -n cord-system
```

### Cluster Auto-Scaling

Enable on cloud providers:

**GKE:**
```bash
gcloud container clusters update cord-cluster --enable-autoscaling --min-nodes=3 --max-nodes=10
```

**EKS:**
```bash
eksctl scale nodegroup --cluster=cord-cluster --name=ng-1 --nodes-min=3 --nodes-max=10
```

## High Availability

### Database HA

For production, use managed databases:
- **GCP**: Cloud SQL for PostgreSQL
- **AWS**: RDS for PostgreSQL
- **Azure**: Azure Database for PostgreSQL

Or deploy PostgreSQL with replication:
```bash
helm install postgres bitnami/postgresql-ha -n cord-system
```

### Redis HA

Deploy Redis Sentinel:
```bash
helm install redis bitnami/redis -n cord-system --set sentinel.enabled=true
```

### Multi-Region Deployment

1. Deploy to multiple regions
2. Use global load balancer
3. Configure cross-region replication
4. Implement geo-routing

## Backup & Recovery

### Database Backups

```bash
# Manual backup
kubectl exec -it postgres-0 -n cord-system -- pg_dump -U cord_user cord_db > backup.sql

# Restore
kubectl exec -i postgres-0 -n cord-system -- psql -U cord_user cord_db < backup.sql
```

### Automated Backups

Use CronJob:

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: postgres-backup
  namespace: cord-system
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: backup
            image: postgres:15-alpine
            command:
            - /bin/sh
            - -c
            - pg_dump -h postgres-service -U cord_user cord_db | gzip > /backup/backup-$(date +%Y%m%d).sql.gz
            volumeMounts:
            - name: backup-storage
              mountPath: /backup
          restartPolicy: OnFailure
          volumes:
          - name: backup-storage
            persistentVolumeClaim:
              claimName: backup-pvc
```

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods -n cord-system

# Describe pod
kubectl describe pod <pod-name> -n cord-system

# Check events
kubectl get events -n cord-system --sort-by='.lastTimestamp'
```

### Database Connection Issues

```bash
# Test connection
kubectl run -it --rm debug --image=postgres:15-alpine --restart=Never -n cord-system -- psql -h postgres-service -U cord_user -d cord_db

# Check database logs
kubectl logs -f statefulset/postgres -n cord-system
```

### High Memory Usage

```bash
# Check resource usage
kubectl top pods -n cord-system
kubectl top nodes

# Adjust limits in manifests
```

### Network Issues

```bash
# Test service connectivity
kubectl run -it --rm debug --image=busybox --restart=Never -n cord-system -- wget -O- http://cord-runtime-service:8000/health

# Check network policies
kubectl get networkpolicies -n cord-system
```

## Security

### Network Policies

Create `network-policy.yaml`:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: cord-runtime-policy
  namespace: cord-system
spec:
  podSelector:
    matchLabels:
      app: cord-runtime
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: nginx-ingress
    ports:
    - protocol: TCP
      port: 8000
  egress:
  - to:
    - podSelector:
        matchLabels:
          app: postgres
    ports:
    - protocol: TCP
      port: 5432
```

### Pod Security Standards

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: cord-system
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
```

### RBAC

Minimal permissions are configured. Review and adjust as needed.

### TLS/SSL

Install cert-manager:

```bash
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml
```

Create ClusterIssuer:

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: your-email@example.com
    privateKeySecretRef:
      name: letsencrypt-prod
    solvers:
    - http01:
        ingress:
          class: nginx
```

## Upgrading

### Rolling Updates

```bash
# Update image
kubectl set image deployment/cord-runtime cord-runtime=cord/runtime:v2.0.0 -n cord-system

# Check rollout status
kubectl rollout status deployment/cord-runtime -n cord-system

# Rollback if needed
kubectl rollout undo deployment/cord-runtime -n cord-system
```

### Blue-Green Deployment

1. Deploy new version with different label
2. Test thoroughly
3. Switch service selector
4. Remove old deployment

## Cost Optimization

### Resource Right-Sizing

```bash
# Analyze resource usage
kubectl top pods -n cord-system

# Adjust requests/limits based on actual usage
```

### Spot Instances

Use spot/preemptible instances for non-critical workloads:

```yaml
spec:
  template:
    spec:
      nodeSelector:
        cloud.google.com/gke-preemptible: "true"
      tolerations:
      - key: cloud.google.com/gke-preemptible
        operator: Equal
        value: "true"
        effect: NoSchedule
```

### Auto-Shutdown

For dev/staging environments:

```bash
# Scale down at night
kubectl scale deployment --all --replicas=0 -n cord-system

# Scale up in morning
kubectl scale deployment --all --replicas=2 -n cord-system
```

## Production Checklist

- [ ] Secrets stored in external secret manager
- [ ] TLS/SSL certificates configured
- [ ] Resource limits set appropriately
- [ ] Auto-scaling configured
- [ ] Monitoring and alerting set up
- [ ] Backup strategy implemented
- [ ] Disaster recovery plan documented
- [ ] Network policies applied
- [ ] RBAC configured with least privilege
- [ ] Logging aggregation configured
- [ ] Health checks configured
- [ ] Multi-region deployment (if required)
- [ ] Load testing completed
- [ ] Security scanning performed
- [ ] Documentation updated

## Support

For issues:
- GitHub Issues: [Report a bug](https://github.com/yourusername/cord/issues)
- Documentation: [Read the docs](https://cord-lang.org/docs)
- Community: [Join Discord](https://discord.gg/cord)

---

<div align="center">
  <p>Built with ❤️ by the CORD Team</p>
  <p>☸️ Production-Ready Multi-Agent AI Platform</p>
</div>
