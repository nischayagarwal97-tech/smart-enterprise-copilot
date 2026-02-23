from pydantic import BaseModel
from typing import TypedDict, Optional, Dict, Any

class QueryRequest(BaseModel):
    question: str

# ==========================================================
# Workflow State Definition
# ==========================================================

class AgentState(TypedDict, total=False):
    question: str
    route: str
    response: Dict[str, Any]
    error: Optional[str]
