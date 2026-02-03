"""Serving configuration models"""
from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

from app.core.database import Base


class ServingConfig(Base):
    """Per-tenant serving quotas and limits"""
    __tablename__ = "serving_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)

    max_requests_per_minute = Column(Integer, default=1000)
    max_tokens_per_minute = Column(Integer, default=100000)
    max_concurrent_requests = Column(Integer, default=50)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
