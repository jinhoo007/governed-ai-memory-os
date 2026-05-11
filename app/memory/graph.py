import logging
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase
from app.core.config import settings
from .persistence import SessionLocal, GraphRelationship
import json

logger = logging.getLogger(__name__)

class GraphMemory:
    def __init__(self):
        self.use_neo4j = False
        try:
            # Try to connect to Neo4j if configured
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI, 
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            self.driver.verify_connectivity()
            self.use_neo4j = True
            logger.info("Connected to Neo4j for procedural memory.")
        except Exception:
            logger.warning("Neo4j not reachable. Falling back to Lite Graph (Relational).")
            self.driver = None

    async def add_relationship(self, source: str, relation: str, target: str, properties: Dict[str, Any] = None):
        """Adds a relationship between two entities."""
        if self.use_neo4j:
            with self.driver.session() as session:
                session.execute_write(self._create_rel, source, relation, target, properties or {})
        else:
            # For Lite Mode, we store in SQLite
            db = SessionLocal()
            try:
                rel = GraphRelationship(
                    source=source,
                    relation=relation,
                    target=target,
                    properties=properties or {}
                )
                db.add(rel)
                db.commit()
                logger.info(f"[LiteGraph] Relationship stored in SQLite: ({source})-[{relation}]->({target})")
            except Exception as e:
                logger.error(f"Failed to store LiteGraph relationship: {str(e)}")
            finally:
                db.close()

    @staticmethod
    def _create_rel(tx, source, relation, target, props):
        query = (
            "MERGE (a:Entity {name: $source}) "
            "MERGE (b:Entity {name: $target}) "
            "MERGE (a)-[r:RELATION {type: $relation}]->(b) "
            "SET r += $props"
        )
        tx.run(query, source=source, target=target, relation=relation, props=props)

    async def query_relationships(self, entity_name: str) -> List[Dict[str, Any]]:
        """Queries relationships for a given entity."""
        if self.use_neo4j:
            with self.driver.session() as session:
                return session.execute_read(self._get_rels, entity_name)
        
        # SQLite Lite Mode query
        db = SessionLocal()
        try:
            rels = db.query(GraphRelationship).filter(
                (GraphRelationship.source == entity_name) | (GraphRelationship.target == entity_name)
            ).all()
            return [{"source": r.source, "relation": r.relation, "target": r.target} for r in rels]
        finally:
            db.close()

    @staticmethod
    def _get_rels(tx, name):
        query = "MATCH (a:Entity {name: $name})-[r]->(b) RETURN b.name as target, type(r) as relation"
        result = tx.run(query, name=name)
        return [{"target": record["target"], "relation": record["relation"]} for record in result]

graph_memory = GraphMemory()
