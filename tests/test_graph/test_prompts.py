"""
Unit tests for prompt engineering module

Tests prompt construction and JSON response parsing (Criterion 4)
"""
import pytest
from app.graph.prompts import build_agent_system_prompt, build_user_message, parse_agent_response
from app.config import settings


class TestPromptConstruction:
    """Test suite for prompt building functions"""

    def test_build_agent_system_prompt(self, mock_initial_state):
        """
        Test system prompt construction includes all key elements

        Validates:
        - Objective: minimize drag coefficient (Cd)
        - Constraint: Cl >= 0.30
        - Valid actions: "generate", "evaluate"
        - Response format: JSON structure
        - Current state summary
        """
        prompt = build_agent_system_prompt(mock_initial_state)

        # Check prompt is not empty
        assert len(prompt) > 0, "System prompt should not be empty"

        # Check key elements present
        assert "minimize drag coefficient" in prompt.lower() or "minimize cd" in prompt.lower(), \
            "System prompt should mention minimizing drag coefficient (Cd)"

        assert f"Cl ≥ {settings.min_cl_constraint:.2f}" in prompt or \
               f"Cl >= {settings.min_cl_constraint:.2f}" in prompt, \
            f"System prompt should specify Cl >= {settings.min_cl_constraint:.2f} constraint"

        assert "generate" in prompt, \
            "System prompt should mention 'generate' action"

        assert "evaluate" in prompt, \
            "System prompt should mention 'evaluate' action"

        assert "action" in prompt and "reasoning" in prompt, \
            "System prompt should specify expected JSON format with 'action' and 'reasoning' fields"

        # Check state information included
        assert f"Iteration: {mock_initial_state['iteration']}" in prompt, \
            "System prompt should include current iteration"

        assert f"{mock_initial_state['max_iterations']}" in prompt, \
            "System prompt should include max iterations"

    def test_build_user_message_no_results(self, mock_initial_state):
        """
        Test user message construction with no current results

        Validates:
        - Message includes current state
        - No last results section when current_results is None
        """
        message = build_user_message(mock_initial_state)

        assert len(message) > 0, "User message should not be empty"
        assert f"Iteration: {mock_initial_state['iteration']}" in message, \
            "User message should include current iteration"
        assert "None" in message or "awaiting evaluation" in message.lower(), \
            "User message should indicate no current geometry when None"

    def test_build_user_message_with_results(self, mock_initial_state, sample_results):
        """
        Test user message construction with current results

        Validates:
        - Message includes last evaluation results
        - Cl, Cd, L/D values displayed
        - Constraint satisfaction status shown
        """
        state = mock_initial_state.copy()
        state["current_results"] = sample_results

        message = build_user_message(state)

        assert len(message) > 0, "User message should not be empty"
        assert "Cl:" in message or "Cl =" in message, \
            "User message should include Cl value when results available"
        assert "Cd:" in message or "Cd =" in message, \
            "User message should include Cd value when results available"


class TestResponseParsing:
    """Test suite for parse_agent_response function (Criterion 4: LLM Response Parsing)"""

    @pytest.mark.parametrize("response_text,expected", [
        ('{"action": "generate", "reasoning": "Test"}', {"action": "generate", "reasoning": "Test"}),
        ('{"action": "evaluate", "reasoning": "Test eval"}', {"action": "evaluate", "reasoning": "Test eval"}),
        ('{"action": "generate", "reasoning": "Starting optimization"}',
         {"action": "generate", "reasoning": "Starting optimization"}),
        ('{"action": "evaluate", "reasoning": "Need to evaluate current design"}',
         {"action": "evaluate", "reasoning": "Need to evaluate current design"}),
    ])
    def test_parse_agent_response_valid(self, response_text, expected):
        """
        Test parsing valid JSON responses (Criterion 4)

        Validates:
        - Valid JSON with correct fields is parsed successfully
        - Both "generate" and "evaluate" actions are accepted
        - Reasoning field is preserved
        """
        result = parse_agent_response(response_text)

        assert result == expected, \
            f"CRITERION 4 FAILED: Parsed result {result} does not match expected {expected}"
        assert "action" in result, "Parsed response should have 'action' field"
        assert "reasoning" in result, "Parsed response should have 'reasoning' field"

    @pytest.mark.parametrize("invalid_response,error_keyword", [
        ("Not JSON at all", "JSON"),
        ('{"action": "invalid_action", "reasoning": "test"}', "Invalid action"),
        ('{"action": "generate"}', "missing"),  # Missing reasoning
        ('{"reasoning": "Missing action"}', "missing"),  # Missing action
        ('{"action": "converged", "reasoning": "Test"}', "Invalid action"),  # Invalid action
        ('{"action": "GENERATE", "reasoning": "Test"}', "Invalid action"),  # Case sensitive
    ])
    def test_parse_agent_response_invalid(self, invalid_response, error_keyword):
        """
        Test parsing invalid responses raises ValueError (Criterion 4)

        Validates:
        - Invalid JSON raises ValueError
        - Invalid actions raise ValueError
        - Missing fields raise ValueError
        - Error messages are descriptive
        """
        with pytest.raises(ValueError) as exc_info:
            parse_agent_response(invalid_response)

        # Verify error message is descriptive
        error_msg = str(exc_info.value)
        assert len(error_msg) > 0, \
            "CRITERION 4 FAILED: Error message should not be empty"

        # Check that error message mentions the issue
        assert error_keyword.lower() in error_msg.lower(), \
            f"CRITERION 4 FAILED: Error message should mention '{error_keyword}'. Got: {error_msg}"

    def test_parse_agent_response_extra_fields(self):
        """
        Test parsing JSON with extra fields (should be accepted)

        Validates:
        - Extra fields in response don't cause failures
        - Required fields are still extracted
        """
        response_with_extras = '{"action": "generate", "reasoning": "Test", "extra_field": "ignored"}'
        result = parse_agent_response(response_with_extras)

        assert result["action"] == "generate", "Should parse action correctly despite extra fields"
        assert result["reasoning"] == "Test", "Should parse reasoning correctly despite extra fields"

    def test_parse_agent_response_whitespace(self):
        """
        Test parsing JSON with surrounding whitespace

        Validates:
        - Leading/trailing whitespace doesn't break parsing
        """
        response_with_whitespace = '  \n  {"action": "generate", "reasoning": "Test"}  \n  '
        result = parse_agent_response(response_with_whitespace)

        assert result["action"] == "generate", "Should handle whitespace around JSON"
        assert result["reasoning"] == "Test", "Should parse correctly despite whitespace"
