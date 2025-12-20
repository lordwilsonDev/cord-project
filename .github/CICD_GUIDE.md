# CI/CD Pipeline Guide for CORD

<div align="center">
  <h2>🚀 Automated Build, Test, and Deployment</h2>
  <p>Complete guide to CORD's continuous integration and deployment pipelines</p>
</div>

## Overview

CORD uses GitHub Actions for automated CI/CD with four main workflows:

1. **CI Pipeline** (`ci.yml`) - Continuous Integration
2. **CD Pipeline** (`cd.yml`) - Continuous Deployment
3. **Release Pipeline** (`release.yml`) - Version Management
4. **Performance Pipeline** (`performance.yml`) - Performance Testing

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Code Push / PR                          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   CI Pipeline (ci.yml)                      │
├─────────────────────────────────────────────────────────────┤
│  1. Lint & Format Check (Black, Flake8, Pylint, MyPy)     │
│  2. Unit Tests (Python 3.9-3.12)                           │
│  3. Integration Tests (with Postgres, Redis)               │
│  4. Security Scan (Safety, Bandit)                         │
│  5. Build Docker Images                                     │
│  6. Web Apps Tests (Visualizer, Playground, Marketplace)   │
│  7. Documentation Build                                     │
└────────────────────┬────────────────────────────────────────┘
                     │ (on main branch)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   CD Pipeline (cd.yml)                      │
├─────────────────────────────────────────────────────────────┤
│  1. Build & Push Docker Images to Registry                 │
│  2. Deploy to Staging Environment                           │
│  3. Run Smoke Tests                                         │
│  4. Deploy to Production (on tag)                           │
│  5. Publish to PyPI (on tag)                                │
│  6. Create GitHub Release                                   │
└─────────────────────────────────────────────────────────────┘
```

## 1. CI Pipeline (`ci.yml`)

### Triggers
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop`

### Jobs

#### Job 1: Lint & Format
```yaml
Runs: Black, Flake8, Pylint, MyPy
Purpose: Ensure code quality and type safety
Duration: ~2 minutes
```

**Configuration:**
- Black: `--max-line-length=100`
- Flake8: Ignores `E203,W503`
- Pylint: Disables `C0111,R0903`
- MyPy: `--ignore-missing-imports`

#### Job 2: Unit Tests
```yaml
Matrix: Python 3.9, 3.10, 3.11, 3.12
Coverage: Codecov integration
Duration: ~5 minutes per version
```

**Commands:**
```bash
pytest tests/ -v --cov=cord --cov-report=xml
```

#### Job 3: Integration Tests
```yaml
Services: PostgreSQL 15, Redis 7
Tests: Database, cache, and API integration
Duration: ~3 minutes
```

#### Job 4: Security Scan
```yaml
Tools: Safety (dependencies), Bandit (code)
Output: JSON reports
Duration: ~2 minutes
```

#### Job 5: Build Docker Images
```yaml
Images: cord-runtime
Cache: GitHub Actions cache
Duration: ~5 minutes
```

#### Job 6: Web Apps Tests
```yaml
Apps: Visualizer, Playground, Marketplace
Tests: Lint, test, build
Duration: ~3 minutes per app
```

#### Job 7: Documentation Build
```yaml
Tool: MkDocs with Material theme
Validation: --strict mode
Duration: ~1 minute
```

### Total CI Duration
**~15-20 minutes** (with parallel execution)

## 2. CD Pipeline (`cd.yml`)

### Triggers
- Push to `main` branch → Deploy to Staging
- Push tag `v*.*.*` → Deploy to Production
- Manual workflow dispatch

### Jobs

#### Job 1: Build & Push Images
```yaml
Registry: GitHub Container Registry (ghcr.io)
Images: runtime, visualizer, playground, marketplace
Tags: branch, semver, sha
Duration: ~10 minutes
```

**Image Naming:**
```
ghcr.io/your-org/cord-runtime:main
ghcr.io/your-org/cord-runtime:v1.2.3
ghcr.io/your-org/cord-runtime:main-abc1234
```

#### Job 2: Deploy to Staging
```yaml
Environment: staging.cord-lang.org
Strategy: Rolling update
Health Checks: Automatic
Duration: ~5 minutes
```

**Deployment Commands:**
```bash
kubectl set image deployment/cord-runtime \
  cord-runtime=ghcr.io/org/cord-runtime:$SHA
kubectl rollout status deployment/cord-runtime --timeout=5m
```

#### Job 3: Deploy to Production
```yaml
Environment: cord-lang.org
Strategy: Blue-Green deployment
Backup: Automatic database backup
Duration: ~10 minutes
```

**Blue-Green Process:**
1. Deploy to green environment
2. Run health checks
3. Switch traffic to green
4. Verify production
5. Scale down blue

#### Job 4: Publish to PyPI
```yaml
Trigger: On version tags only
Package: cord-lang
Duration: ~2 minutes
```

#### Job 5: Create GitHub Release
```yaml
Trigger: On version tags only
Content: Changelog, artifacts
Duration: ~1 minute
```

### Total CD Duration
**~30 minutes** (staging + production)

## 3. Release Pipeline (`release.yml`)

### Triggers
- Manual workflow dispatch with version input

### Process

#### Step 1: Prepare Release
```yaml
Actions:
  - Calculate version number
  - Update version in files (setup.py, __init__.py, package.json)
  - Generate changelog from git commits
  - Commit and push changes
  - Create git tag
Duration: ~2 minutes
```

**Version Calculation:**
```bash
# Manual: Use provided version
VERSION=1.2.3

# Auto: Increment based on type
major: 1.0.0 → 2.0.0
minor: 1.2.0 → 1.3.0
patch: 1.2.3 → 1.2.4
```

#### Step 2: Run Full Test Suite
```yaml
Action: Calls ci.yml workflow
Duration: ~15-20 minutes
```

#### Step 3: Build Release Artifacts
```yaml
Artifacts:
  - Python wheel and sdist
  - Web app builds (tar.gz)
  - Checksums (SHA256)
Duration: ~5 minutes
```

#### Step 4: Deploy Release
```yaml
Action: Calls cd.yml workflow
Environment: Production
Duration: ~30 minutes
```

### Total Release Duration
**~50-60 minutes**

## 4. Performance Pipeline (`performance.yml`)

### Triggers
- Daily at 2 AM UTC (cron)
- Manual workflow dispatch

### Jobs

#### Job 1: Load Testing
```yaml
Tool: Locust
Users: 100 concurrent
Duration: 5 minutes
Metrics: RPS, response time, error rate
```

**Test Scenarios:**
- Compile swarm (60% of requests)
- Validate swarm (30%)
- Get metrics (5%)
- Health check (5%)

#### Job 2: Benchmark Tests
```yaml
Tool: pytest-benchmark
Tests: Parser, validator, compiler
Thresholds: Defined per test
```

**Thresholds:**
```python
test_parse_agent: < 0.01s
test_validate_swarm: < 0.05s
test_compile_large_swarm: < 0.5s
```

#### Job 3: Memory Profiling
```yaml
Tool: memory-profiler
Threshold: < 500MB peak
Output: Line-by-line memory usage
```

#### Job 4: Database Performance
```yaml
Tests: Insert, query, update performance
Thresholds:
  - Insert 1000 records: < 5s
  - 100 queries: < 1s
```

### Total Performance Duration
**~15 minutes**

## Setup Instructions

### 1. Required Secrets

Add these secrets to your GitHub repository:

```bash
# Kubernetes
KUBE_CONFIG_STAGING      # Base64-encoded kubeconfig for staging
KUBE_CONFIG_PRODUCTION   # Base64-encoded kubeconfig for production

# PyPI
PYPI_API_TOKEN          # PyPI API token for publishing

# Notifications
SLACK_WEBHOOK           # Slack webhook URL for notifications

# Container Registry (optional, uses GITHUB_TOKEN by default)
GHCR_TOKEN              # GitHub Container Registry token
```

### 2. Encode Kubeconfig

```bash
# Staging
cat ~/.kube/config-staging | base64 | pbcopy
# Paste into KUBE_CONFIG_STAGING secret

# Production
cat ~/.kube/config-production | base64 | pbcopy
# Paste into KUBE_CONFIG_PRODUCTION secret
```

### 3. Enable GitHub Actions

1. Go to repository Settings → Actions → General
2. Enable "Allow all actions and reusable workflows"
3. Set workflow permissions to "Read and write permissions"

### 4. Configure Environments

1. Go to Settings → Environments
2. Create `staging` environment:
   - No protection rules
   - URL: `https://staging.cord-lang.org`
3. Create `production` environment:
   - Required reviewers: Add team members
   - Wait timer: 5 minutes
   - URL: `https://cord-lang.org`

## Usage

### Running CI on Pull Request

```bash
# CI runs automatically on PR creation
git checkout -b feature/my-feature
git push origin feature/my-feature
# Create PR on GitHub
```

### Deploying to Staging

```bash
# Merge to main triggers staging deployment
git checkout main
git merge feature/my-feature
git push origin main
```

### Creating a Release

**Option 1: Manual Workflow**
1. Go to Actions → Release Pipeline
2. Click "Run workflow"
3. Enter version (e.g., `1.2.3`)
4. Select release type (major/minor/patch)
5. Click "Run workflow"

**Option 2: Git Tag**
```bash
git tag -a v1.2.3 -m "Release v1.2.3"
git push origin v1.2.3
# CD pipeline automatically deploys to production
```

### Running Performance Tests

```bash
# Manual trigger
# Go to Actions → Performance Testing → Run workflow

# Or wait for daily scheduled run at 2 AM UTC
```

## Monitoring

### GitHub Actions Dashboard

```
https://github.com/your-org/cord/actions
```

### Workflow Status Badges

Add to README.md:

```markdown
![CI](https://github.com/your-org/cord/workflows/CI%20Pipeline/badge.svg)
![CD](https://github.com/your-org/cord/workflows/CD%20Pipeline/badge.svg)
![Performance](https://github.com/your-org/cord/workflows/Performance%20Testing/badge.svg)
```

### Notifications

**Slack Integration:**
- Deployment notifications
- Test failures
- Performance regressions

**Email Notifications:**
- Configure in GitHub Settings → Notifications

## Troubleshooting

### CI Failures

#### Lint Errors
```bash
# Run locally before pushing
black cord/ tests/
flake8 cord/ tests/
pylint cord/
mypy cord/
```

#### Test Failures
```bash
# Run tests locally
pytest tests/ -v

# With coverage
pytest tests/ --cov=cord

# Specific test
pytest tests/test_parser.py::test_parse_agent -v
```

#### Docker Build Failures
```bash
# Test build locally
docker build -f deployment/Dockerfile.runtime -t cord-runtime:test .

# Check logs
docker logs <container-id>
```

### CD Failures

#### Deployment Timeout
```bash
# Check pod status
kubectl get pods -n cord-staging
kubectl describe pod <pod-name> -n cord-staging
kubectl logs <pod-name> -n cord-staging

# Check rollout status
kubectl rollout status deployment/cord-runtime -n cord-staging
```

#### Health Check Failures
```bash
# Test health endpoint
curl https://staging.cord-lang.org/api/health

# Check service
kubectl get svc -n cord-staging
kubectl describe svc cord-runtime -n cord-staging
```

#### Image Pull Errors
```bash
# Verify image exists
docker pull ghcr.io/your-org/cord-runtime:main

# Check registry authentication
kubectl get secret regcred -n cord-staging -o yaml
```

### Performance Issues

#### Load Test Failures
```bash
# Run locally
locust -f locustfile.py --host=http://localhost:8000

# Check metrics
curl http://localhost:8000/api/metrics
```

#### Memory Leaks
```bash
# Profile locally
python -m memory_profiler script.py

# Monitor in production
kubectl top pods -n cord-production
```

## Best Practices

### 1. Branch Strategy

```
main (production)
  ├── develop (staging)
  │   ├── feature/new-feature
  │   ├── bugfix/fix-issue
  │   └── hotfix/critical-fix
```

### 2. Commit Messages

```bash
# Format: <type>(<scope>): <subject>
feat(parser): add support for nested protocols
fix(runtime): resolve memory leak in state manager
docs(readme): update installation instructions
test(validator): add tests for cycle detection
```

### 3. Version Numbering

```
MAJOR.MINOR.PATCH

MAJOR: Breaking changes
MINOR: New features (backward compatible)
PATCH: Bug fixes
```

### 4. Testing Strategy

```
Unit Tests: Fast, isolated, 80%+ coverage
Integration Tests: Database, API, services
E2E Tests: Full user workflows
Performance Tests: Load, benchmark, memory
```

### 5. Deployment Strategy

```
Staging: Rolling updates, fast iteration
Production: Blue-green, zero downtime
Rollback: Automatic on health check failure
```

## Advanced Configuration

### Custom Runners

For faster builds, use self-hosted runners:

```yaml
runs-on: [self-hosted, linux, x64]
```

### Matrix Builds

Test multiple configurations:

```yaml
strategy:
  matrix:
    python-version: [3.9, 3.10, 3.11, 3.12]
    os: [ubuntu-latest, macos-latest, windows-latest]
```

### Caching

Speed up builds with caching:

```yaml
- uses: actions/cache@v3
  with:
    path: ~/.cache/pip
    key: ${{ runner.os }}-pip-${{ hashFiles('requirements.txt') }}
```

### Conditional Jobs

Run jobs based on conditions:

```yaml
if: github.ref == 'refs/heads/main' && github.event_name == 'push'
```

## Cost Optimization

### GitHub Actions Minutes

```
Free tier: 2,000 minutes/month
Pro: 3,000 minutes/month
Team: 10,000 minutes/month
```

### Optimization Tips

1. **Use caching** - Reduce dependency installation time
2. **Parallel jobs** - Run independent jobs concurrently
3. **Conditional execution** - Skip unnecessary jobs
4. **Self-hosted runners** - Unlimited minutes
5. **Optimize Docker builds** - Multi-stage builds, layer caching

## Security

### Secret Management

- Never commit secrets to repository
- Use GitHub Secrets for sensitive data
- Rotate secrets regularly
- Use External Secrets Operator for Kubernetes

### RBAC

```yaml
permissions:
  contents: read
  packages: write
  deployments: write
```

### Dependency Scanning

- Safety: Python dependencies
- Bandit: Security linting
- Dependabot: Automated updates

## Support

For issues with CI/CD:

1. Check workflow logs in GitHub Actions
2. Review this guide
3. Open an issue on GitHub
4. Contact DevOps team

---

<div align="center">
  <p>Built with ❤️ by the CORD Team</p>
  <p>🚀 Automating Excellence in AI Coordination</p>
</div>
