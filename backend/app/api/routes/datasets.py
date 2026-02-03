"""Dataset management routes"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
import uuid

from app.api.dependencies import get_db_session, get_read_user
from app.core.tenant import get_tenant_id
from app.core.security import get_current_user
from app.services.data_service import DataService
from app.models.data import Dataset, DatasetVersion, DataFormat

router = APIRouter(prefix="/datasets", tags=["datasets"])


class DatasetCreate(BaseModel):
    name: str
    project_id: Optional[str] = None
    description: Optional[str] = None
    format: str = "csv"
    llm_schema: Optional[dict] = None
    llm_config: Optional[dict] = None


class DatasetResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    format: str
    size_bytes: int
    
    class Config:
        from_attributes = True


class DatasetVersionResponse(BaseModel):
    id: uuid.UUID
    dataset_id: uuid.UUID
    version: str
    size_bytes: int
    row_count: Optional[int]
    checksum: Optional[str]
    commit_message: Optional[str]

    class Config:
        from_attributes = True


@router.post("/", response_model=DatasetResponse, status_code=status.HTTP_201_CREATED)
def create_dataset(
    dataset_data: DatasetCreate,
    request: Request,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(get_current_user),
):
    """Create a new dataset"""
    tenant_id = get_tenant_id(request)
    service = DataService(db, tenant_id)
    
    project_id = uuid.UUID(dataset_data.project_id) if dataset_data.project_id else None
    
    try:
        data_format = DataFormat(dataset_data.format)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid format: {dataset_data.format}")
    
    dataset = service.create_dataset(
        name=dataset_data.name,
        project_id=project_id,
        description=dataset_data.description,
        format=data_format,
        llm_schema=dataset_data.llm_schema,
        llm_config=dataset_data.llm_config,
    )
    return dataset


@router.post("/{dataset_id}/versions", response_model=DatasetVersionResponse)
def upload_dataset_version(
    dataset_id: str,
    version: str = "latest",
    file: UploadFile = File(...),
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(get_current_user),
):
    """Upload a new version of a dataset"""
    tenant_id = get_tenant_id(request)
    service = DataService(db, tenant_id)
    
    try:
        dataset_version = service.upload_dataset_version(
            dataset_id=uuid.UUID(dataset_id),
            file_obj=file.file,
            version=version,
        )
        return dataset_version
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/", response_model=List[DatasetResponse])
def list_datasets(
    project_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List datasets"""
    tenant_id = get_tenant_id(request)
    service = DataService(db, tenant_id)
    
    project_uuid = uuid.UUID(project_id) if project_id else None
    datasets = service.list_datasets(project_id=project_uuid, skip=skip, limit=limit)
    return datasets


@router.get("/{dataset_id}", response_model=DatasetResponse)
def get_dataset(
    dataset_id: str,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """Get dataset by ID"""
    tenant_id = get_tenant_id(request)
    service = DataService(db, tenant_id)
    
    dataset = service.get_dataset(uuid.UUID(dataset_id))
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset


@router.get("/{dataset_id}/versions", response_model=List[DatasetVersionResponse])
def list_dataset_versions(
    dataset_id: str,
    skip: int = 0,
    limit: int = 100,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List versions for a dataset"""
    tenant_id = get_tenant_id(request)
    service = DataService(db, tenant_id)
    return service.list_dataset_versions(uuid.UUID(dataset_id), skip=skip, limit=limit)


@router.get("/{dataset_id}/schema")
def get_dataset_schema(
    dataset_id: str,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """Get inferred dataset schema"""
    tenant_id = get_tenant_id(request)
    service = DataService(db, tenant_id)
    dataset = service.get_dataset(uuid.UUID(dataset_id))
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {"dataset_id": dataset_id, "schema": dataset.schema}


@router.get("/{dataset_id}/versions/{version_id}/preview")
def preview_dataset_version(
    dataset_id: str,
    version_id: str,
    limit: int = 10,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """Preview a dataset version"""
    tenant_id = get_tenant_id(request)
    service = DataService(db, tenant_id)
    try:
        return service.preview_dataset_version(uuid.UUID(version_id), limit=limit)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
