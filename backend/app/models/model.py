"""Model registry and deployment models"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum as SQLEnum, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
import enum

from app.core.database import Base


class ModelType(str, enum.Enum):
    """Model types"""
    LLM = "llm"
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    CLUSTERING = "clustering"
    TIME_SERIES = "time_series"
    MULTIMODAL = "multimodal"
    OTHER = "other"


class ModelFramework(str, enum.Enum):
    """Model frameworks"""
    PYTORCH = "pytorch"
    TENSORFLOW = "tensorflow"
    SKLEARN = "sklearn"
    XGBOOST = "xgboost"
    LIGHTGBM = "lightgbm"
    ONNX = "onnx"
    TRANSFORMERS = "transformers"
    OTHER = "other"


class ServingBackend(str, enum.Enum):
    """Serving backends"""
    VLLM = "vllm"
    TENSORRT_LLM = "tensorrt_llm"
    GENERIC_ML = "generic_ml"
    TRITON = "triton"


class DeploymentStatus(str, enum.Enum):
    """Deployment status"""
    PENDING = "pending"
    DEPLOYING = "deploying"
    RUNNING = "running"
    STOPPED = "stopped"
    FAILED = "failed"
    SCALING = "scaling"


class Model(Base):
    """Model registry model"""
    __tablename__ = "models"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=True, index=True)
    
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    model_type = Column(
        SQLEnum(ModelType, values_callable=lambda enum_cls: [e.value for e in enum_cls]),
        nullable=False,
    )
    framework = Column(
        SQLEnum(ModelFramework, values_callable=lambda enum_cls: [e.value for e in enum_cls]),
        nullable=False,
    )
    
    # Model metadata
    base_model = Column(String(255), nullable=True)  # For fine-tuned models
    architecture = Column(String(255), nullable=True)
    parameters = Column(Integer, nullable=True)  # Number of parameters
    tags = Column(JSONB, default=list)
    meta = Column("metadata", JSONB, default=dict)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="models")
    versions = relationship("ModelVersion", back_populates="model", cascade="all, delete-orphan")
    deployments = relationship("ModelDeployment", back_populates="model", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Model(id={self.id}, name={self.name}, type={self.model_type})>"


class ModelVersion(Base):
    """Model version model"""
    __tablename__ = "model_versions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    model_id = Column(UUID(as_uuid=True), ForeignKey("models.id"), nullable=False, index=True)
    
    version = Column(String(50), nullable=False)  # e.g., "v1.0.0", "latest"
    storage_path = Column(String(1000), nullable=False)  # S3/MinIO path
    
    # Version metadata
    checksum = Column(String(255), nullable=True)
    size_bytes = Column(Integer, default=0)
    meta = Column("metadata", JSONB, default=dict)
    dataset_version_id = Column(UUID(as_uuid=True), ForeignKey("dataset_versions.id"), nullable=True)
    training_job_id = Column(UUID(as_uuid=True), ForeignKey("training_jobs.id"), nullable=True)
    
    # Model card
    model_card = Column(JSONB, nullable=True)  # Model card data
    tokenizer = Column(String(255), nullable=True)
    prompt_template = Column(Text, nullable=True)
    lora_config = Column(JSONB, nullable=True)
    
    # Versioning info
    parent_version_id = Column(UUID(as_uuid=True), ForeignKey("model_versions.id"), nullable=True)
    experiment_run_id = Column(UUID(as_uuid=True), ForeignKey("experiment_runs.id"), nullable=True)
    
    # Status
    stage = Column(String(50), default="development")  # development, staging, production
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    model = relationship("Model", back_populates="versions")
    parent_version = relationship("ModelVersion", remote_side=[id])
    deployments = relationship("ModelDeployment", back_populates="model_version")
    
    def __repr__(self):
        return f"<ModelVersion(id={self.id}, model_id={self.model_id}, version={self.version})>"


class ModelDeployment(Base):
    """Model deployment model"""
    __tablename__ = "model_deployments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    model_id = Column(UUID(as_uuid=True), ForeignKey("models.id"), nullable=False, index=True)
    model_version_id = Column(UUID(as_uuid=True), ForeignKey("model_versions.id"), nullable=False, index=True)
    
    name = Column(String(255), nullable=False)
    backend = Column(
        SQLEnum(ServingBackend, values_callable=lambda enum_cls: [e.value for e in enum_cls]),
        nullable=False,
    )
    
    # Deployment configuration
    endpoint_url = Column(String(1000), nullable=True)
    config = Column(JSONB, default=dict)  # Backend-specific config
    
    # Resource allocation
    replicas = Column(Integer, default=1)
    gpu_count = Column(Integer, default=0)
    cpu_cores = Column(Integer, default=2)
    memory_gb = Column(Integer, default=4)
    
    # Status
    status = Column(
        SQLEnum(DeploymentStatus, values_callable=lambda enum_cls: [e.value for e in enum_cls]),
        default=DeploymentStatus.PENDING,
    )
    health_check_url = Column(String(1000), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    model = relationship("Model", back_populates="deployments")
    model_version = relationship("ModelVersion", back_populates="deployments")
    
    def __repr__(self):
        return f"<ModelDeployment(id={self.id}, name={self.name}, backend={self.backend}, status={self.status})>"
