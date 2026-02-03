"""Application configuration"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "DrMLlm"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALLOW_ANON_READ: bool = False
    PROVIDER_KEYS_SECRET: str | None = None
    
    # Database
    DATABASE_URL: str
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Object Storage (MinIO/S3)
    S3_ENDPOINT: str = "localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET_PREFIX: str = "drmlm"
    S3_USE_SSL: bool = False
    S3_REGION: str = "us-east-1"
    
    # Multi-tenancy
    DEFAULT_TENANT_SCHEMA: str = "public"
    TENANT_ISOLATION_MODE: str = "rls"  # rls, schema, bucket, namespace
    
    # Model Serving
    VLLM_HOST: str = "localhost"
    VLLM_PORT: int = 8000
    TENSORRT_LLM_HOST: str = "localhost"
    TENSORRT_LLM_PORT: int = 8001
    GENERIC_ML_PORT: int = 8002
    
    # Monitoring
    PROMETHEUS_PORT: int = 9090
    ENABLE_TRACING: bool = True
    TRACING_ENDPOINT: Optional[str] = None
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # Air-gapped mode
    AIR_GAPPED_MODE: bool = False
    EXTERNAL_API_ALLOWED: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
