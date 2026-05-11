import httpx
import json
import logging
from typing import AsyncGenerator, Dict, Any, List, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url

    async def generate(self, model: str, prompt: str, system: str = "", stream: bool = False, **kwargs) -> Any:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "system": system,
            "stream": stream,
            "options": kwargs.get("options", {})
        }
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                if stream:
                    return self._stream_response(client, url, payload)
                else:
                    response = await client.post(url, json=payload)
                    response.raise_for_status()
                    return response.json()
        except httpx.ConnectError:
            logger.error("Failed to connect to Ollama. Ensure Ollama is running.")
            return {"response": "Error: Local AI engine (Ollama) is not reachable."}
        except Exception as e:
            logger.error(f"Ollama Error: {str(e)}")
            return {"response": f"Error: {str(e)}"}

    async def _stream_response(self, client: httpx.AsyncClient, url: str, payload: Dict[str, Any]) -> AsyncGenerator[str, None]:
        async with client.stream("POST", url, json=payload) as response:
            async for line in response.aiter_lines():
                if line:
                    chunk = json.loads(line)
                    if "response" in chunk:
                        yield chunk["response"]
                    if chunk.get("done"):
                        break

    async def chat(self, model: str, messages: List[Dict[str, str]], stream: bool = False, **kwargs) -> Any:
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "options": kwargs.get("options", {})
        }
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                if stream:
                    return self._stream_chat_response(client, url, payload)
                else:
                    response = await client.post(url, json=payload)
                    response.raise_for_status()
                    return response.json()
        except httpx.ConnectError:
            logger.error("Failed to connect to Ollama (Chat). Ensure Ollama is running.")
            return {"message": {"content": "Error: Local AI engine (Ollama) is not reachable."}}
        except Exception as e:
            logger.error(f"Ollama Chat Error: {str(e)}")
            return {"message": {"content": f"Error: {str(e)}"}}

    async def _stream_chat_response(self, client: httpx.AsyncClient, url: str, payload: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        async with client.stream("POST", url, json=payload) as response:
            async for line in response.aiter_lines():
                if line:
                    chunk = json.loads(line)
                    yield chunk
                    if chunk.get("done"):
                        break

    async def embeddings(self, model: str, prompt: str) -> List[float]:
        url = f"{self.base_url}/api/embeddings"
        payload = {"model": model, "prompt": prompt}
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()["embedding"]
