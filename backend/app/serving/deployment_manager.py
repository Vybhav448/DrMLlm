"""Deployment manager for model serving"""
from typing import Dict, Optional
import httpx
import logging

from app.serving.vllm_backend import VLLMBackend
from app.serving.tensorrt_backend import TensorRTBackend
from app.serving.generic_backend import GenericMLBackend

logger = logging.getLogger(__name__)


class DeploymentManager:
    """Manages model deployments across different backends"""
    
    def __init__(self):
        self.vllm_backend = VLLMBackend()
        self.tensorrt_backend = TensorRTBackend()
        self.generic_backend = GenericMLBackend()
    
    def deploy(
        self,
        deployment_id: str,
        tenant_id: str,
        backend: str,
        model_path: str,
        config: Dict,
        replicas: int = 1,
        gpu_count: int = 0,
        cpu_cores: int = 2,
        memory_gb: int = 4,
    ) -> str:
        """Deploy a model to the specified backend"""
        deployment_config = {
            "deployment_id": deployment_id,
            "tenant_id": tenant_id,
            "model_path": model_path,
            "replicas": replicas,
            "gpu_count": gpu_count,
            "cpu_cores": cpu_cores,
            "memory_gb": memory_gb,
            **config,
        }
        
        if backend == "vllm":
            return self.vllm_backend.deploy(deployment_config)
        elif backend == "tensorrt_llm":
            return self.tensorrt_backend.deploy(deployment_config)
        elif backend == "generic_ml":
            return self.generic_backend.deploy(deployment_config)
        else:
            raise ValueError(f"Unknown backend: {backend}")
    
    def undeploy(self, deployment_id: str, backend: str):
        """Undeploy a model"""
        if backend == "vllm":
            return self.vllm_backend.undeploy(deployment_id)
        elif backend == "tensorrt_llm":
            return self.tensorrt_backend.undeploy(deployment_id)
        elif backend == "generic_ml":
            return self.generic_backend.undeploy(deployment_id)
        else:
            raise ValueError(f"Unknown backend: {backend}")
    
    def get_status(self, deployment_id: str, backend: str) -> Dict:
        """Get deployment status"""
        if backend == "vllm":
            return self.vllm_backend.get_status(deployment_id)
        elif backend == "tensorrt_llm":
            return self.tensorrt_backend.get_status(deployment_id)
        elif backend == "generic_ml":
            return self.generic_backend.get_status(deployment_id)
        else:
            raise ValueError(f"Unknown backend: {backend}")

    def forward_chat(self, backend: str, payload: Dict) -> Dict:
        """Forward chat completion requests to backend"""
        if backend == "vllm":
            return self.vllm_backend.forward_chat(payload)
        if backend == "tensorrt_llm":
            return self.tensorrt_backend.forward_chat(payload)
        raise ValueError(f"Chat not supported for backend: {backend}")

    def forward_completion(self, backend: str, payload: Dict) -> Dict:
        """Forward completion requests to backend"""
        if backend == "vllm":
            return self.vllm_backend.forward_completion(payload)
        if backend == "tensorrt_llm":
            return self.tensorrt_backend.forward_completion(payload)
        raise ValueError(f"Completion not supported for backend: {backend}")
