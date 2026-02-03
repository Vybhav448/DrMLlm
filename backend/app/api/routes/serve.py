"""Serving gateway routes"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
import uuid
import logging

from app.api.dependencies import get_db_session
from app.core.tenant import get_tenant_id
from app.core.security import get_current_user_optional
from app.models.model import ModelDeployment
from app.serving.deployment_manager import DeploymentManager
from app.monitoring.metrics import record_tokens
from app.services.api_key_service import ApiKeyService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/serve", tags=["serve"])


def _extract_api_key(request: Request) -> str | None:
    api_key = request.headers.get("X-API-Key")
    if api_key:
        return api_key
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("ApiKey "):
        return auth_header.replace("ApiKey ", "", 1).strip()
    return None


async def get_auth_context(
    request: Request,
    db: Session = Depends(get_db_session),
    user: dict | None = Depends(get_current_user_optional),
):
    """Allow either API key or bearer token authentication."""
    tenant_id = get_tenant_id(request)
    api_key = _extract_api_key(request)
    if api_key:
        service = ApiKeyService(db, tenant_id)
        record = service.verify_key(api_key)
        if not record:
            raise HTTPException(status_code=401, detail="Invalid API key")
        return {"tenant_id": tenant_id, "auth_type": "api_key"}
    if user:
        return user
    raise HTTPException(status_code=401, detail="Authentication required")


@router.post("/{deployment_id}/chat/completions")
async def chat_completions(
    deployment_id: str,
    request: Request,
    db: Session = Depends(get_db_session),
    _auth: dict = Depends(get_auth_context),
):
    """Tenant-aware proxy for chat completions"""
    tenant_id = get_tenant_id(request)
    deployment = db.query(ModelDeployment).filter(
        ModelDeployment.id == uuid.UUID(deployment_id),
        ModelDeployment.tenant_id == uuid.UUID(tenant_id),
    ).first()
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")

    payload = await request.json()
    payload.setdefault("model", deployment_id)

    manager = DeploymentManager()
    response = manager.forward_chat(deployment.backend.value, payload)

    usage = response.get("usage")
    if usage:
        logger.info("chat_usage tenant=%s deployment=%s usage=%s", tenant_id, deployment_id, usage)
        record_tokens(tenant_id, deployment_id, usage.get("total_tokens"))
    return response


@router.post("/{deployment_id}/completions")
async def completions(
    deployment_id: str,
    request: Request,
    db: Session = Depends(get_db_session),
    _auth: dict = Depends(get_auth_context),
):
    """Tenant-aware proxy for completions"""
    tenant_id = get_tenant_id(request)
    deployment = db.query(ModelDeployment).filter(
        ModelDeployment.id == uuid.UUID(deployment_id),
        ModelDeployment.tenant_id == uuid.UUID(tenant_id),
    ).first()
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")

    payload = await request.json()
    payload.setdefault("model", deployment_id)

    manager = DeploymentManager()
    response = manager.forward_completion(deployment.backend.value, payload)

    usage = response.get("usage")
    if usage:
        logger.info("completion_usage tenant=%s deployment=%s usage=%s", tenant_id, deployment_id, usage)
        record_tokens(tenant_id, deployment_id, usage.get("total_tokens"))
    return response


@router.get("/{deployment_id}/health")
def deployment_health(
    deployment_id: str,
    request: Request,
    db: Session = Depends(get_db_session),
    _auth: dict = Depends(get_auth_context),
):
    """Deployment health check"""
    tenant_id = get_tenant_id(request)
    deployment = db.query(ModelDeployment).filter(
        ModelDeployment.id == uuid.UUID(deployment_id),
        ModelDeployment.tenant_id == uuid.UUID(tenant_id),
    ).first()
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")

    manager = DeploymentManager()
    return manager.get_status(deployment_id, deployment.backend.value)
