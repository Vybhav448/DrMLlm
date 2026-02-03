"""Tenant management service"""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
import uuid

from app.models.tenant import Tenant
from app.core.storage import StorageManager


class TenantService:
    """Service for tenant management"""
    
    def __init__(self, db: Session):
        self.db = db
        self.storage = StorageManager()
    
    def create_tenant(
        self,
        name: str,
        slug: str,
        description: Optional[str] = None,
        max_storage_gb: int = 100,
        max_compute_hours: int = 1000,
        max_models: int = 50,
        max_users: int = 100,
    ) -> Tenant:
        """Create a new tenant"""
        # Check if slug already exists
        existing = self.db.query(Tenant).filter(Tenant.slug == slug).first()
        if existing:
            raise ValueError(f"Tenant with slug '{slug}' already exists")
        
        tenant = Tenant(
            id=uuid.uuid4(),
            name=name,
            slug=slug,
            description=description,
            max_storage_gb=max_storage_gb,
            max_compute_hours=max_compute_hours,
            max_models=max_models,
            max_users=max_users,
        )
        
        self.db.add(tenant)
        self.db.commit()
        self.db.refresh(tenant)
        
        # Create tenant-specific storage bucket
        self.storage.create_tenant_bucket(str(tenant.id))
        
        # Create tenant database schema if using schema isolation
        # This would be handled by database migrations in production
        
        return tenant
    
    def get_tenant(self, tenant_id: uuid.UUID) -> Optional[Tenant]:
        """Get tenant by ID"""
        return self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
    
    def get_tenant_by_slug(self, slug: str) -> Optional[Tenant]:
        """Get tenant by slug"""
        return self.db.query(Tenant).filter(Tenant.slug == slug).first()
    
    def list_tenants(self, skip: int = 0, limit: int = 100) -> List[Tenant]:
        """List all tenants"""
        return self.db.query(Tenant).offset(skip).limit(limit).all()
    
    def update_tenant(
        self,
        tenant_id: uuid.UUID,
        name: Optional[str] = None,
        description: Optional[str] = None,
        max_storage_gb: Optional[int] = None,
        max_compute_hours: Optional[int] = None,
        max_models: Optional[int] = None,
        max_users: Optional[int] = None,
        is_active: Optional[bool] = None,
    ) -> Optional[Tenant]:
        """Update tenant"""
        tenant = self.get_tenant(tenant_id)
        if not tenant:
            return None
        
        if name is not None:
            tenant.name = name
        if description is not None:
            tenant.description = description
        if max_storage_gb is not None:
            tenant.max_storage_gb = max_storage_gb
        if max_compute_hours is not None:
            tenant.max_compute_hours = max_compute_hours
        if max_models is not None:
            tenant.max_models = max_models
        if max_users is not None:
            tenant.max_users = max_users
        if is_active is not None:
            tenant.is_active = is_active
        
        self.db.commit()
        self.db.refresh(tenant)
        return tenant
    
    def delete_tenant(self, tenant_id: uuid.UUID) -> bool:
        """Delete tenant (soft delete)"""
        tenant = self.get_tenant(tenant_id)
        if not tenant:
            return False
        
        tenant.is_active = False
        self.db.commit()
        return True
