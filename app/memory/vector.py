import chromadb
from typing import List, Dict, Any, Optional
import uuid
from app.core.config import settings

class VectorMemory:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)
        self.collection = self.client.get_or_create_collection(
            name="semantic_memory",
            metadata={"hnsw:space": "cosine"}
        )

    async def add_memory(self, text: str, metadata: Dict[str, Any], embeddings: List[float]):
        """Adds a memory chunk to the vector database."""
        mem_id = str(uuid.uuid4())
        self.collection.add(
            ids=[mem_id],
            embeddings=[embeddings],
            metadatas=[metadata],
            documents=[text]
        )
        return mem_id

    async def query_memory(self, query_embeddings: List[float], n_results: int = 5) -> List[Dict[str, Any]]:
        """Queries the vector database for similar memories."""
        results = self.collection.query(
            query_embeddings=[query_embeddings],
            n_results=n_results
        )
        
        memories = []
        if results["ids"]:
            for i in range(len(results["ids"][0])):
                memories.append({
                    "id": results["ids"][0][i],
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i]
                })
        return memories

vector_memory = VectorMemory()
