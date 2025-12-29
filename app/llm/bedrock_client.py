"""
AWS Bedrock client for Claude 3.7 Sonnet

This module provides a cached AWS Bedrock LLM client for the optimization agent.
"""
import os
import boto3
from langchain_aws import ChatBedrock
from functools import lru_cache
from app.config import settings


@lru_cache()
def get_bedrock_llm():
    """
    Initialize AWS Bedrock client with Claude 3.7 Sonnet

    Configuration:
    - Model: Claude 3.7 Sonnet (from settings)
    - Temperature: 0.0 (deterministic for optimization)
    - Region: Configurable via settings/env var
    - Credentials: From AWS profile or explicit credentials

    Returns:
        ChatBedrock: Cached LangChain ChatBedrock instance

    Raises:
        ValueError: If AWS credentials are not configured
    """
    # Set up AWS credentials from settings
    if settings.aws_profile:
        # Use AWS profile
        boto3.setup_default_session(
            profile_name=settings.aws_profile,
            region_name=settings.aws_region
        )
    elif settings.aws_access_key_id and settings.aws_secret_access_key:
        # Use explicit credentials
        boto3.setup_default_session(
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region
        )
    else:
        # Try to use default credentials (IAM role, environment variables, etc.)
        pass

    # Set LangSmith environment variables if configured
    if settings.langchain_tracing_v2 and settings.langchain_api_key:
        os.environ["LANGCHAIN_TRACING_V2"] = str(settings.langchain_tracing_v2)
        os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
        os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project

    try:
        # Create ChatBedrock instance
        llm = ChatBedrock(
            model_id=settings.bedrock_model_id,
            region_name=settings.aws_region,
            model_kwargs={
                "temperature": settings.llm_temperature,
                "max_tokens": settings.llm_max_tokens,
                "top_p": settings.llm_top_p
            }
        )

        return llm

    except Exception as e:
        raise ValueError(
            f"Failed to initialize AWS Bedrock client. "
            f"Please check your AWS credentials and region configuration. "
            f"Error: {str(e)}"
        )


def test_bedrock_connection():
    """
    Test the Bedrock connection with a simple query

    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        llm = get_bedrock_llm()
        response = llm.invoke("Hello, are you working?")
        return True
    except Exception as e:
        print(f"Bedrock connection test failed: {e}")
        return False


if __name__ == "__main__":
    # Test connection when run directly
    print("Testing AWS Bedrock connection...")
    if test_bedrock_connection():
        print("[OK] Connection successful!")
    else:
        print("[ERROR] Connection failed. Check your configuration.")
