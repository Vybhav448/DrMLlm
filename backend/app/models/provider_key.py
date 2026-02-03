"""Provider API key model"""
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

from app.core.database import Base


class ProviderApiKey(Base):
    """Encrypted provider API key (LLM providers)"""
    __tablename__ = "provider_api_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)

    provider = Column(String(50), nullable=False)
    name = Column(String(255), nullable=False)
    key_prefix = Column(String(20), nullable=False, index=True)
    encrypted_key = Column(String(500), nullable=False)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
