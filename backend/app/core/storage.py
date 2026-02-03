"""Storage management for multi-tenant object storage"""
from typing import Optional, BinaryIO
import boto3
from botocore.exceptions import ClientError
from minio import Minio
from minio.error import S3Error
import io

from app.core.config import settings


class StorageManager:
    """Manages object storage with tenant isolation"""
    
    def __init__(self):
        if settings.S3_USE_SSL:
            self.endpoint_url = f"https://{settings.S3_ENDPOINT}"
        else:
            self.endpoint_url = f"http://{settings.S3_ENDPOINT}"
        
        self.client = boto3.client(
            "s3",
            endpoint_url=self.endpoint_url,
            aws_access_key_id=settings.S3_ACCESS_KEY,
            aws_secret_access_key=settings.S3_SECRET_KEY,
            region_name=settings.S3_REGION,
        )
        
        # Also initialize MinIO client for compatibility
        self.minio_client = Minio(
            settings.S3_ENDPOINT,
            access_key=settings.S3_ACCESS_KEY,
            secret_key=settings.S3_SECRET_KEY,
            secure=settings.S3_USE_SSL,
        )
    
    def create_tenant_bucket(self, tenant_id: str):
        """Create a bucket for a tenant"""
        bucket_name = f"{settings.S3_BUCKET_PREFIX}-{tenant_id}"
        try:
            self.client.create_bucket(Bucket=bucket_name)
        except ClientError as e:
            if e.response["Error"]["Code"] != "BucketAlreadyOwnedByYou":
                raise
    
    def get_tenant_bucket(self, tenant_id: str) -> str:
        """Get bucket name for tenant"""
        return f"{settings.S3_BUCKET_PREFIX}-{tenant_id}"
    
    def upload_file(
        self,
        tenant_id: str,
        key: str,
        file_obj: BinaryIO,
        content_type: Optional[str] = None,
    ) -> str:
        """Upload a file to tenant bucket"""
        bucket_name = self.get_tenant_bucket(tenant_id)
        self.client.upload_fileobj(
            file_obj,
            bucket_name,
            key,
            ExtraArgs={"ContentType": content_type} if content_type else {},
        )
        return f"s3://{bucket_name}/{key}"
    
    def download_file(self, tenant_id: str, key: str) -> bytes:
        """Download a file from tenant bucket"""
        bucket_name = self.get_tenant_bucket(tenant_id)
        obj = self.client.get_object(Bucket=bucket_name, Key=key)
        return obj["Body"].read()
    
    def delete_file(self, tenant_id: str, key: str):
        """Delete a file from tenant bucket"""
        bucket_name = self.get_tenant_bucket(tenant_id)
        self.client.delete_object(Bucket=bucket_name, Key=key)
    
    def list_files(self, tenant_id: str, prefix: str = "") -> list:
        """List files in tenant bucket"""
        bucket_name = self.get_tenant_bucket(tenant_id)
        response = self.client.list_objects_v2(Bucket=bucket_name, Prefix=prefix)
        return response.get("Contents", [])
    
    def get_presigned_url(self, tenant_id: str, key: str, expiration: int = 3600) -> str:
        """Generate a presigned URL for file access"""
        bucket_name = self.get_tenant_bucket(tenant_id)
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket_name, "Key": key},
            ExpiresIn=expiration,
        )
