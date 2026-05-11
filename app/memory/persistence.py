from sqlalchemy import create_engine, Column, String, Integer, DateTime, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
from app.core.config import settings

Base = declarative_base()

class EpisodicMemory(Base):
    __tablename__ = 'episodic_memory'
    id = Column(Integer, primary_key=True)
    session_id = Column(String(100))
    task = Column(Text)
    reasoning_chain = Column(JSON)
    outcome = Column(Text)
    governance_score = Column(Integer)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class SemanticMetadata(Base):
    __tablename__ = 'semantic_metadata'
    id = Column(Integer, primary_key=True)
    vector_id = Column(String(100), unique=True)
    source = Column(String(255))
    tags = Column(JSON)
    trust_score = Column(Integer, default=100)

class GraphRelationship(Base):
    __tablename__ = 'graph_relationships'
    id = Column(Integer, primary_key=True)
    source = Column(String(255))
    relation = Column(String(100))
    target = Column(String(255))
    properties = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

engine = create_engine(f"sqlite:///{settings.SQLITE_DB_PATH}")
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
