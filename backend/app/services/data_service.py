"""Data ingestion and versioning service"""
from typing import Optional, List, BinaryIO, Tuple, Any, Dict
from sqlalchemy.orm import Session
import uuid
import hashlib
from pathlib import Path
import io
import json
import pandas as pd

from app.models.data import Dataset, DatasetVersion, DataFormat
from app.core.storage import StorageManager
from app.core.config import settings


class DataService:
    """Service for data management"""
    
    def __init__(self, db: Session, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        self.storage = StorageManager()
    
    def create_dataset(
        self,
        name: str,
        project_id: Optional[uuid.UUID],
        description: Optional[str] = None,
        format: DataFormat = DataFormat.CSV,
        metadata: Optional[dict] = None,
        llm_schema: Optional[dict] = None,
        llm_config: Optional[dict] = None,
    ) -> Dataset:
        """Create a new dataset"""
        dataset_id = uuid.uuid4()
        dataset = Dataset(
            id=dataset_id,
            tenant_id=uuid.UUID(self.tenant_id),
            project_id=project_id,
            name=name,
            description=description,
            format=format,
            storage_path=f"datasets/{dataset_id}",
            storage_bucket=self.storage.get_tenant_bucket(self.tenant_id),
            meta=metadata or {},
            llm_schema=llm_schema,
            llm_config=llm_config or {},
        )
        
        self.db.add(dataset)
        self.db.commit()
        self.db.refresh(dataset)
        return dataset
    
    def upload_dataset_version(
        self,
        dataset_id: uuid.UUID,
        file_obj: BinaryIO,
        version: str = "latest",
        commit_message: Optional[str] = None,
        parent_version_id: Optional[uuid.UUID] = None,
    ) -> DatasetVersion:
        """Upload a new version of a dataset"""
        dataset = self.db.query(Dataset).filter(
            Dataset.id == dataset_id,
            Dataset.tenant_id == uuid.UUID(self.tenant_id),
        ).first()
        
        if not dataset:
            raise ValueError("Dataset not found")
        
        # Generate storage path
        storage_path = f"datasets/{dataset_id}/{version}/{Path(file_obj.name).name if hasattr(file_obj, 'name') else 'data'}"
        
        # Calculate checksum and infer schema/preview stats
        file_obj.seek(0)
        content = file_obj.read()
        checksum = hashlib.sha256(content).hexdigest()
        size_bytes = len(content)
        schema, row_count, llm_stats = self._infer_schema_and_stats(dataset.format, content)
        
        # Upload to storage
        file_obj.seek(0)
        self.storage.upload_file(
            self.tenant_id,
            storage_path,
            file_obj,
        )
        
        # Create dataset version
        dataset_version = DatasetVersion(
            id=uuid.uuid4(),
            tenant_id=uuid.UUID(self.tenant_id),
            dataset_id=dataset_id,
            version=version,
            storage_path=storage_path,
            size_bytes=size_bytes,
            row_count=row_count,
            checksum=checksum,
            llm_stats=llm_stats,
            parent_version_id=parent_version_id,
            commit_message=commit_message,
        )
        
        self.db.add(dataset_version)
        
        # Update dataset
        dataset.storage_path = storage_path
        dataset.size_bytes = size_bytes
        dataset.row_count = row_count
        if schema:
            dataset.schema = schema
        
        self.db.commit()
        self.db.refresh(dataset_version)
        return dataset_version

    def preview_dataset_version(self, version_id: uuid.UUID, limit: int = 10) -> Dict[str, Any]:
        """Preview dataset version (first N rows)"""
        version = self.get_dataset_version(version_id)
        if not version:
            raise ValueError("Dataset version not found")
        dataset = self.get_dataset(version.dataset_id)
        if not dataset:
            raise ValueError("Dataset not found")

        content = self.storage.download_file(self.tenant_id, version.storage_path)
        rows = self._extract_preview_rows(dataset.format, content, limit)
        return {
            "dataset_id": str(dataset.id),
            "version_id": str(version.id),
            "format": dataset.format.value,
            "rows": rows,
        }

    def _infer_schema_and_stats(
        self, data_format: DataFormat, content: bytes
    ) -> Tuple[Dict[str, Any], Optional[int], Dict[str, Any]]:
        """Infer schema and lightweight stats for preview/validation."""
        schema: Dict[str, Any] = {}
        row_count: Optional[int] = None
        llm_stats: Dict[str, Any] = {}

        try:
            if data_format == DataFormat.CSV:
                df = pd.read_csv(io.BytesIO(content), nrows=1000)
                schema = {"columns": [{"name": c, "dtype": str(t)} for c, t in df.dtypes.items()]}
                row_count = len(df)
            elif data_format == DataFormat.JSON:
                df = pd.read_json(io.BytesIO(content), lines=True)
                schema = {"columns": [{"name": c, "dtype": str(t)} for c, t in df.dtypes.items()]}
                row_count = len(df)
            elif data_format == DataFormat.TEXT:
                text = content.decode("utf-8", errors="ignore")
                lines = text.splitlines()
                row_count = len(lines)
                token_counts = [len(line.split()) for line in lines[:1000]]
                if token_counts:
                    llm_stats = {
                        "avg_tokens": sum(token_counts) / len(token_counts),
                        "max_tokens": max(token_counts),
                    }
        except Exception:
            # If inference fails, proceed with empty schema
            pass

        return schema, row_count, llm_stats

    def _extract_preview_rows(
        self, data_format: DataFormat, content: bytes, limit: int
    ) -> List[Any]:
        """Extract preview rows from content."""
        try:
            if data_format == DataFormat.CSV:
                df = pd.read_csv(io.BytesIO(content), nrows=limit)
                return df.to_dict(orient="records")
            if data_format == DataFormat.JSON:
                df = pd.read_json(io.BytesIO(content), lines=True)
                return df.head(limit).to_dict(orient="records")
            if data_format == DataFormat.TEXT:
                text = content.decode("utf-8", errors="ignore")
                return text.splitlines()[:limit]
        except Exception:
            return []
        return []
    
    def get_dataset(self, dataset_id: uuid.UUID) -> Optional[Dataset]:
        """Get dataset by ID"""
        return self.db.query(Dataset).filter(
            Dataset.id == dataset_id,
            Dataset.tenant_id == uuid.UUID(self.tenant_id),
        ).first()
    
    def list_datasets(
        self,
        project_id: Optional[uuid.UUID] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Dataset]:
        """List datasets"""
        query = self.db.query(Dataset).filter(
            Dataset.tenant_id == uuid.UUID(self.tenant_id),
        )
        
        if project_id:
            query = query.filter(Dataset.project_id == project_id)
        
        return query.offset(skip).limit(limit).all()
    
    def get_dataset_version(self, version_id: uuid.UUID) -> Optional[DatasetVersion]:
        """Get dataset version by ID"""
        return self.db.query(DatasetVersion).join(Dataset).filter(
            DatasetVersion.id == version_id,
            Dataset.tenant_id == uuid.UUID(self.tenant_id),
        ).first()

    def list_dataset_versions(
        self, dataset_id: uuid.UUID, skip: int = 0, limit: int = 100
    ) -> List[DatasetVersion]:
        """List dataset versions for a dataset"""
        return self.db.query(DatasetVersion).filter(
            DatasetVersion.dataset_id == dataset_id,
            DatasetVersion.tenant_id == uuid.UUID(self.tenant_id),
        ).offset(skip).limit(limit).all()
    
    def download_dataset_version(self, version_id: uuid.UUID) -> bytes:
        """Download dataset version"""
        version = self.get_dataset_version(version_id)
        if not version:
            raise ValueError("Dataset version not found")
        
        return self.storage.download_file(self.tenant_id, version.storage_path)
