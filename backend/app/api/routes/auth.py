"""Authentication and API key routes"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
import uuid

from app.api.dependencies import get_db_session, get_read_user
from app.core.tenant import get_tenant_id
from app.core.security import get_current_user, require_roles
from app.core.config import settings
from app.services.api_key_service import ApiKeyService
from app.services.provider_key_service import ProviderKeyService

router = APIRouter(prefix="/auth", tags=["auth"])


class ApiKeyCreate(BaseModel):
    name: str


class ApiKeyResponse(BaseModel):
    id: str
    name: str
    key_prefix: str

    class Config:
        from_attributes = True


class ApiKeyCreateResponse(ApiKeyResponse):
    api_key: str


@router.post("/api-keys", response_model=ApiKeyCreateResponse, status_code=status.HTTP_201_CREATED)
def create_api_key(
    data: ApiKeyCreate,
    request: Request,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(require_roles(["tenant_admin"])),
):
    """Create a new API key (returned once)"""
    tenant_id = get_tenant_id(request)
    service = ApiKeyService(db, tenant_id)
    api_key, plaintext = service.create_key(
        name=data.name,
        created_by=uuid.UUID(current_user["user_id"]) if current_user.get("user_id") else None,
    )
    return {
        "id": str(api_key.id),
        "name": api_key.name,
        "key_prefix": api_key.key_prefix,
        "api_key": plaintext,
    }


@router.get("/api-keys", response_model=List[ApiKeyResponse])
def list_api_keys(
    request: Request,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(require_roles(["tenant_admin"])),
):
    """List API keys for tenant"""
    tenant_id = get_tenant_id(request)
    service = ApiKeyService(db, tenant_id)
    return service.list_keys()


class ProviderKeyCreate(BaseModel):
    provider: str
    name: str
    api_key: str


class ProviderKeyResponse(BaseModel):
    id: uuid.UUID
    provider: str
    name: str
    key_prefix: str
    is_active: bool

    class Config:
        from_attributes = True


@router.post("/provider-keys", response_model=ProviderKeyResponse, status_code=status.HTTP_201_CREATED)
def create_provider_key(
    data: ProviderKeyCreate,
    request: Request,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """Create a new provider API key (encrypted at rest)"""
    if not settings.ALLOW_ANON_READ and not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    tenant_id = get_tenant_id(request)
    service = ProviderKeyService(db, tenant_id)
    record = service.create_key(
        provider=data.provider,
        name=data.name,
        api_key=data.api_key,
        created_by=uuid.UUID(current_user["user_id"]) if current_user and current_user.get("user_id") else None,
    )
    return record


@router.get("/provider-keys", response_model=List[ProviderKeyResponse])
def list_provider_keys(
    request: Request,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List provider API keys for tenant"""
    if not settings.ALLOW_ANON_READ and not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    tenant_id = get_tenant_id(request)
    service = ProviderKeyService(db, tenant_id)
    return service.list_keys()
