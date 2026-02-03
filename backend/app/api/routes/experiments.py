"""Experiment tracking routes"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
import uuid

from app.api.dependencies import get_db_session, get_read_user
from app.core.tenant import get_tenant_id
from app.core.security import get_current_user
from app.models.experiment import Experiment, ExperimentRun, Metric

router = APIRouter(prefix="/experiments", tags=["experiments"])


class ExperimentResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    status: Optional[str]

    class Config:
        from_attributes = True


class ExperimentRunResponse(BaseModel):
    id: uuid.UUID
    run_number: int
    status: Optional[str]
    name: Optional[str]

    class Config:
        from_attributes = True


class MetricResponse(BaseModel):
    id: uuid.UUID
    name: str
    value: float
    step: Optional[int]

    class Config:
        from_attributes = True


@router.get("/", response_model=List[ExperimentResponse])
def list_experiments(
    skip: int = 0,
    limit: int = 100,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List experiments for tenant"""
    tenant_id = get_tenant_id(request)
    return db.query(Experiment).filter(
        Experiment.tenant_id == uuid.UUID(tenant_id),
    ).offset(skip).limit(limit).all()


@router.get("/{experiment_id}", response_model=ExperimentResponse)
def get_experiment(
    experiment_id: str,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """Get experiment by ID"""
    tenant_id = get_tenant_id(request)
    exp = db.query(Experiment).filter(
        Experiment.id == uuid.UUID(experiment_id),
        Experiment.tenant_id == uuid.UUID(tenant_id),
    ).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return exp


@router.get("/{experiment_id}/runs", response_model=List[ExperimentRunResponse])
def list_runs(
    experiment_id: str,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List runs for experiment"""
    tenant_id = get_tenant_id(request)
    return db.query(ExperimentRun).filter(
        ExperimentRun.experiment_id == uuid.UUID(experiment_id),
        ExperimentRun.tenant_id == uuid.UUID(tenant_id),
    ).all()


@router.get("/runs/{run_id}/metrics", response_model=List[MetricResponse])
def list_metrics(
    run_id: str,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List metrics for a run"""
    tenant_id = get_tenant_id(request)
    return db.query(Metric).filter(
        Metric.run_id == uuid.UUID(run_id),
        Metric.tenant_id == uuid.UUID(tenant_id),
    ).all()
