"""Training job models"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SQLEnum, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
import enum

from app.core.database import Base


class TrainingStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TrainingJob(Base):
    """Training job model for LLM fine-tuning"""
    __tablename__ = "training_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    dataset_version_id = Column(UUID(as_uuid=True), ForeignKey("dataset_versions.id"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    base_model = Column(String(255), nullable=False)
    status = Column(
        SQLEnum(TrainingStatus, values_callable=lambda enum_cls: [e.value for e in enum_cls]),
        default=TrainingStatus.PENDING,
    )

    # Config and hyperparameters
    hyperparameters = Column(JSONB, default=dict)
    config = Column(JSONB, default=dict)

    # Artifacts
    output_model_path = Column(String(1000), nullable=True)
    logs_path = Column(String(1000), nullable=True)
    metrics = Column(JSONB, default=dict)

    # Timing
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    # Metadata
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    def __repr__(self):
        return f"<TrainingJob(id={self.id}, base_model={self.base_model}, status={self.status})>"
