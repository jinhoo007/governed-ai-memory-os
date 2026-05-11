from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Dict, Any
import yaml
import os
from .hardware import get_hardware_info

class Settings(BaseSettings):
    APP_NAME: str = "Governed AI Memory OS"
    DEBUG: bool = False
    
    # Database URLs
    CHROMA_DB_PATH: str = "./data/chroma"
    SQLITE_DB_PATH: str = "./data/episodic.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"
    
    # Hardware Profile
    HARDWARE_INFO: Dict[str, Any] = Field(default_factory=get_hardware_info)
    
    # Load Model Mappings from YAML
    @property
    def model_config_data(self) -> Dict[str, Any]:
        config_path = os.path.join(os.getcwd(), "config", "settings.yaml")
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        return {}

    @property
    def MODEL_PROFILES(self) -> Dict[str, Any]:
        return self.model_config_data.get("model_profiles", {
            "LITE": {"primary_model": "phi3:mini", "embedding_model": "all-minilm", "context_window": 4096}
        })

    @property
    def current_profile(self) -> Dict[str, Any]:
        profile_name = self.HARDWARE_INFO["profile"]
        return self.MODEL_PROFILES.get(profile_name, self.MODEL_PROFILES["LITE"])

    class Config:
        env_file = ".env"

settings = Settings()
