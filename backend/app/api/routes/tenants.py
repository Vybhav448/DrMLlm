"""Tenant management routes"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
import uuid

from app.core.database import get_db
from app.services.tenant_service import TenantService
from app.models.tenant import Tenant

router = APIRouter(prefix="/tenants", tags=["tenants"])


class TenantCreate(BaseModel):
    name: str
    slug: str
    description: str | None = None
    max_storage_gb: int = 100
    max_compute_hours: int = 1000
    max_models: int = 50
    max_users: int = 100


class TenantResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    is_active: bool
    
    class Config:
        from_attributes = True


@router.post("/", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
def create_tenant(tenant_data: TenantCreate, db: Session = Depends(get_db)):
    """Create a new tenant"""
    service = TenantService(db)
    try:
        tenant = service.create_tenant(
            name=tenant_data.name,
            slug=tenant_data.slug,
            description=tenant_data.description,
            max_storage_gb=tenant_data.max_storage_gb,
            max_compute_hours=tenant_data.max_compute_hours,
            max_models=tenant_data.max_models,
            max_users=tenant_data.max_users,
        )
        return tenant
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=List[TenantResponse])
def list_tenants(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all tenants"""
    service = TenantService(db)
    tenants = service.list_tenants(skip=skip, limit=limit)
    return tenants


@router.get("/{tenant_id}", response_model=TenantResponse)
def get_tenant(tenant_id: str, db: Session = Depends(get_db)):
    """Get tenant by ID"""
    import uuid
    service = TenantService(db)
    tenant = service.get_tenant(uuid.UUID(tenant_id))
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return tenant
