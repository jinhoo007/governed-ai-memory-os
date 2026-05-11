import logging
from typing import Any, Dict, List, Optional
from app.core.config import settings
from .ollama import OllamaClient

logger = logging.getLogger(__name__)

class ModelRouter:
    def __init__(self):
        self.ollama = OllamaClient()
        self.current_config = settings.current_profile

    async def get_response(self, prompt: str, system_prompt: str = "", complexity: str = "normal", **kwargs) -> str:
        """Routes the request to the appropriate model based on complexity and hardware profile."""
        model = self.current_config["primary_model"]
        
        # If complexity is high and we are in LITE mode, we might want to warn or use a slightly better model if available
        # For now, we stay within the profile
        
        logger.info(f"Routing request to model: {model} (Profile: {settings.HARDWARE_INFO['profile']})")
        
        response = await self.ollama.generate(
            model=model,
            prompt=prompt,
            system=system_prompt,
            options={
                "num_ctx": self.current_config["context_window"],
                "temperature": kwargs.get("temperature", 0.7)
            }
        )
        return response.get("response", "")

    async def get_embeddings(self, text: str) -> List[float]:
        model = self.current_config["embedding_model"]
        return await self.ollama.embeddings(model=model, prompt=text)

model_router = ModelRouter()
