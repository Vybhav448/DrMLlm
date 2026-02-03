"""Model registry and deployment routes"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
import uuid

from app.api.dependencies import get_db_session, get_read_user
from app.core.tenant import get_tenant_id
from app.core.security import get_current_user, require_roles
from app.services.model_service import ModelService
from app.models.model import Model, ModelVersion, ModelDeployment, ModelType, ModelFramework, ServingBackend

router = APIRouter(prefix="/models", tags=["models"])


class ModelCreate(BaseModel):
    name: str
    model_type: str
    framework: str
    project_id: Optional[str] = None
    description: Optional[str] = None
    base_model: Optional[str] = None
    architecture: Optional[str] = None
    parameters: Optional[int] = None


class ModelResponse(BaseModel):
    id: uuid.UUID
    name: str
    model_type: str
    framework: str
    
    class Config:
        from_attributes = True


class ModelVersionResponse(BaseModel):
    id: uuid.UUID
    model_id: uuid.UUID
    version: str
    stage: Optional[str]
    storage_path: Optional[str]
    checksum: Optional[str]
    dataset_version_id: Optional[uuid.UUID]
    training_job_id: Optional[uuid.UUID]

    class Config:
        from_attributes = True


class DeploymentResponse(BaseModel):
    id: uuid.UUID
    name: str
    backend: str
    status: Optional[str]
    endpoint_url: Optional[str]

    class Config:
        from_attributes = True


class DeploymentCreate(BaseModel):
    name: str
    backend: str
    replicas: int = 1
    gpu_count: int = 0
    cpu_cores: int = 2
    memory_gb: int = 4
    config: Optional[dict] = None


@router.post("/", response_model=ModelResponse, status_code=status.HTTP_201_CREATED)
def create_model(
    model_data: ModelCreate,
    request: Request,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(get_current_user),
):
    """Create a new model"""
    tenant_id = get_tenant_id(request)
    service = ModelService(db, tenant_id)
    
    try:
        model_type = ModelType(model_data.model_type)
        framework = ModelFramework(model_data.framework)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid model type or framework: {e}")
    
    project_id = uuid.UUID(model_data.project_id) if model_data.project_id else None
    
    model = service.create_model(
        name=model_data.name,
        model_type=model_type,
        framework=framework,
        project_id=project_id,
        description=model_data.description,
        base_model=model_data.base_model,
        architecture=model_data.architecture,
        parameters=model_data.parameters,
    )
    return model


@router.post("/{model_id}/versions", response_model=ModelVersionResponse)
def upload_model_version(
    model_id: str,
    version: str = "latest",
    stage: str = "development",
    training_job_id: Optional[str] = None,
    dataset_version_id: Optional[str] = None,
    tokenizer: Optional[str] = None,
    prompt_template: Optional[str] = None,
    lora_config: Optional[str] = None,
    model_card: Optional[str] = None,
    file: UploadFile = File(...),
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(require_roles(["tenant_admin", "ml_engineer"])),
):
    """Upload a new version of a model"""
    tenant_id = get_tenant_id(request)
    service = ModelService(db, tenant_id)
    
    try:
        parsed_lora_config = None
        parsed_model_card = None
        if lora_config:
            import json
            parsed_lora_config = json.loads(lora_config)
        if model_card:
            import json
            parsed_model_card = json.loads(model_card)

        model_version = service.upload_model_version(
            model_id=uuid.UUID(model_id),
            file_obj=file.file,
            version=version,
            stage=stage,
            training_job_id=uuid.UUID(training_job_id) if training_job_id else None,
            dataset_version_id=uuid.UUID(dataset_version_id) if dataset_version_id else None,
            tokenizer=tokenizer,
            prompt_template=prompt_template,
            lora_config=parsed_lora_config,
            model_card=parsed_model_card,
        )
        return model_version
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{model_id}/versions/{version_id}/deploy", response_model=DeploymentResponse)
def deploy_model(
    model_id: str,
    version_id: str,
    deployment_data: DeploymentCreate,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict = Depends(get_current_user),
):
    """Deploy a model version"""
    tenant_id = get_tenant_id(request)
    service = ModelService(db, tenant_id)
    
    try:
        backend = ServingBackend(deployment_data.backend)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid backend: {deployment_data.backend}")
    
    try:
        deployment = service.deploy_model(
            model_id=uuid.UUID(model_id),
            model_version_id=uuid.UUID(version_id),
            name=deployment_data.name,
            backend=backend,
            replicas=deployment_data.replicas,
            gpu_count=deployment_data.gpu_count,
            cpu_cores=deployment_data.cpu_cores,
            memory_gb=deployment_data.memory_gb,
            config=deployment_data.config,
        )
        return deployment
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/", response_model=List[ModelResponse])
def list_models(
    project_id: Optional[str] = None,
    model_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List models"""
    tenant_id = get_tenant_id(request)
    service = ModelService(db, tenant_id)
    
    project_uuid = uuid.UUID(project_id) if project_id else None
    model_type_enum = ModelType(model_type) if model_type else None
    
    models = service.list_models(
        project_id=project_uuid,
        model_type=model_type_enum,
        skip=skip,
        limit=limit,
    )
    return models


@router.get("/{model_id}", response_model=ModelResponse)
def get_model(
    model_id: str,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """Get model by ID"""
    tenant_id = get_tenant_id(request)
    service = ModelService(db, tenant_id)
    
    model = service.get_model(uuid.UUID(model_id))
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model


@router.get("/{model_id}/versions", response_model=List[ModelVersionResponse])
def list_model_versions(
    model_id: str,
    skip: int = 0,
    limit: int = 100,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List versions for a model"""
    tenant_id = get_tenant_id(request)
    service = ModelService(db, tenant_id)
    return service.list_model_versions(uuid.UUID(model_id), skip=skip, limit=limit)


@router.get("/deployments/", response_model=List[DeploymentResponse])
def list_deployments(
    model_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    request: Request = None,
    db: Session = Depends(get_db_session),
    current_user: dict | None = Depends(get_read_user),
):
    """List deployments"""
    tenant_id = get_tenant_id(request)
    service = ModelService(db, tenant_id)
    
    model_uuid = uuid.UUID(model_id) if model_id else None
    deployments = service.list_deployments(model_id=model_uuid, skip=skip, limit=limit)
    return deployments
