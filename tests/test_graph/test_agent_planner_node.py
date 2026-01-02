"""
Unit tests for agent_planner_node

Tests agent decision-making, retry logic, and performance
(Criterion 1: Valid Agent Decisions, Criterion 5: Retry Logic)
"""
import pytest
from unittest.mock import patch
from app.graph.nodes import agent_planner_node
from app.graph.state import GeometryParams
from app.config import settings


class TestAgentPlannerNode:
    """Test suite for agent_planner_node decision-making"""

    @pytest.mark.integration
    @pytest.mark.timeout(15)
    def test_agent_planner_initial_decision(self, mock_initial_state, test_aws_credentials):
        """
        Test agent makes correct initial decision (should be 'generate')

        Validates (Criterion 1: Valid Agent Decisions):
        - Action is one of ["generate", "evaluate"]
        - Initial decision is "generate" when current_geometry is None
        - Reasoning is provided and non-empty
        """
        result = agent_planner_node(mock_initial_state)

        # Criterion 1: Valid Agent Decisions
        assert result["next_action"] in ["generate", "evaluate"], \
            f"CRITERION 1 FAILED: Invalid action '{result['next_action']}'. " \
            f"Must be 'generate' or 'evaluate'"

        assert result["next_action"] == "generate", \
            f"CRITERION 1 FAILED: Initial decision should be 'generate' when " \
            f"current_geometry is None. Got: {result['next_action']}"

        assert isinstance(result["reasoning"], str) and len(result["reasoning"]) > 0, \
            f"CRITERION 1 FAILED: Reasoning should be non-empty string. " \
            f"Got: {result['reasoning']}"

    @pytest.mark.integration
    @pytest.mark.timeout(15)
    def test_agent_planner_after_generation(self, mock_initial_state, test_aws_credentials):
        """
        Test agent decides 'evaluate' after geometry generated

        Validates (Criterion 1):
        - When current_geometry exists but not evaluated
        - Agent chooses "evaluate"
        """
        state = mock_initial_state.copy()
        state["current_geometry"] = GeometryParams(
            thickness=0.12,
            max_camber=0.02,
            camber_position=0.4,
            geometry_id="geo_000"
        )
        state["current_results"] = None

        result = agent_planner_node(state)

        assert result["next_action"] in ["generate", "evaluate"], \
            f"CRITERION 1 FAILED: Invalid action '{result['next_action']}'"

        assert result["next_action"] == "evaluate", \
            f"CRITERION 1 FAILED: Should choose 'evaluate' when geometry exists but not evaluated. " \
            f"Got: {result['next_action']}"

    @pytest.mark.integration
    @pytest.mark.timeout(15)
    def test_agent_planner_performance(
        self,
        mock_initial_state,
        test_aws_credentials,
        performance_tracker
    ):
        """
        Test agent planner completes within reasonable time

        Validates (Issue 2: Performance Degradation):
        - Agent planner completes < 10 seconds
        """
        performance_tracker.start("agent_planner")
        result = agent_planner_node(mock_initial_state)
        performance_tracker.stop("agent_planner")

        elapsed = performance_tracker.get_elapsed("agent_planner")

        assert elapsed is not None, "Performance tracker should have recorded elapsed time"
        assert elapsed < 10.0, \
            f"ISSUE 2 CONCERN: Agent planner took {elapsed:.2f}s, expected < 10s. " \
            f"This may indicate performance degradation."

        # Also verify it actually made a decision
        assert result["next_action"] in ["generate", "evaluate"], \
            "Agent should have made a valid decision"

    def test_agent_planner_retry_config(self):
        """
        Test retry logic is configured correctly (Criterion 5)

        Validates:
        - llm_retry_attempts is set to 3
        """
        assert settings.llm_retry_attempts == 3, \
            f"CRITERION 5 FAILED: Expected 3 retry attempts, " \
            f"got {settings.llm_retry_attempts}. " \
            f"Check app/config.py::Settings.llm_retry_attempts"

    @pytest.mark.integration
    @pytest.mark.timeout(30)
    def test_agent_planner_retry_logic_with_eventual_success(
        self,
        mock_initial_state,
        test_aws_credentials
    ):
        """
        Test retry logic with simulated failures that eventually succeed

        Validates (Criterion 5: Retry Logic):
        - System retries on failures
        - Eventually succeeds after retries
        - Proper error handling
        """
        # This test uses monkeypatch to simulate parse failures
        from app.graph import prompts

        original_parse = prompts.parse_agent_response
        call_count = [0]

        def failing_parse(response):
            """Fail first 2 attempts, succeed on 3rd"""
            call_count[0] += 1
            if call_count[0] < 3:
                raise ValueError(f"Simulated parse failure (attempt {call_count[0]})")
            return original_parse(response)

        with patch.object(prompts, 'parse_agent_response', side_effect=failing_parse):
            result = agent_planner_node(mock_initial_state)

            # Should succeed on 3rd attempt
            assert call_count[0] == 3, \
                f"CRITERION 5 FAILED: Should have retried 3 times. " \
                f"Actual attempts: {call_count[0]}"

            assert result["next_action"] in ["generate", "evaluate"], \
                "CRITERION 5 FAILED: Should have valid action after successful retry"

    @pytest.mark.integration
    @pytest.mark.timeout(30)
    def test_agent_planner_max_retries_exceeded(
        self,
        mock_initial_state,
        test_aws_credentials
    ):
        """
        Test graceful failure after max retries exceeded

        Validates (Criterion 5):
        - Raises RuntimeError after all retries exhausted
        - Error message is descriptive
        """
        from app.graph import prompts

        def always_fail_parse(response):
            """Always fail to simulate persistent errors"""
            raise ValueError("Persistent parse failure")

        with patch.object(prompts, 'parse_agent_response', side_effect=always_fail_parse):
            with pytest.raises(RuntimeError) as exc_info:
                agent_planner_node(mock_initial_state)

            # Criterion 5: Should raise RuntimeError after retries
            error_msg = str(exc_info.value)
            assert "failed after" in error_msg.lower() or "attempts" in error_msg.lower(), \
                f"CRITERION 5 FAILED: Error message should mention failed attempts. " \
                f"Got: {error_msg}"

            assert "3" in error_msg or str(settings.llm_retry_attempts) in error_msg, \
                f"CRITERION 5 FAILED: Error message should mention {settings.llm_retry_attempts} attempts. " \
                f"Got: {error_msg}"
