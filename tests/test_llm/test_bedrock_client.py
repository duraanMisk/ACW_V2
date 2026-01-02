"""
Unit tests for AWS Bedrock client

Tests AWS Bedrock connectivity, configuration, and LangSmith tracing (Issue 4)
"""
import pytest
import os
from app.llm.bedrock_client import get_bedrock_llm
from app.config import settings


class TestBedrockClient:
    """Test suite for AWS Bedrock client initialization and connectivity"""

    @pytest.mark.integration
    def test_bedrock_client_initialization(self, test_aws_credentials):
        """
        Test that Bedrock client initializes with correct configuration

        Validates:
        - Client creation succeeds
        - Model ID matches settings
        - Temperature is configured correctly
        """
        llm = get_bedrock_llm()

        assert llm is not None, "Bedrock client should not be None"
        assert llm.model_id == settings.bedrock_model_id, \
            f"Model ID mismatch: expected {settings.bedrock_model_id}, got {llm.model_id}"
        assert llm.model_kwargs.get("temperature") == settings.llm_temperature, \
            f"Temperature mismatch: expected {settings.llm_temperature}, got {llm.model_kwargs.get('temperature')}"
        assert llm.region_name == settings.aws_region, \
            f"Region mismatch: expected {settings.aws_region}, got {llm.region_name}"

    @pytest.mark.integration
    @pytest.mark.timeout(10)
    def test_bedrock_connection_with_real_api(self, test_aws_credentials, performance_tracker):
        """
        Test actual Bedrock API call with REAL AWS Bedrock

        Validates:
        - API connection works
        - Response is valid
        - Latency is acceptable (< 5 seconds for simple query)

        Note: This test uses real AWS API and will incur small charges
        """
        llm = get_bedrock_llm()

        performance_tracker.start("bedrock_simple_query")
        response = llm.invoke("Hello, please respond with just 'OK'")
        performance_tracker.stop("bedrock_simple_query")

        elapsed = performance_tracker.get_elapsed("bedrock_simple_query")

        assert response is not None, "Bedrock response should not be None"
        assert hasattr(response, 'content'), "Response should have content attribute"
        assert len(response.content) > 0, "Response content should not be empty"
        assert elapsed < 10.0, \
            f"Bedrock API call took {elapsed:.2f}s, expected < 10s for simple query"

    @pytest.mark.integration
    def test_langsmith_tracing_enabled(self, test_aws_credentials):
        """
        Verify LangSmith environment variables are set if configured (Issue 4)

        Validates:
        - If langchain_api_key is configured, env vars are set
        - LANGCHAIN_TRACING_V2 is set to True
        - LANGCHAIN_API_KEY matches settings
        - LANGCHAIN_PROJECT matches settings

        This addresses Issue 4: LangSmith Tracing verification
        """
        # Initialize client (which sets env vars)
        get_bedrock_llm()

        if settings.langchain_api_key:
            # LangSmith should be configured
            assert os.environ.get("LANGCHAIN_TRACING_V2") in ["True", "true"], \
                "ISSUE 4: LANGCHAIN_TRACING_V2 not set to 'True'. " \
                f"Got: {os.environ.get('LANGCHAIN_TRACING_V2')}"

            assert os.environ.get("LANGCHAIN_API_KEY") == settings.langchain_api_key, \
                "ISSUE 4: LANGCHAIN_API_KEY not set correctly in environment"

            assert os.environ.get("LANGCHAIN_PROJECT") == settings.langchain_project, \
                "ISSUE 4: LANGCHAIN_PROJECT not set correctly in environment. " \
                f"Expected: {settings.langchain_project}, " \
                f"Got: {os.environ.get('LANGCHAIN_PROJECT')}"
        else:
            # LangSmith not configured - skip this check
            pytest.skip("LangSmith not configured (langchain_api_key not set)")

    def test_bedrock_client_caching(self, test_aws_credentials):
        """
        Test that get_bedrock_llm() uses LRU cache

        Validates:
        - Multiple calls return the same instance (cached)
        """
        llm1 = get_bedrock_llm()
        llm2 = get_bedrock_llm()

        # Should be the exact same object due to lru_cache
        assert llm1 is llm2, \
            "get_bedrock_llm() should return cached instance on subsequent calls"
