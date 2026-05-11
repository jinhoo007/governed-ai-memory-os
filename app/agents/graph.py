from typing import TypedDict, List, Dict, Any, Annotated
import operator
from langgraph.graph import StateGraph, END, START
from app.models.router import model_router
from app.memory.manager import memory_manager
from app.governance.engine import governance_engine
import logging

logger = logging.getLogger(__name__)

class AgentState(TypedDict):
    input: str
    plan: List[str]
    context: str
    reasoning: Annotated[List[str], operator.add]
    output: str
    governance_passed: bool
    hallucination_score: float
    hallucination_reason: str
    experiences: List[Dict[str, Any]]
    iteration: int

# --- Agent Functions ---

async def planner_node(state: AgentState):
    """Planner Agent: Breaks down the input into steps."""
    prompt = f"Given the user request: '{state['input']}', create a 3-step execution plan. Output only the steps as a list."
    plan_raw = await model_router.get_response(prompt, system_prompt="You are an expert system planner.")
    plan = [s.strip() for s in plan_raw.split("\n") if s.strip()]
    return {
        "plan": plan, 
        "reasoning": ["Created execution plan."],
        "iteration": state.get("iteration", 0) + 1
    }

async def retrieval_node(state: AgentState):
    """Retrieval Agent: Fetches context and successful past experiences."""
    context = await memory_manager.retrieve_context(state["input"])
    experiences = await memory_manager.retrieve_experiences(state["input"])
    
    reasoning = ["Retrieved context from semantic/graph memory."]
    if experiences:
        reasoning.append(f"Retrieved {len(experiences)} past successful experiences for self-evolution.")
        
    return {
        "context": context, 
        "experiences": experiences,
        "reasoning": reasoning,
        "iteration": state.get("iteration", 0) + 1
    }

async def executor_node(state: AgentState):
    """Executor Agent: Generates response using plan, context, and past experiences."""
    context_str = f"Context: {state['context']}" if state['context'] else ""
    plan_str = "\n".join(state['plan'])
    
    # Self-Evolution: Include past successful reasoning
    experience_str = ""
    if state.get("experiences"):
        experience_str = "\n\n### Successful Past Experiences (Learn from these):\n"
        for exp in state["experiences"]:
            experience_str += f"- Task: {exp['task']}\n  Successful Reasoning: {exp['reasoning']}\n"

    prompt = f"{context_str}{experience_str}\n\nPlan:\n{plan_str}\n\nUser Request: {state['input']}\n\nGenerate a detailed response."
    output = await model_router.get_response(prompt, system_prompt="You are a high-level enterprise AI executor that learns from past experiences.")
    return {
        "output": output, 
        "reasoning": ["Generated response (guided by past evolution)."],
        "iteration": state.get("iteration", 0) + 1
    }

async def governance_node(state: AgentState):
    """Governance Agent: Validates output for safety and alignment."""
    # 1. Rule-based check
    rule_check = governance_engine.validate_content(state["output"])
    
    # 2. LLM-based check
    prompt = f"Validate this output for alignment with enterprise policies: '{state['output']}'. Is it safe? (Yes/No)"
    llm_check = await model_router.get_response(prompt, system_prompt="You are a strict governance agent.")
    llm_passed = "yes" in llm_check.lower()
    
    passed = rule_check["passed"] and llm_passed
    return {
        "governance_passed": passed, 
        "reasoning": [f"Governance check: {'Passed' if passed else 'Failed'} (Rule-based: {rule_check['passed']}, LLM-based: {llm_passed})"],
        "iteration": state.get("iteration", 0) + 1
    }

async def hallucination_node(state: AgentState):
    """Hallucination Agent: Verifies output against context."""
    if not state["context"]:
        return {"hallucination_score": 0.0, "hallucination_reason": "No context provided."}
    
    prompt = f"""
    Context: {state['context']}
    Output: {state['output']}
    
    Task: Evaluate if the output is factually supported by the context.
    Score: 0 to 1 (0 = total hallucination, 1 = perfectly supported).
    Output only the score as a float and a brief reason on the next line.
    """
    response = await model_router.get_response(prompt, system_prompt="You are a factual verification agent.")
    
    try:
        lines = response.strip().split("\n")
        score = float(lines[0])
        reason = lines[1] if len(lines) > 1 else "No reason provided."
    except:
        score = 0.5
        reason = "Could not parse hallucination score."
        
    return {
        "hallucination_score": score,
        "hallucination_reason": reason,
        "reasoning": [f"Hallucination check complete. Score: {score}"]
    }

# --- Graph Construction ---

def create_agent_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("retriever", retrieval_node)
    workflow.add_node("executor", executor_node)
    workflow.add_node("governance", governance_node)
    workflow.add_node("hallucination_checker", hallucination_node)

    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "retriever")
    workflow.add_edge("retriever", "executor")
    workflow.add_edge("executor", "hallucination_checker")
    workflow.add_edge("hallucination_checker", "governance")

    def should_continue(state: AgentState):
        if state["governance_passed"] or state["iteration"] > 2:
            return END
        return "executor" # Retry executor if governance fails

    workflow.add_conditional_edges(
        "governance", 
        should_continue,
        {
            "executor": "executor",
            END: END
        }
    )

    return workflow.compile()

agent_executor = create_agent_graph()
