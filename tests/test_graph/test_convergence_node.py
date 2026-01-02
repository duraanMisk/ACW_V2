"""
Unit tests for check_convergence_node

Tests convergence detection logic (Criterion 3: Convergence Detection)
"""
import pytest
from app.graph.nodes import check_convergence_node
from app.graph.state import GeometryParams, AeroResults


class TestConvergenceNode:
    """Test suite for convergence detection"""

    def test_convergence_max_iterations(self, mock_initial_state):
        """
        Test convergence when max iterations reached (Criterion 3)

        Validates:
        - Converged flag set to True
        - Convergence reason is "Maximum iterations reached"
        """
        state = mock_initial_state.copy()
        state["iteration"] = 10
        state["max_iterations"] = 10

        result = check_convergence_node(state)

        # Criterion 3: Convergence Detection
        assert result["converged"] == True, \
            "CRITERION 3 FAILED: Should converge at max iterations. " \
            f"iteration={state['iteration']}, max_iterations={state['max_iterations']}"

        assert result["convergence_reason"] == "Maximum iterations reached", \
            f"CRITERION 3 FAILED: Incorrect convergence reason. " \
            f"Expected 'Maximum iterations reached', got '{result['convergence_reason']}'"

    def test_convergence_improvement_threshold(self, mock_initial_state):
        """
        Test convergence when improvement < 0.5% for 2 consecutive iterations (Criterion 3)

        Validates:
        - Converges when last 2 improvements < 0.5%
        - Convergence reason mentions 0.5% and 2 iterations
        - Requires at least 3 results in history
        """
        state = mock_initial_state.copy()
        state["iteration"] = 5
        state["max_iterations"] = 10
        state["best_design"] = GeometryParams(
            thickness=0.12,
            max_camber=0.02,
            camber_position=0.4,
            geometry_id="geo_003"
        )
        state["best_cd"] = 0.0239

        # Simulate 3 evaluations with diminishing returns
        state["results_history"] = [
            AeroResults(Cl=0.35, Cd=0.025, L_D=14.0, converged=True, geometry_id="geo_000"),
            AeroResults(Cl=0.36, Cd=0.024, L_D=15.0, converged=True, geometry_id="geo_001"),
            AeroResults(Cl=0.37, Cd=0.0239, L_D=15.5, converged=True, geometry_id="geo_002"),
        ]
        # Last 2 improvements are < 0.5%
        state["improvement_history"] = [0.0, 4.0, 0.4, 0.3]

        result = check_convergence_node(state)

        # Criterion 3: Convergence Detection
        assert result["converged"] == True, \
            f"CRITERION 3 FAILED: Should converge when improvement < 0.5% for 2 iterations. " \
            f"Last improvements: {state['improvement_history'][-2:]}"

        reason = result["convergence_reason"]
        assert "0.5%" in reason and "2" in reason, \
            f"CRITERION 3 FAILED: Convergence reason should mention '0.5%' and '2 iterations'. " \
            f"Got: '{reason}'"

    def test_convergence_improvement_threshold_edge_case(self, mock_initial_state):
        """
        Test convergence edge case: exactly 0.5% improvement

        Validates:
        - Improvements >= 0.5% should NOT trigger convergence
        - Only improvements < 0.5% should trigger
        """
        state = mock_initial_state.copy()
        state["iteration"] = 5
        state["max_iterations"] = 10
        state["best_design"] = GeometryParams(
            thickness=0.12,
            max_camber=0.02,
            camber_position=0.4,
            geometry_id="geo_002"
        )

        state["results_history"] = [
            AeroResults(Cl=0.35, Cd=0.025, L_D=14.0, converged=True, geometry_id="geo_000"),
            AeroResults(Cl=0.36, Cd=0.024, L_D=15.0, converged=True, geometry_id="geo_001"),
            AeroResults(Cl=0.37, Cd=0.023, L_D=16.1, converged=True, geometry_id="geo_002"),
        ]
        # Last 2 improvements are exactly 0.5% (should NOT converge)
        state["improvement_history"] = [0.0, 4.0, 0.5, 0.5]

        result = check_convergence_node(state)

        # Should NOT converge (need strictly < 0.5%)
        assert result["converged"] == False, \
            f"CRITERION 3 FAILED: Should NOT converge when improvements are exactly 0.5%. " \
            f"Last improvements: {state['improvement_history'][-2:]}"

    def test_no_convergence_still_improving(self, mock_initial_state):
        """
        Test no convergence when still improving > 0.5% (Criterion 3)

        Validates:
        - Converged flag remains False
        - When improvement > 0.5%, optimization continues
        """
        state = mock_initial_state.copy()
        state["iteration"] = 3
        state["max_iterations"] = 10
        state["best_design"] = GeometryParams(
            thickness=0.12,
            max_camber=0.02,
            camber_position=0.4,
            geometry_id="geo_002"
        )

        state["results_history"] = [
            AeroResults(Cl=0.35, Cd=0.025, L_D=14.0, converged=True, geometry_id="geo_000"),
            AeroResults(Cl=0.36, Cd=0.024, L_D=15.0, converged=True, geometry_id="geo_001"),
            AeroResults(Cl=0.37, Cd=0.023, L_D=16.1, converged=True, geometry_id="geo_002"),
        ]
        # Still improving > 0.5%
        state["improvement_history"] = [0.0, 4.0, 4.2]

        result = check_convergence_node(state)

        # Criterion 3: Should NOT converge
        assert result["converged"] == False, \
            f"CRITERION 3 FAILED: Should not converge when still improving > 0.5%. " \
            f"Last improvements: {state['improvement_history'][-2:]}"

        # Convergence reason should remain empty
        assert result.get("convergence_reason", "") == "", \
            f"Convergence reason should be empty when not converged. " \
            f"Got: '{result.get('convergence_reason')}'"

    def test_no_convergence_insufficient_data(self, mock_initial_state):
        """
        Test no convergence when insufficient data (< 3 evaluations)

        Validates:
        - Need at least 3 evaluations to check improvement trend
        - Should not converge with only 1-2 evaluations
        """
        state = mock_initial_state.copy()
        state["iteration"] = 2
        state["max_iterations"] = 10
        state["best_design"] = GeometryParams(
            thickness=0.12,
            max_camber=0.02,
            camber_position=0.4,
            geometry_id="geo_001"
        )

        # Only 2 evaluations
        state["results_history"] = [
            AeroResults(Cl=0.35, Cd=0.025, L_D=14.0, converged=True, geometry_id="geo_000"),
            AeroResults(Cl=0.36, Cd=0.024, L_D=15.0, converged=True, geometry_id="geo_001"),
        ]
        state["improvement_history"] = [0.0, 0.3]  # Even though < 0.5%

        result = check_convergence_node(state)

        # Should NOT converge (need at least 3 evaluations)
        assert result["converged"] == False, \
            f"CRITERION 3 FAILED: Should not converge with only {len(state['results_history'])} evaluations. " \
            f"Need at least 3 evaluations to check trend."

    def test_no_convergence_no_valid_design(self, mock_initial_state):
        """
        Test no convergence when no valid design found (all constraint violations)

        Validates:
        - If best_design is None (all designs violated constraints)
        - Should not converge due to improvement threshold
        - Only converges at max iterations
        """
        state = mock_initial_state.copy()
        state["iteration"] = 5
        state["max_iterations"] = 10
        state["best_design"] = None  # No valid design yet
        state["best_cd"] = float('inf')

        # Have evaluations but all violated constraints
        state["results_history"] = [
            AeroResults(Cl=0.28, Cd=0.020, L_D=14.0, converged=True, geometry_id="geo_000"),
            AeroResults(Cl=0.29, Cd=0.019, L_D=15.3, converged=True, geometry_id="geo_001"),
            AeroResults(Cl=0.27, Cd=0.018, L_D=15.0, converged=True, geometry_id="geo_002"),
        ]
        state["improvement_history"] = [0.0, 0.0, 0.0]  # No improvements (all violated)

        result = check_convergence_node(state)

        # Should NOT converge via improvement threshold (need valid best_design)
        assert result["converged"] == False, \
            f"CRITERION 3 FAILED: Should not converge when no valid design found. " \
            f"best_design should not be None for improvement-based convergence."

    def test_convergence_reason_format(self, mock_initial_state):
        """
        Test that convergence reason messages are properly formatted

        Validates:
        - Convergence reasons are human-readable
        - No empty or None convergence reasons when converged
        """
        # Test max iterations
        state_max_iter = mock_initial_state.copy()
        state_max_iter["iteration"] = 10
        state_max_iter["max_iterations"] = 10

        result_max_iter = check_convergence_node(state_max_iter)

        assert result_max_iter["converged"] == True
        assert len(result_max_iter["convergence_reason"]) > 0, \
            "CRITERION 3 FAILED: Convergence reason should not be empty when converged"
        assert result_max_iter["convergence_reason"] == "Maximum iterations reached"
