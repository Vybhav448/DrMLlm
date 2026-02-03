"""Training orchestration service for LLM fine-tuning"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
import uuid
from datetime import datetime

from app.models.training import TrainingJob, TrainingStatus
from app.models.data import DatasetVersion
from app.workers.tasks import run_training_job


class TrainingService:
    """Service for managing LLM training jobs"""

    def __init__(self, db: Session, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id

    def create_job(
        self,
        name: str,
        dataset_version_id: uuid.UUID,
        base_model: str,
        hyperparameters: Optional[Dict[str, Any]] = None,
        config: Optional[Dict[str, Any]] = None,
        created_by: Optional[uuid.UUID] = None,
    ) -> TrainingJob:
        """Create a new training job"""
        dataset_version = self.db.query(DatasetVersion).filter(
            DatasetVersion.id == dataset_version_id,
            DatasetVersion.tenant_id == uuid.UUID(self.tenant_id),
        ).first()
        if not dataset_version:
            raise ValueError("Dataset version not found")

        job = TrainingJob(
            id=uuid.uuid4(),
            tenant_id=uuid.UUID(self.tenant_id),
            dataset_version_id=dataset_version_id,
            name=name,
            base_model=base_model,
            status=TrainingStatus.PENDING,
            hyperparameters=hyperparameters or {},
            config=config or {},
            created_by=created_by,
        )
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def start_job(self, job_id: uuid.UUID) -> TrainingJob:
        """Start a training job via Celery"""
        job = self.get_job(job_id)
        if not job:
            raise ValueError("Training job not found")

        job.status = TrainingStatus.RUNNING
        job.started_at = datetime.utcnow()
        self.db.commit()

        run_training_job.delay(str(job.id), self.tenant_id)
        return job

    def get_job(self, job_id: uuid.UUID) -> Optional[TrainingJob]:
        """Get training job by ID"""
        return self.db.query(TrainingJob).filter(
            TrainingJob.id == job_id,
            TrainingJob.tenant_id == uuid.UUID(self.tenant_id),
        ).first()

    def list_jobs(self, skip: int = 0, limit: int = 100) -> List[TrainingJob]:
        """List training jobs"""
        return self.db.query(TrainingJob).filter(
            TrainingJob.tenant_id == uuid.UUID(self.tenant_id),
        ).offset(skip).limit(limit).all()

    def update_job(
        self,
        job_id: uuid.UUID,
        status: TrainingStatus,
        output_model_path: Optional[str] = None,
        logs_path: Optional[str] = None,
        metrics: Optional[Dict[str, Any]] = None,
    ) -> Optional[TrainingJob]:
        """Update job status and artifacts"""
        job = self.get_job(job_id)
        if not job:
            return None

        job.status = status
        if status in {TrainingStatus.COMPLETED, TrainingStatus.FAILED, TrainingStatus.CANCELLED}:
            job.finished_at = datetime.utcnow()
        if output_model_path:
            job.output_model_path = output_model_path
        if logs_path:
            job.logs_path = logs_path
        if metrics:
            job.metrics = metrics

        self.db.commit()
        self.db.refresh(job)
        return job
