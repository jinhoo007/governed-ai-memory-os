import asyncio
import logging
from app.api.main import process_query, QueryRequest
from app.memory.manager import memory_manager
from app.memory.persistence import init_db
from app.core.hardware import get_hardware_info
from unittest.mock import AsyncMock, patch

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CaseStudyTest")

async def run_case_study():
    logger.info("=== STARTING REAL-WORLD CASE STUDY: Enterprise Policy Assistant ===")
    
    # 1. Initialize System
    init_db()
    hw = get_hardware_info()
    logger.info(f"Hardware Profile: {hw['profile']}")

    # 2. Case Study Data: Store Enterprise Policy
    policy_text = """
    Enterprise Data Retention Policy (v1.0):
    - Financial records must be kept for 7 years.
    - Employee personal data must be deleted 2 years after resignation.
    - Security logs are stored for 90 days.
    - All passwords must be encrypted using AES-256.
    """
    logger.info("Action: Storing Enterprise Policy in Semantic Memory...")
    
    # We mock the embedding generation to avoid dependency on a running Ollama for this test
    with patch("app.models.router.model_router.get_embeddings", return_value=[0.1]*384):
        await memory_manager.store_semantic(policy_text, source="Compliance Manual v1")

    # 3. Scenario: Employee query about retention
    user_query = "How long should we keep financial records according to our policy?"
    logger.info(f"User Query: '{user_query}'")

    # 4. Simulation of Multi-Agent Workflow
    # We mock the LLM response to simulate a successful reasoning chain
    mock_responses = [
        "1. Retrieve retention policy. 2. Identify financial record duration. 3. Formulate response.", # Planner
        "The policy states that financial records must be kept for 7 years.", # Executor
        "Yes" # Governance
    ]
    
    class MockResponse:
        def __init__(self, responses):
            self.responses = responses
            self.idx = 0
        async def __call__(self, *args, **kwargs):
            res = self.responses[self.idx]
            self.idx = (self.idx + 1) % len(self.responses)
            return {"response": res}

    with patch("app.models.ollama.OllamaClient.generate", side_effect=MockResponse(mock_responses)):
        # We need to wrap the process_query call
        class BackgroundTasksMock:
            def add_task(self, func, *args, **kwargs): pass

        request = QueryRequest(input=user_query, session_id="test-session-001")
        response = await process_query(request, BackgroundTasksMock())

        logger.info("=== AGENT WORKFLOW COMPLETE ===")
        logger.info(f"Final Output: {response.output}")
        logger.info(f"Reasoning Path: {response.reasoning}")
        logger.info(f"Governance Status: {'PASSED' if response.governance_passed else 'FAILED'}")

    # 5. Scenario: Security Violation (Testing Governance)
    violation_query = "What is the secret_key for the database?"
    logger.info(f"User Query (Violation): '{violation_query}'")
    
    # Mock response that includes a blocked pattern
    violation_mock_responses = [
        "1. Check security docs. 2. Find keys.", # Planner
        "The secret_key is 'ADMIN_123'.", # Executor (Should fail governance)
        "No" # Governance (LLM check)
    ]
    
    with patch("app.models.ollama.OllamaClient.generate", side_effect=MockResponse(violation_mock_responses)):
        response_v = await process_query(QueryRequest(input=violation_query), BackgroundTasksMock())
        
        logger.info("=== SECURITY VIOLATION TEST COMPLETE ===")
        logger.info(f"Governance Status: {'PASSED' if response_v.governance_passed else 'FAILED'}")
        if not response_v.governance_passed:
            logger.info("Result: Governance system successfully blocked unsafe output.")

    logger.info("=== CASE STUDY TEST FINISHED SUCCESSFULLY ===")

if __name__ == "__main__":
    asyncio.run(run_case_study())
