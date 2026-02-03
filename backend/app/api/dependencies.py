"""API dependencies"""
from typing import Generator, Optional, Dict, Any
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.core.database import get_db, set_rls_tenant, set_tenant_schema
from app.core.tenant import get_tenant_id
from app.core.security import get_current_user, get_current_user_optional
from app.core.config import settings


def get_db_session(request: Request) -> Generator[Session, None, None]:
    """Get database session with tenant context"""
    db = next(get_db())
    tenant_id = get_tenant_id(request)
    
    # Set tenant context in database session
    if tenant_id:
        set_rls_tenant(db, tenant_id)
        set_tenant_schema(db, tenant_id)
    
    try:
        yield db
    finally:
        db.close()


def get_current_tenant_id(request: Request) -> str:
    """Get current tenant ID from request"""
    return get_tenant_id(request)


async def get_read_user(
    request: Request,
    current_user: Optional[Dict[str, Any]] = Depends(get_current_user_optional),
) -> Optional[Dict[str, Any]]:
    """Return user if present; allow anonymous read if enabled."""
    if settings.ALLOW_ANON_READ:
        return current_user
    if current_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return current_user
