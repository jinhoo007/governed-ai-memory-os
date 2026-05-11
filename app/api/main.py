from fastapi import FastAPI, HTTPException, BackgroundTasks, File, UploadFile
from pydantic import BaseModel
from typing import List, Optional
from app.agents.graph import agent_executor
from app.memory.manager import memory_manager
from app.memory.persistence import init_db
from app.monitoring.tracing import tracer
from app.core.processors import file_processor
import uuid
import logging
import time
import traceback

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Governed AI Memory OS")

class QueryRequest(BaseModel):
    input: str
    session_id: Optional[str] = None

class URLRequest(BaseModel):
    url: str
    tags: Optional[str] = None

class QueryResponse(BaseModel):
    session_id: str
    output: str
    reasoning: List[str]
    governance_passed: bool

@app.on_event("startup")
async def startup_event():
    init_db()
    logger.info("Database initialized.")

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest, background_tasks: BackgroundTasks):
    session_id = request.session_id or str(uuid.uuid4())
    
    # Initialize state
    initial_state = {
        "input": request.input,
        "plan": [],
        "context": "",
        "reasoning": [],
        "output": "",
        "governance_passed": False,
        "hallucination_score": 0.0,
        "hallucination_reason": "",
        "experiences": [],
        "iteration": 0
    }
    
    start_time = time.time()
    try:
        # Execute agent graph
        result = await agent_executor.ainvoke(initial_state)
        latency = time.time() - start_time
        
        # Log trace
        tracer.log_workflow(
            session_id=session_id,
            input_text=request.input,
            reasoning=result["reasoning"],
            outcome=result["output"],
            latency=latency
        )
        
        # Store episodic memory in background
        background_tasks.add_task(
            memory_manager.store_episodic,
            session_id=session_id,
            task=request.input,
            reasoning=result["reasoning"],
            outcome=result["output"],
            score=100 if result["governance_passed"] else 0
        )
        
        return QueryResponse(
            session_id=session_id,
            output=result["output"],
            reasoning=result["reasoning"],
            governance_passed=result["governance_passed"]
        )
    except Exception as e:
        traceback.print_exc()
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/memory/semantic")
async def add_semantic_memory(text: str, source: str, tags: Optional[List[str]] = None):
    try:
        await memory_manager.store_semantic(text, source, tags)
        return {"status": "success", "message": "Memory stored."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), tags: Optional[str] = None):
    content = await file.read()
    text = ""
    
    if file.filename.endswith(".pdf"):
        text = file_processor.extract_text_from_pdf(content)
    elif file.filename.endswith((".png", ".jpg", ".jpeg")):
        text = file_processor.extract_text_from_image(content)
    else:
        text = content.decode("utf-8", errors="ignore")
        
    if not text:
        raise HTTPException(status_code=400, detail="Could not extract text from file.")
        
    tag_list = tags.split(",") if tags else []
    await memory_manager.store_semantic(text, source=file.filename, tags=tag_list)
    
    return {"status": "success", "filename": file.filename, "extracted_text_length": len(text)}

@app.post("/ingest-url")
async def ingest_url(request: URLRequest):
    text = await file_processor.extract_from_url(request.url)
    
    if not text:
        raise HTTPException(status_code=400, detail="Could not extract text from URL.")
        
    tag_list = request.tags.split(",") if request.tags else ["web-extraction"]
    await memory_manager.store_semantic(text, source=request.url, tags=tag_list)
    
    return {"status": "success", "url": request.url, "extracted_text_length": len(text)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
