# DrMLlm Infrastructure

Infrastructure as code for deploying DrMLlm.

## Docker Compose (Local Development)

For local development, use Docker Compose:

```bash
cd infra/docker-compose
docker-compose up -d
```

This will start:
- PostgreSQL (port 5432)
- Redis (port 6379)
- MinIO (ports 9000, 9001)
- Backend API (port 8000)
- Frontend (port 3000)
- Prometheus (port 9090)
- Grafana (port 3001)

Access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MinIO Console: http://localhost:9001
- Grafana: http://localhost:3001 (admin/admin)
- Prometheus: http://localhost:9090

## Kubernetes Deployment (Helm)

For production Kubernetes deployment:

### Prerequisites

- Kubernetes cluster (1.24+)
- Helm 3.x
- kubectl configured

### Install

```bash
cd infra/helm/drmlm
helm install drmlm . -f values.yaml
```

### Upgrade

```bash
helm upgrade drmlm . -f values.yaml
```

### Uninstall

```bash
helm uninstall drmlm
```

### Customize

Edit `values.yaml` to customize:
- Resource limits
- Replica counts
- Environment variables
- Storage sizes
- Ingress configuration

## Air-Gapped Deployment

For air-gapped environments:

1. Build images locally
2. Push to local registry
3. Update image repositories in `values.yaml`
4. Set `AIR_GAPPED_MODE=true` in backend environment
5. Disable external API calls in configuration

## Monitoring

Prometheus and Grafana are included for monitoring:
- Metrics collection from backend
- Pre-built dashboards
- Alerting rules (configure as needed)

## Storage

- PostgreSQL: Persistent volumes for database
- MinIO: Persistent volumes for object storage
- Redis: Persistent volumes for cache

Configure storage classes and sizes in `values.yaml`.
