import logging
import time
from typing import Dict, Any, List
import json

# Setup structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(name)s | %(message)s'
)
logger = logging.getLogger("AI-OS-Tracer")

class TraceLogger:
    @staticmethod
    def log_workflow(session_id: str, input_text: str, reasoning: List[str], outcome: str, latency: float):
        """Logs a complete workflow execution trace."""
        trace = {
            "session_id": session_id,
            "timestamp": time.time(),
            "input": input_text,
            "reasoning": reasoning,
            "outcome_length": len(outcome),
            "latency_ms": round(latency * 1000, 2)
        }
        logger.info(f"WORKFLOW_TRACE: {json.dumps(trace)}")

    @staticmethod
    def log_memory_access(memory_type: str, action: str, success: bool):
        """Logs memory retrieval/storage actions."""
        logger.info(f"MEMORY_TRACE: Type={memory_type} | Action={action} | Success={success}")

tracer = TraceLogger()
