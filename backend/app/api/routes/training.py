"""Training job routes"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
import uuid

from app.api.dependencies import get_db_session, get_read_user
from app.core.tenant import get_tenant_id
from app.core.security import get_current_user, require_roles
from app.services.training_service import TrainingService

router = APIRouter(prefix="/training", tags=["training"])


class TrainingJobCreate(BaseModel):
    name: str
    dataset_version_id: str
    base_model: str
    hyperparameters: Optional[dict] = None
    config: Optional[dict] = None


class TrainingJobResponse(BaseModel):
    id: str
    name: str
    base_model: str
    status: str

    class Config:
        from_attributes = True


@router.post("/jobs", response_model=TrainingJobResponse, status_code=status.HTTP_201_CREATED)
def create_training_job(
    job_data: TrainingJobCreate,
    request: Request,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(require_roles(["tenant_admin", "ml_engineer"])),
):
    """Create a training job"""
    tenant_id = get_tenant_id(request)
    service = TrainingService(db, tenant_id)
    try:
        job = service.create_job(
            name=job_data.name,
            dataset_version_id=uuid.UUID(job_data.dataset_version_id),
            base_model=job_data.base_model,
            hyperparameters=job_data.hyperparameters,
            config=job_data.config,
            created_by=uuid.UUID(current_user["user_id"]) if current_user.get("user_id") else None,
        )
        return job
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/jobs/{job_id}/start", response_model=TrainingJobResponse)
def start_training_job(
    job_id: str,
    request: Request,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(require_roles(["tenant_admin", "ml_engineer"])),
):
    """Start a training job"""
    tenant_id = get_tenant_id(request)
    service = TrainingService(db, tenant_id)
    try:
        job = service.start_job(uuid.UUID(job_id))
        return job
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/jobs", response_model=List[TrainingJobResponse])
def list_training_jobs(
    skip: int = 0,
    limit: int = 100,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List training jobs"""
    tenant_id = get_tenant_id(request)
    service = TrainingService(db, tenant_id)
    return service.list_jobs(skip=skip, limit=limit)


@router.get("/jobs/{job_id}", response_model=TrainingJobResponse)
def get_training_job(
    job_id: str,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """Get training job by ID"""
    tenant_id = get_tenant_id(request)
    service = TrainingService(db, tenant_id)
    job = service.get_job(uuid.UUID(job_id))
    if not job:
        raise HTTPException(status_code=404, detail="Training job not found")
    return job
