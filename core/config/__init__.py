"""
config/__init__.py

Configuration management for the application.
"""

import os
from typing import Optional
from dotenv import load_dotenv
from core.logger_config import setup_logger

# Load environment variables
load_dotenv()

# Initialize logger
logger = setup_logger("config")

class Config:
    """Application configuration."""

    def __init__(self):
        logger.info("Loading application configuration...")

        # API Keys
        self.openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
        if not self.openai_api_key:
            logger.warning("OPENAI_API_KEY not found in environment variables")
        else:
            logger.info("OpenAI API key loaded successfully")
        self.langfuse_public_key: Optional[str] = os.getenv("LANGFUSE_PUBLIC_KEY")
        self.langfuse_secret_key: Optional[str] = os.getenv("LANGFUSE_SECRET_KEY")
        self.langfuse_host: Optional[str] = os.getenv("LANGFUSE_HOST_KEY")

        # Database configuration
        self.database_url: str = os.getenv("DATABASE_URL", "sqlite:///./enterprise.db")
        logger.info(f"Database URL configured: {self.database_url.split('://')[0]}://...")

        # Application settings
        self.app_name: str = os.getenv("APP_NAME", "Smart Enterprise Copilot")
        self.environment: str = os.getenv("ENVIRONMENT", "development")
        self.debug: bool = os.getenv("DEBUG", "False").lower() == "true"

        logger.info(f"Environment: {self.environment}")
        logger.info(f"Debug mode: {self.debug}")

        # Vector store settings
        self.vector_store_path: str = os.getenv("VECTOR_STORE_PATH", "./data/faiss_index")
        logger.info(f"Vector store path: {self.vector_store_path}")
        self.top_k: int = int(os.getenv("TOP_K", "5"))
        logger.info(f"Top K retrieved documents: {self.top_k}")

        # Model settings
        self.model_name: str = os.getenv("MODEL_NAME", "gpt-4")
        self.temperature: float = float(os.getenv("TEMPERATURE", "0.7"))
        logger.info(f"Model: {self.model_name}, Temperature: {self.temperature}")

        logger.info("Configuration loaded successfully")

    def validate(self) -> bool:
        """Validate required configuration."""
        logger.info("Validating configuration...")

        is_valid = True

        if not self.openai_api_key:
            logger.error("OPENAI_API_KEY is required but not set")
            is_valid = False

        if is_valid:
            logger.info("Configuration validation passed")
        else:
            logger.error("Configuration validation failed")

        return is_valid

# Global config instance
config = Config()

