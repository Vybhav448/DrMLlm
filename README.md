# DrMLlm - Unified MLOps/LLMOps Platform

DrMLlm (pronounced "Dr-ML-LM") is a self-hosted, open-source, sovereign, multi-tenant platform that unifies traditional ML and LLMs with a full MLOps/LLMOps lifecycle.

## Features

- 🔐 **Multi-Tenancy**: Complete tenant isolation for data, storage, and compute
- 🏛️ **Sovereign**: Air-gapped deployments with no forced external APIs
- 📊 **Any Data Format**: CSV, JSON, Parquet, images, audio, video, PDFs, multi-modal
- 🤖 **Traditional ML**: Full lifecycle for regression, classification, clustering, time-series, ensembles
- 🧠 **LLMs**: Support for open-source models (LLaMA, Mistral, Phi, Qwen, Gemma, etc.)
- 🚀 **Multiple Serving Backends**: vLLM, TensorRT-LLM, and generic ML servers
- 📈 **End-to-End Monitoring**: Metrics, logging, tracing, drift detection
- 🔌 **Extensible**: Plugin architecture for new model types and backends

## Architecture

See [ARCHITECTURE_PLAN.md](../ARCHITECTURE_PLAN.md) for detailed architecture documentation.

## Quick Start

### Prerequisites

- Docker and Docker Compose (for local development)
- Python 3.10+ (for backend development)
- Node.js 18+ and npm/yarn (for frontend development)
- PostgreSQL 14+ (included in Docker Compose)
- MinIO (included in Docker Compose)
- NVIDIA GPU with CUDA (for LLM serving, optional)

### Option 1: Docker Compose (Recommended for Quick Start)

1. **Clone the repository**:
```bash
git clone <repository-url>
cd drmlm
```

2. **Start all services**:
```bash
cd infra/docker-compose
docker-compose up -d
```

3. **Access the application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - MinIO Console: http://localhost:9001 (minioadmin/minioadmin)
   - Grafana: http://localhost:3001 (admin/admin)

### Option 2: Local Development Setup

1. **Backend Setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
```

2. **Frontend Setup**:
```bash
cd frontend
npm install
cp .env.example .env.local
# Edit .env.local with your configuration
```

3. **Start infrastructure services** (PostgreSQL, Redis, MinIO):
```bash
cd infra/docker-compose
docker-compose up -d postgres redis minio
```

4. **Run Backend**:
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

5. **Run Frontend**:
```bash
cd frontend
npm run dev
```

Access the application at `http://localhost:3000`

## Project Structure

```
drmlm/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core functionality (auth, tenant, config)
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   ├── serving/        # Model serving backends
│   │   └── monitoring/     # Monitoring and observability
│   ├── tests/              # Backend tests
│   └── requirements.txt
├── frontend/               # Next.js TypeScript frontend
│   ├── app/               # Next.js app directory
│   ├── components/        # React components
│   ├── lib/               # Utilities and API clients
│   └── package.json
└── infra/                 # Infrastructure as code
    ├── docker-compose/    # Local development
    ├── helm/              # Kubernetes deployment
    └── terraform/         # Cloud infrastructure (optional)
```

## Key Features Explained

### Multi-Tenancy
- **Database Isolation**: Schema-per-tenant or row-level security
- **Storage Isolation**: Bucket-per-tenant in MinIO/S3
- **Compute Isolation**: Kubernetes namespaces with resource quotas
- **API-Level Isolation**: Automatic tenant context injection

### Model Serving
- **vLLM**: High-performance LLM serving with continuous batching
- **TensorRT-LLM**: NVIDIA-optimized inference for maximum performance
- **Generic ML**: FastAPI-based serving for traditional ML models (scikit-learn, XGBoost, PyTorch, TensorFlow)

### Data Management
- Support for CSV, JSON, Parquet, images, audio, video, PDFs
- Dataset versioning with checksums
- Multi-modal data support
- DVC-like versioning system

### Monitoring & Observability
- Prometheus for metrics collection
- Grafana dashboards
- Distributed tracing (OpenTelemetry)
- Data drift detection
- Model performance monitoring

## Documentation

- [Architecture Plan](../ARCHITECTURE_PLAN.md) - Detailed architecture documentation
- [Backend API Documentation](backend/README.md) - Backend API reference
- [Frontend Documentation](frontend/README.md) - Frontend development guide
- [Deployment Guide](infra/README.md) - Kubernetes and Docker Compose deployment

## Production Deployment

For production Kubernetes deployment, see [infra/README.md](infra/README.md).

Key considerations:
- Configure proper secrets management
- Set up ingress with TLS
- Configure resource limits and quotas
- Set up backup strategies for PostgreSQL and MinIO
- Configure monitoring and alerting
- Review security settings

## Development

- **Backend**: FastAPI with SQLAlchemy, Pydantic
- **Frontend**: Next.js 14 with TypeScript, Tailwind CSS
- **Database**: PostgreSQL with Alembic migrations
- **Storage**: MinIO (S3-compatible)
- **Cache**: Redis
- **Monitoring**: Prometheus + Grafana

## Local End-to-End Seed (Credibility Run)

After starting Docker services, run the seed script to create a demo tenant,
dataset, model, evaluation metrics, and deployment record:

```powershell
cd drmlm\infra\docker-compose
docker compose up -d

cd ..\..\backend
.\drmllm\Scripts\activate
$env:SECRET_KEY="dev-secret"
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5432/drmlm"
$env:S3_ENDPOINT="localhost:9000"
$env:PYTHONPATH="$pwd"
python .\scripts\seed_e2e.py
```

This will save evaluation results in MinIO under `results/<project_id>/iris_eval.json`
and register the model and metrics in the database.

### Re-run a Clean Seed (No Duplicates)

To regenerate a clean, deduplicated demo dataset/model list, reset the volumes
and reseed from scratch:

```powershell
cd drmlm\infra\docker-compose
docker compose down -v
docker compose up -d postgres redis minio backend

cd ..\..\backend
$env:PYTHONPATH="$pwd"
docker exec -e PYTHONPATH=/app drmlm-backend alembic upgrade head
docker exec -e PYTHONPATH=/app drmlm-backend python scripts\seed_e2e.py
```

## E2E Evidence (Latest Seed Run)

Latest seed output (traditional ML pipeline, no external APIs required):

```text
Seed complete:
Tenant: 1d387fb6-68ed-4a1b-a9a6-d6b3ad86ff54
Project: aff42ab0-0109-4b93-99ca-730b4d426dfe
Datasets:
- Iris Dataset (4807d802-694e-47bf-8bf1-0e41aae0924d) v1=ed4774d2-ab8c-4d55-aef4-169d5b094485
- Wine Dataset (58631214-b7aa-4327-bd57-4708052c662d) v1=982d0707-db6c-4039-a131-7a1bd28cbf1e
Models:
- Iris Logistic Regression (383f6c7c-df8d-445b-8f89-1bade04d8478) v1=9fbec525-979c-4726-9416-7737b6308bff acc=1.0000
- Iris Random Forest (63b6de69-7171-4fff-924f-e2c9cf53358d) v1=790acccf-2259-433d-89a0-ca46a5d50530 acc=1.0000
- Wine Logistic Regression (0361d813-0e60-49ef-acff-80fa7c1e350a) v1=407e5432-7d9a-4e4e-b3c2-1b59d6751bb3 acc=0.9722
- Wine Random Forest (fbe958c0-d532-45db-b025-21dfd0d670ff) v1=f84ae5ad-3179-4f17-b730-964a1708e260 acc=1.0000
Experiments:
- Iris Experiment (223d34ad-4019-44bd-bf8d-d7f68871a304) run=828eb231-1cee-4ac4-9606-163521f223d9
- Iris RF Experiment (e95a6c8b-09c5-4192-8de2-90e5cddd963c) run=86bbdbfd-2b13-4ff3-9442-ef28b4bec186
- Wine Experiment (bf64c96f-1f57-4b25-9a8c-136c3932f1b8) run=0fb57599-5cff-4106-a307-52976e359adf
Deployments:
- Iris Logistic Regression Deployment (9c8001bc-07a8-4b82-9d7c-60e06b72bbb4)
- Iris Random Forest Deployment (78965d69-f9a8-4ff5-b9ef-19b7c38f2fd3)
- Wine Logistic Regression Deployment (d4a3bb4c-1d9b-46fa-ba1e-897e4ea4ccae)
- Wine Random Forest Deployment (46d7d5c2-6512-4cb7-a82a-3568a184a145)
```

API evidence (anonymous read enabled; `X-Tenant-ID` header required):

```text
GET /api/v1/datasets/58631214-b7aa-4327-bd57-4708052c662d/versions
[{"id":"982d0707-db6c-4039-a131-7a1bd28cbf1e","dataset_id":"58631214-b7aa-4327-bd57-4708052c662d","version":"v1","size_bytes":12261,"row_count":178,"checksum":"cd80158fad3d1e203d61dae42242620b02dd5f918e637b5f08381e39e7cf5204","commit_message":"Initial wine dataset"}]

GET /api/v1/models/0361d813-0e60-49ef-acff-80fa7c1e350a/versions
[{"id":"407e5432-7d9a-4e4e-b3c2-1b59d6751bb3","model_id":"0361d813-0e60-49ef-acff-80fa7c1e350a","version":"v1","stage":"development","storage_path":"models/0361d813-0e60-49ef-acff-80fa7c1e350a/v1/wine_lr_model.joblib","checksum":"db7df63f941159d5f5f95f11d93f79eb7a5f0b14ce32f20f27ab1883bad6d488","dataset_version_id":"982d0707-db6c-4039-a131-7a1bd28cbf1e","training_job_id":null}]

GET /api/v1/experiments/e95a6c8b-09c5-4192-8de2-90e5cddd963c/runs
[{"id":"86bbdbfd-2b13-4ff3-9442-ef28b4bec186","run_number":1,"status":"completed","name":null}]

GET /api/v1/experiments/runs/86bbdbfd-2b13-4ff3-9442-ef28b4bec186/metrics
[{"id":"e99bc2ae-0dc2-49af-acfd-d738cdb6dab8","name":"accuracy","value":1.0,"step":null}]
```

## UI Snapshot

Seeded dashboard (auto-selected `demo` tenant with real API data, clean dataset/model lists):

![DrMLlm Dashboard](frontend/public/ui-dashboard-seeded.png)

## Contributing

Contributions are welcome! Please see the contributing guidelines for:
- Code style and formatting
- Testing requirements
- Pull request process
- Issue reporting

## License

This project is open-source. See LICENSE file for details.

## Support

For issues, questions, or contributions, please open an issue on GitHub.
