"""Generic ML serving backend"""
from typing import Dict, Any
import httpx
import logging
import joblib
import pickle
import io
from pathlib import Path

from app.core.config import settings
from app.core.storage import StorageManager

logger = logging.getLogger(__name__)


class GenericMLBackend:
    """Generic ML backend for traditional ML models"""
    
    def __init__(self):
        self.base_url = f"http://localhost:{settings.GENERIC_ML_PORT}"
        self.storage = StorageManager()
        self.loaded_models: Dict[str, Any] = {}
    
    def deploy(self, config: Dict) -> str:
        """Deploy a model using generic ML backend"""
        deployment_id = config["deployment_id"]
        tenant_id = config["tenant_id"]
        model_path = config["model_path"]
        
        # Load model from storage
        model_data = self.storage.download_file(tenant_id, model_path)
        
        # Determine model format and load
        # This is simplified - in production, would support multiple formats
        try:
            model = joblib.load(io.BytesIO(model_data))
        except:
            try:
                model = pickle.loads(model_data)
            except:
                raise ValueError("Unsupported model format")
        
        # Store loaded model
        self.loaded_models[deployment_id] = model
        
        endpoint_url = f"{self.base_url}/predict/{deployment_id}"
        
        logger.info(f"Deployed model {model_path} to generic ML backend: {endpoint_url}")
        
        return endpoint_url
    
    def undeploy(self, deployment_id: str):
        """Undeploy a model"""
        if deployment_id in self.loaded_models:
            del self.loaded_models[deployment_id]
        logger.info(f"Undeployed model {deployment_id} from generic ML backend")
    
    def get_status(self, deployment_id: str) -> Dict:
        """Get deployment status"""
        if deployment_id in self.loaded_models:
            return {"status": "running", "model_loaded": True}
        return {"status": "not_found", "model_loaded": False}
    
    def predict(self, deployment_id: str, data: Any) -> Dict:
        """Make a prediction using generic ML model"""
        if deployment_id not in self.loaded_models:
            raise ValueError(f"Model {deployment_id} not deployed")
        
        model = self.loaded_models[deployment_id]
        prediction = model.predict(data)
        
        return {"prediction": prediction.tolist() if hasattr(prediction, "tolist") else prediction}
