# core/observability.py

from langfuse import Langfuse
from core.config import config

langfuse = Langfuse(
    public_key=config.langfuse_public_key,
    secret_key=config.langfuse_secret_key,
    host=config.langfuse_host
)
