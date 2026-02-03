"""Data and dataset models"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer, Enum as SQLEnum, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
import enum

from app.core.database import Base


class DataFormat(str, enum.Enum):
    """Supported data formats"""
    CSV = "csv"
    JSON = "json"
    PARQUET = "parquet"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    PDF = "pdf"
    TEXT = "text"
    MULTIMODAL = "multimodal"
    OTHER = "other"


class Dataset(Base):
    """Dataset model"""
    __tablename__ = "datasets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=True, index=True)
    
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    format = Column(
        SQLEnum(DataFormat, values_callable=lambda enum_cls: [e.value for e in enum_cls]),
        nullable=False,
    )
    
    # Storage location
    storage_path = Column(String(1000), nullable=False)  # S3/MinIO path
    storage_bucket = Column(String(255), nullable=False)
    
    # Dataset metadata
    size_bytes = Column(Integer, default=0)
    row_count = Column(Integer, nullable=True)
    schema = Column(JSONB, nullable=True)  # For structured data
    meta = Column("metadata", JSONB, default=dict)
    llm_schema = Column(JSONB, nullable=True)  # Prompt/response schema for LLM datasets
    llm_config = Column(JSONB, default=dict)  # Tokenizer, template, special tokens
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="datasets")
    versions = relationship("DatasetVersion", back_populates="dataset", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Dataset(id={self.id}, name={self.name}, format={self.format})>"


class DatasetVersion(Base):
    """Dataset version model for versioning"""
    __tablename__ = "dataset_versions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("datasets.id"), nullable=False, index=True)
    
    version = Column(String(50), nullable=False)  # e.g., "v1.0.0", "latest"
    storage_path = Column(String(1000), nullable=False)
    
    # Version metadata
    size_bytes = Column(Integer, default=0)
    row_count = Column(Integer, nullable=True)
    checksum = Column(String(255), nullable=True)  # MD5/SHA256
    llm_stats = Column(JSONB, default=dict)  # Token counts, sample stats
    
    # Versioning info
    parent_version_id = Column(UUID(as_uuid=True), ForeignKey("dataset_versions.id"), nullable=True)
    commit_message = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    dataset = relationship("Dataset", back_populates="versions")
    parent_version = relationship("DatasetVersion", remote_side=[id])
    
    def __repr__(self):
        return f"<DatasetVersion(id={self.id}, dataset_id={self.dataset_id}, version={self.version})>"
