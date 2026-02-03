"""Main FastAPI application"""
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
import logging
import time

from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from app.core.config import settings
from app.core.tenant import set_tenant_context, get_tenant_id
from app.api.routes import tenants, datasets, models, training, serve, auth, experiments
from app.monitoring.metrics import record_request, metrics_response

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Unified MLOps/LLMOps Platform",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
FastAPIInstrumentor.instrument_app(app)


@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    """Middleware to extract and set tenant context"""
    start_time = time.perf_counter()
    try:
        tenant_id = get_tenant_id(request)
        set_tenant_context(tenant_id)
        request.state.tenant_id = tenant_id
    except Exception as e:
        logger.warning(f"Could not extract tenant ID: {e}")
        tenant_id = "unknown"
    
    response = await call_next(request)
    elapsed = time.perf_counter() - start_time
    record_request(tenant_id, request.url.path, request.method, str(response.status_code), elapsed)
    return response


# Include routers
app.include_router(tenants.router, prefix=settings.API_V1_STR)
app.include_router(datasets.router, prefix=settings.API_V1_STR)
app.include_router(models.router, prefix=settings.API_V1_STR)
app.include_router(training.router, prefix=settings.API_V1_STR)
app.include_router(serve.router, prefix=settings.API_V1_STR)
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(experiments.router, prefix=settings.API_V1_STR)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/metrics")
def metrics():
    """Prometheus metrics endpoint"""
    data, content_type = metrics_response()
    return Response(content=data, media_type=content_type)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
