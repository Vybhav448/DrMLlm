"""Model registry and deployment service"""
from typing import Optional, List, BinaryIO
from sqlalchemy.orm import Session
import uuid
import hashlib
from pathlib import Path

from app.models.model import (
    Model,
    ModelVersion,
    ModelDeployment,
    ModelType,
    ModelFramework,
    ServingBackend,
    DeploymentStatus,
)
from app.core.storage import StorageManager
from app.serving.deployment_manager import DeploymentManager


class ModelService:
    """Service for model management"""
    
    def __init__(self, db: Session, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        self.storage = StorageManager()
        self.deployment_manager = DeploymentManager()
    
    def create_model(
        self,
        name: str,
        model_type: ModelType,
        framework: ModelFramework,
        project_id: Optional[uuid.UUID] = None,
        description: Optional[str] = None,
        base_model: Optional[str] = None,
        architecture: Optional[str] = None,
        parameters: Optional[int] = None,
        metadata: Optional[dict] = None,
    ) -> Model:
        """Create a new model in registry"""
        model = Model(
            id=uuid.uuid4(),
            tenant_id=uuid.UUID(self.tenant_id),
            project_id=project_id,
            name=name,
            description=description,
            model_type=model_type,
            framework=framework,
            base_model=base_model,
            architecture=architecture,
            parameters=parameters,
            meta=metadata or {},
        )
        
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model
    
    def upload_model_version(
        self,
        model_id: uuid.UUID,
        file_obj: BinaryIO,
        version: str = "latest",
        stage: str = "development",
        parent_version_id: Optional[uuid.UUID] = None,
        experiment_run_id: Optional[uuid.UUID] = None,
        training_job_id: Optional[uuid.UUID] = None,
        dataset_version_id: Optional[uuid.UUID] = None,
        tokenizer: Optional[str] = None,
        prompt_template: Optional[str] = None,
        lora_config: Optional[dict] = None,
        model_card: Optional[dict] = None,
    ) -> ModelVersion:
        """Upload a new version of a model"""
        model = self.db.query(Model).filter(
            Model.id == model_id,
            Model.tenant_id == uuid.UUID(self.tenant_id),
        ).first()
        
        if not model:
            raise ValueError("Model not found")
        
        # Generate storage path
        storage_path = f"models/{model_id}/{version}/{Path(file_obj.name).name if hasattr(file_obj, 'name') else 'model'}"
        
        # Calculate checksum
        file_obj.seek(0)
        content = file_obj.read()
        checksum = hashlib.sha256(content).hexdigest()
        size_bytes = len(content)
        
        # Upload to storage
        file_obj.seek(0)
        self.storage.upload_file(
            self.tenant_id,
            storage_path,
            file_obj,
        )
        
        # Create model version
        model_version = ModelVersion(
            id=uuid.uuid4(),
            tenant_id=uuid.UUID(self.tenant_id),
            model_id=model_id,
            version=version,
            storage_path=storage_path,
            checksum=checksum,
            size_bytes=size_bytes,
            parent_version_id=parent_version_id,
            experiment_run_id=experiment_run_id,
            training_job_id=training_job_id,
            dataset_version_id=dataset_version_id,
            tokenizer=tokenizer,
            prompt_template=prompt_template,
            lora_config=lora_config,
            stage=stage,
            model_card=model_card,
        )
        
        self.db.add(model_version)
        self.db.commit()
        self.db.refresh(model_version)
        return model_version
    
    def deploy_model(
        self,
        model_id: uuid.UUID,
        model_version_id: uuid.UUID,
        name: str,
        backend: ServingBackend,
        replicas: int = 1,
        gpu_count: int = 0,
        cpu_cores: int = 2,
        memory_gb: int = 4,
        config: Optional[dict] = None,
    ) -> ModelDeployment:
        """Deploy a model version"""
        model = self.db.query(Model).filter(
            Model.id == model_id,
            Model.tenant_id == uuid.UUID(self.tenant_id),
        ).first()
        
        if not model:
            raise ValueError("Model not found")
        
        model_version = self.db.query(ModelVersion).filter(
            ModelVersion.id == model_version_id,
            ModelVersion.model_id == model_id,
        ).first()
        
        if not model_version:
            raise ValueError("Model version not found")
        
        # Create deployment record
        deployment = ModelDeployment(
            id=uuid.uuid4(),
            tenant_id=uuid.UUID(self.tenant_id),
            model_id=model_id,
            model_version_id=model_version_id,
            name=name,
            backend=backend,
            replicas=replicas,
            gpu_count=gpu_count,
            cpu_cores=cpu_cores,
            memory_gb=memory_gb,
            config=config or {},
            status=DeploymentStatus.PENDING,
        )
        
        self.db.add(deployment)
        self.db.commit()
        self.db.refresh(deployment)
        
        # Deploy using deployment manager
        try:
            endpoint_url = self.deployment_manager.deploy(
                deployment_id=str(deployment.id),
                tenant_id=self.tenant_id,
                backend=backend.value,
                model_path=model_version.storage_path,
                config=deployment.config,
                replicas=replicas,
                gpu_count=gpu_count,
                cpu_cores=cpu_cores,
                memory_gb=memory_gb,
            )
            
            deployment.endpoint_url = endpoint_url
            deployment.status = DeploymentStatus.RUNNING
            self.db.commit()
        except Exception as e:
            deployment.status = DeploymentStatus.FAILED
            self.db.commit()
            raise
        
        return deployment
    
    def get_model(self, model_id: uuid.UUID) -> Optional[Model]:
        """Get model by ID"""
        return self.db.query(Model).filter(
            Model.id == model_id,
            Model.tenant_id == uuid.UUID(self.tenant_id),
        ).first()
    
    def list_models(
        self,
        project_id: Optional[uuid.UUID] = None,
        model_type: Optional[ModelType] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Model]:
        """List models"""
        query = self.db.query(Model).filter(
            Model.tenant_id == uuid.UUID(self.tenant_id),
        )
        
        if project_id:
            query = query.filter(Model.project_id == project_id)
        if model_type:
            query = query.filter(Model.model_type == model_type)
        
        return query.offset(skip).limit(limit).all()

    def list_model_versions(
        self, model_id: uuid.UUID, skip: int = 0, limit: int = 100
    ) -> List[ModelVersion]:
        """List versions for a model"""
        return self.db.query(ModelVersion).filter(
            ModelVersion.model_id == model_id,
            ModelVersion.tenant_id == uuid.UUID(self.tenant_id),
        ).offset(skip).limit(limit).all()
    
    def get_deployment(self, deployment_id: uuid.UUID) -> Optional[ModelDeployment]:
        """Get deployment by ID"""
        return self.db.query(ModelDeployment).filter(
            ModelDeployment.id == deployment_id,
            ModelDeployment.tenant_id == uuid.UUID(self.tenant_id),
        ).first()
    
    def list_deployments(
        self,
        model_id: Optional[uuid.UUID] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ModelDeployment]:
        """List deployments"""
        query = self.db.query(ModelDeployment).filter(
            ModelDeployment.tenant_id == uuid.UUID(self.tenant_id),
        )
        
        if model_id:
            query = query.filter(ModelDeployment.model_id == model_id)
        
        return query.offset(skip).limit(limit).all()
