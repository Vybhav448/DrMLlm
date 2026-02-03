# DrMLlm Backend

FastAPI-based backend for the DrMLlm platform.

## Setup

1. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Initialize database**:
```bash
# Run migrations (when Alembic is set up)
alembic upgrade head

# Or create tables directly
python -c "from app.core.database import init_db; init_db()"
```

5. **Run the server**:
```bash
uvicorn app.main:app --reload --port 8000
```

## API Documentation

Once the server is running, access:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── api/              # API routes
│   ├── core/             # Core functionality (config, database, security)
│   ├── models/           # SQLAlchemy models
│   ├── services/         # Business logic
│   ├── serving/          # Model serving backends
│   └── monitoring/       # Monitoring and observability
├── tests/                # Tests
└── requirements.txt      # Python dependencies
```

## Development

- **Code formatting**: `black app/`
- **Linting**: `ruff check app/`
- **Type checking**: `mypy app/`
- **Tests**: `pytest`

## Seed an End-to-End Demo

Start infrastructure (Postgres/Redis/MinIO), then run:

```powershell
$env:SECRET_KEY="dev-secret"
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5432/drmlm"
$env:S3_ENDPOINT="localhost:9000"
$env:PYTHONPATH="$pwd"
python .\scripts\seed_e2e.py
```
