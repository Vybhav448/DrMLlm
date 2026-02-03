"""API key service"""
from typing import Optional, List
from sqlalchemy.orm import Session
import uuid
from datetime import datetime

from app.models.apikey import ApiKey
from app.core.security import generate_api_key, hash_api_key, get_api_key_prefix


class ApiKeyService:
    """Service for managing API keys"""

    def __init__(self, db: Session, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id

    def create_key(self, name: str, created_by: Optional[uuid.UUID] = None) -> tuple[ApiKey, str]:
        """Create a new API key and return plaintext key"""
        plaintext = generate_api_key()
        prefix = get_api_key_prefix(plaintext)
        key_hash = hash_api_key(plaintext)

        api_key = ApiKey(
            tenant_id=uuid.UUID(self.tenant_id),
            name=name,
            key_prefix=prefix,
            key_hash=key_hash,
            created_by=created_by,
        )
        self.db.add(api_key)
        self.db.commit()
        self.db.refresh(api_key)
        return api_key, plaintext

    def list_keys(self) -> List[ApiKey]:
        """List API keys for tenant"""
        return self.db.query(ApiKey).filter(
            ApiKey.tenant_id == uuid.UUID(self.tenant_id),
            ApiKey.is_active == True,
        ).all()

    def verify_key(self, api_key: str) -> Optional[ApiKey]:
        """Verify API key and return ApiKey if valid"""
        prefix = get_api_key_prefix(api_key)
        key_hash = hash_api_key(api_key)
        record = self.db.query(ApiKey).filter(
            ApiKey.tenant_id == uuid.UUID(self.tenant_id),
            ApiKey.key_prefix == prefix,
            ApiKey.is_active == True,
        ).first()
        if record and record.key_hash == key_hash:
            record.last_used_at = datetime.utcnow()
            self.db.commit()
            return record
        return None
