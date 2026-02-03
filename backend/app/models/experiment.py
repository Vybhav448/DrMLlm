"""Experiment tracking models"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

from app.core.database import Base


class Experiment(Base):
    """Experiment model"""
    __tablename__ = "experiments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=True, index=True)
    
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Experiment metadata
    tags = Column(JSONB, default=list)
    meta = Column("metadata", JSONB, default=dict)
    
    # Status
    status = Column(String(50), default="active")  # active, archived, deleted
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="experiments")
    runs = relationship("ExperimentRun", back_populates="experiment", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Experiment(id={self.id}, name={self.name})>"


class ExperimentRun(Base):
    """Experiment run model"""
    __tablename__ = "experiment_runs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    experiment_id = Column(UUID(as_uuid=True), ForeignKey("experiments.id"), nullable=False, index=True)
    
    name = Column(String(255), nullable=True)
    run_number = Column(Integer, nullable=False)
    
    # Run configuration
    hyperparameters = Column(JSONB, default=dict)
    config = Column(JSONB, default=dict)
    
    # Run status
    status = Column(String(50), default="running")  # running, completed, failed, cancelled
    
    # Artifacts
    artifact_path = Column(String(1000), nullable=True)
    model_path = Column(String(1000), nullable=True)
    
    # Timing
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    
    # Metadata
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    experiment = relationship("Experiment", back_populates="runs")
    metrics = relationship("Metric", back_populates="run", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ExperimentRun(id={self.id}, experiment_id={self.experiment_id}, run_number={self.run_number})>"


class Metric(Base):
    """Metric model for experiment tracking"""
    __tablename__ = "metrics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    run_id = Column(UUID(as_uuid=True), ForeignKey("experiment_runs.id"), nullable=False, index=True)
    
    name = Column(String(255), nullable=False)
    value = Column(Float, nullable=False)
    step = Column(Integer, nullable=True)  # For time-series metrics
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Metric metadata
    meta = Column("metadata", JSONB, default=dict)
    
    # Relationships
    run = relationship("ExperimentRun", back_populates="metrics")
    
    def __repr__(self):
        return f"<Metric(id={self.id}, name={self.name}, value={self.value})>"
