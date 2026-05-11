import logging
from typing import List, Dict, Any, Optional
from .vector import vector_memory
from .persistence import SessionLocal, EpisodicMemory
from .graph import graph_memory
from app.models.router import model_router

logger = logging.getLogger(__name__)

class MemoryManager:
    def __init__(self):
        self.vector = vector_memory

    async def store_episodic(self, session_id: str, task: str, reasoning: List[str], outcome: str, score: int = 100):
        """Stores a workflow execution in episodic memory."""
        db = SessionLocal()
        try:
            memory = EpisodicMemory(
                session_id=session_id,
                task=task,
                reasoning_chain=reasoning,
                outcome=outcome,
                governance_score=score
            )
            db.add(memory)
            db.commit()
            logger.info(f"Episodic memory stored for session {session_id}")
        finally:
            db.close()

    async def store_semantic(self, text: str, source: str, tags: List[str] = None):
        """Processes text into embeddings and stores in semantic memory."""
        embeddings = await model_router.get_embeddings(text)
        metadata = {
            "source": source,
            "tags": ",".join(tags) if tags else "",
            "timestamp": str(logging.time.time())
        }
        await self.vector.add_memory(text, metadata, embeddings)
        logger.info(f"Semantic memory stored from source: {source}")

    async def retrieve_context(self, query: str, n: int = 3) -> str:
        """Retrieves relevant semantic and graph context for a query."""
        embeddings = await model_router.get_embeddings(query)
        memories = await self.vector.query_memory(embeddings, n_results=n)
        
        # 1. Retrieve Graph Context
        keywords = query.split()
        graph_parts = []
        for word in keywords:
            if len(word) > 4:
                rels = await graph_memory.query_relationships(word)
                for r in rels:
                    graph_parts.append(f"({r.get('source', word)})--[{r['relation']}]->({r['target']})")
        
        context_parts = []
        for m in memories:
            context_parts.append(f"[Semantic] {m['document']}")
            
        if graph_parts:
            context_parts.append("[Graph Relationships] " + " | ".join(set(graph_parts)))
        
        return "\n---\n".join(context_parts)

    async def retrieve_experiences(self, query: str, limit: int = 2) -> List[Dict[str, Any]]:
        """Retrieves successful past experiences (Episodic Memory) to enable self-evolution."""
        db = SessionLocal()
        try:
            # Look for similar tasks with high governance scores
            keywords = [k for k in query.split() if len(k) > 3]
            if not keywords:
                return []
                
            experiences = db.query(EpisodicMemory).filter(
                EpisodicMemory.governance_score >= 80
            ).all()
            
            # Simple keyword matching for demo; in production use embeddings
            matches = []
            for e in experiences:
                if any(k.lower() in e.task.lower() for k in keywords):
                    matches.append({
                        "task": e.task,
                        "reasoning": e.reasoning_chain,
                        "outcome": e.outcome
                    })
                    if len(matches) >= limit: break
            
            return matches
        finally:
            db.close()

memory_manager = MemoryManager()
