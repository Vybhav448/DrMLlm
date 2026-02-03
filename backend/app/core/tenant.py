"""Tenant context management"""
from typing import Optional
from fastapi import Request, HTTPException, status
from contextvars import ContextVar

tenant_context: ContextVar[Optional[str]] = ContextVar("tenant_context", default=None)


def get_tenant_id(request: Request) -> str:
    """Extract tenant ID from request"""
    # Try multiple methods to get tenant ID
    # 1. From subdomain
    host = request.headers.get("host", "")
    if "." in host:
        subdomain = host.split(".")[0]
        if subdomain and subdomain != "www":
            return subdomain
    
    # 2. From header
    tenant_id = request.headers.get("X-Tenant-ID")
    if tenant_id:
        return tenant_id
    
    # 3. From JWT token (set by auth middleware)
    tenant_id = request.state.tenant_id if hasattr(request.state, "tenant_id") else None
    if tenant_id:
        return tenant_id
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Tenant ID not found in request",
    )


def set_tenant_context(tenant_id: str):
    """Set tenant context for current request"""
    tenant_context.set(tenant_id)


def get_current_tenant() -> Optional[str]:
    """Get current tenant ID from context"""
    return tenant_context.get()
