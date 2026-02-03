"""Provider API key service"""
from typing import Optional, List
from sqlalchemy.orm import Session
import uuid
from datetime import datetime
import base64
import hashlib
from cryptography.fernet import Fernet

from app.core.config import settings
from app.core.security import get_api_key_prefix
from app.models.provider_key import ProviderApiKey


def _fernet() -> Fernet:
    secret = settings.SECRET_KEY if not getattr(settings, "PROVIDER_KEYS_SECRET", None) else settings.PROVIDER_KEYS_SECRET
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    key = base64.urlsafe_b64encode(digest)
    return Fernet(key)


class ProviderKeyService:
    """Service for managing provider API keys"""

    def __init__(self, db: Session, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id

    def create_key(self, provider: str, name: str, api_key: str, created_by: Optional[uuid.UUID] = None) -> ProviderApiKey:
        """Encrypt and store a provider API key"""
        prefix = get_api_key_prefix(api_key)
        encrypted = _fernet().encrypt(api_key.encode("utf-8")).decode("utf-8")

        record = ProviderApiKey(
            tenant_id=uuid.UUID(self.tenant_id),
            provider=provider,
            name=name,
            key_prefix=prefix,
            encrypted_key=encrypted,
            created_by=created_by,
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def list_keys(self) -> List[ProviderApiKey]:
        """List provider API keys for tenant"""
        return (
            self.db.query(ProviderApiKey)
            .filter(
                ProviderApiKey.tenant_id == uuid.UUID(self.tenant_id),
                ProviderApiKey.is_active == True,
            )
            .all()
        )

    def touch_key(self, key_id: uuid.UUID) -> None:
        """Update last-used time for a provider key"""
        record = (
            self.db.query(ProviderApiKey)
            .filter(
                ProviderApiKey.id == key_id,
                ProviderApiKey.tenant_id == uuid.UUID(self.tenant_id),
            )
            .first()
        )
        if record:
            record.last_used_at = datetime.utcnow()
            self.db.commit()
