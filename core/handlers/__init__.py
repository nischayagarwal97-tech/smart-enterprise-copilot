"""
    enterprise_orchestrator.py

    Production-Grade Multi-Agent Orchestration
    Implements:
    - LangGraph stateful workflow
    - Hybrid routing (rule + LLM optional)
    - Structured logging
    - Exception handling
    - Guardrails
    - Agent error fallback
    - Workflow state tracking
"""

import logging
from typing import Dict, Any
from core.models import AgentState # Gives us the graph Model.
from langgraph.graph import StateGraph # Used to create graph state
from .enterprise_sql_agent import EnterpriseSQLAgent # Gives us the LLM for the SQL .
from .rag_pipeline import EnterpriseRAG # Gives us the LLM for the RAG.
from core.config import config
from core.utils.common_utils import CommonUtils # Gives us the guardrail and dynamic_router

# ==========================================================
# Logger Configuration
# ==========================================================

logger = logging.getLogger("enterprise_orchestrator")
logger.setLevel(logging.INFO)
comm_utils = CommonUtils()

# ==========================================================
# Router Node (Hybrid Rule-Based)
# ==========================================================

def router(state: AgentState) -> AgentState:
    try:
        question = state["question"]

        route = comm_utils.dynamic_router(question)

        logger.info(f"Dynamic route selected: {route}")

        return {**state, "route": route}

    except Exception as err:
        logger.exception(f"Dynamic routing failed due to {str(err)}")
        return {**state, "route": "rag"}

# ==========================================================
# SQL Agent Node
# ==========================================================

def sql_node(state: AgentState) -> AgentState:
    """
    Executes structured SQL agent.
    """

    try:
        logger.info("Invoking SQL Agent")

        sql_agent = EnterpriseSQLAgent(
            config.database_url,
            config.model_name,
            config.temperature,
            config.api_key
        )

        result = sql_agent.run(state["question"])

        return {**state, "response": result}

    except Exception as err:
        logger.exception(f"SQL Agent failed due to {str(err)}")

        return {
            **state,
            "error": str(err),
            "response": {
                "source": "SQL",
                "answer": "An error occurred while processing SQL query."
            }
        }


# ==========================================================
# RAG Agent Node
# ==========================================================

def rag_node(state: AgentState) -> AgentState:
    """
    Executes unstructured RAG agent.
    """

    try:
        logger.info("Invoking RAG Agent")

        rag_agent = EnterpriseRAG()
        result = rag_agent.run(state["question"])

        return {**state, "response": result}

    except Exception as err:
        logger.exception(f"RAG Agent failed due to {str(err)}")

        return {
            **state,
            "error": str(err),
            "response": {
                "source": "RAG",
                "answer": "An error occurred while retrieving document information."
            }
        }

# ==========================================================
# RAGAS Node
# ==========================================================

def hybrid_node(state: AgentState) -> AgentState:

    sql_agent = EnterpriseSQLAgent(
        config.database_url,
        config.model_name,
        config.temperature,
        config.openai_api_key
    )

    rag_agent = EnterpriseRAG()

    sql_result = sql_agent.run(state["question"])
    rag_result = rag_agent.run(state["question"])

    combined = {
        "structured": sql_result,
        "unstructured": rag_result
    }

    return {**state, "response": combined}


# ==========================================================
# Final Response Node
# ==========================================================

def finalize(state: AgentState) -> AgentState:
    """
    Ensures structured output and fallback handling.
    """

    try:
        if "response" not in state:
            logger.warning("No response generated, fallback triggered")
            return {
                **state,
                "response": {
                    "source": "System",
                    "answer": "Unable to process your request."
                }
            }

        return state

    except Exception as err:
        logger.exception(f"Finalization failed due to {str(err)}")
        return {
            **state,
            "response": {
                "source": "System",
                "answer": "Unexpected system error."
            }
        }


# ==========================================================
# Build LangGraph Workflow
# ==========================================================

graph = StateGraph(AgentState)  # type: ignore[arg-type]

# Add Nodes
graph.add_node("guardrail", comm_utils.guardrail_check)  # type: ignore[arg-type]
graph.add_node("router", router)  # type: ignore[arg-type]
graph.add_node("sql", sql_node)  # type: ignore[arg-type]
graph.add_node("rag", rag_node)  # type: ignore[arg-type]
graph.add_node("finalize", finalize)  # type: ignore[arg-type]
graph.add_node("hybrid", hybrid_node) # type: ignore[arg-type]


# Entry point
graph.set_entry_point("guardrail")

# Guardrail → Router
graph.add_edge("guardrail", "router")

# Conditional routing
graph.add_conditional_edges(
    "router",
    lambda state: state.get("route"),
    {
        "sql": "sql",
        "rag": "rag",
        "hybrid": "hybrid"
    }
)

# After agents → Finalize
graph.add_edge("sql", "finalize")
graph.add_edge("rag", "finalize")

# Compile workflow
workflow = graph.compile()


# ==========================================================
# Public Entry Function
# ==========================================================

def route_question(question: str) -> Dict[str, Any]:
    """
    Main entry point for orchestrated multi-agent system.
    """

    try:
        logger.info("New query received")

        result = workflow.invoke({"question": question})  # type: ignore[arg-type]

        logger.info("Workflow completed successfully")

        return result.get("response", {})

    except Exception as err:
        logger.exception(f"Workflow execution failed due to {str(err)}")

        return {
            "source": "System",
            "answer": "System error occurred.",
            "error": str(err)
        }
