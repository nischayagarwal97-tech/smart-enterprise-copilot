"""
main.py

FastAPI entrypoint for Enterprise Copilot backend.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.models import QueryRequest
from core.handlers import route_question
from core.logger_config import setup_logger
from core.constants import CommonConstants

# Initialize logger
logger = setup_logger()

app = FastAPI(title=CommonConstants.APP_TITLE)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def validate_response(response):
    """
    Implements output validation for production safety.
    """
    # Block dangerous SQL operations
    if isinstance(response, dict) and "generated_query" in response:
        if "drop" in response["generated_query"].lower():
            return {"error": "Unsafe operation blocked"}

    return response

@app.post(CommonConstants.QUERY_API)
async def query(request: QueryRequest):
    """
    Main query endpoint.
    Handles routing and response validation.
    """

    logger.info(f"Received query: {request.question}")

    result = route_question(request.question)
    safe_result = validate_response(result)

    return safe_result