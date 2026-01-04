"""
Configuration management for CFD Optimization Agent
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # AWS Bedrock settings
    aws_region: str = "us-west-2"
    aws_profile: Optional[str] = None
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None

    # Claude 3.7 Sonnet model ID - verify this is correct for your Bedrock region
    # Format: us.anthropic.claude-3-7-sonnet-YYYYMMDD-vX:0
    bedrock_model_id: str = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"

    # LangSmith settings (optional - for debugging)
    langchain_tracing_v2: bool = True
    langchain_api_key: Optional[str] = None
    langchain_project: str = "cfd-optimization-agent"

    # Optimization defaults
    max_iterations_default: int = 10
    convergence_threshold: float = 0.005  # 0.5% improvement threshold
    min_cl_constraint: float = 0.30  # Minimum lift coefficient

    # Storage settings
    data_dir: Path = Path("./data")
    sessions_dir: Path = Path("./data/sessions")

    # LLM settings
    llm_temperature: float = 0.0  # Deterministic decisions
    llm_max_tokens: int = 1000
    llm_top_p: float = 1.0
    llm_retry_attempts: int = 3  # Retry 3 times before raising error

    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 1  # Single worker for in-memory session manager
    max_concurrent_optimizations: int = 5  # Maximum concurrent optimizations
    session_timeout_minutes: int = 60  # Auto-cleanup stale sessions
    websocket_keepalive_interval: int = 30  # WebSocket ping interval in seconds

    # CORS settings
    cors_origins: list = ["http://localhost:5173", "http://localhost:3000", "http://localhost:8000"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list = ["*"]
    cors_allow_headers: list = ["*"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False  # Allow case-insensitive env var names


# Global settings instance
settings = Settings()
