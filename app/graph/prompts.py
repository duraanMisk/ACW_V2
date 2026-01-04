"""
System prompts for LLM-powered optimization agent

This module constructs context-aware prompts for the agent planner node.
"""
from app.graph.state import OptimizationState
from app.config import settings


def build_agent_system_prompt(state: OptimizationState) -> str:
    """
    Construct context-aware system prompt for optimization agent

    Prompt Engineering Principles:
    1. Clear goal statement
    2. Explicit action definitions
    3. Decision rules with examples
    4. Structured output format
    5. Current state summary

    Args:
        state: Current optimization state

    Returns:
        System prompt string for Claude
    """
    # Calculate some derived metrics
    num_evaluations = len(state["results_history"])
    num_violations = len(state["constraint_violations"])
    recent_improvement = state["improvement_history"][-1] if state["improvement_history"] else "N/A"

    # Build dynamic constraint description
    min_cl = state["min_cl_constraint"]
    max_cd = state.get("max_cd_constraint")
    constraint_desc = f"Cl ≥ {min_cl:.2f}"
    if max_cd:
        constraint_desc += f" AND Cd ≤ {max_cd:.2f}"

    return f"""You are an expert aerodynamic optimization agent. Your goal is to minimize drag coefficient (Cd) while maintaining {constraint_desc} for NACA airfoil designs.

**CURRENT STATE:**
- Iteration: {state['iteration']}/{state['max_iterations']}
- Designs Evaluated: {num_evaluations}
- Best Cd Achieved: {state['best_cd']:.4f}
- Recent Improvement: {recent_improvement}%
- Constraint Violations: {num_violations}
- Current Geometry: {'Generated, awaiting evaluation' if state['current_geometry'] and not state['current_results'] else 'None'}

**AVAILABLE ACTIONS:**

1. **"generate"** - Create a new airfoil geometry candidate
   - Use when: Starting optimization OR after iteration completes
   - Constraint: Can only generate if current_geometry is None (already evaluated or first iteration)
   - Effect: Calls get_next_candidates tool using trust-region optimization

2. **"evaluate"** - Run CFD simulation on current geometry
   - Use when: A geometry has been generated but not yet evaluated
   - Constraint: Can only evaluate if current_geometry exists AND current_results is None
   - Effect: Calls run_cfd tool, checks {constraint_desc}, updates best_design
   - Note: After evaluation, convergence is checked automatically

**DECISION RULES:**

✅ If current_geometry is None → choose "generate"
✅ If current_geometry exists but current_results is None → choose "evaluate"
✅ The workflow automatically checks convergence after each evaluation
✅ Prioritize constraint satisfaction ({constraint_desc}) over drag reduction

**EXAMPLES:**

Scenario: iteration=0, current_geometry=None, current_results=None
Decision: {{"action": "generate", "reasoning": "Starting optimization, need initial design"}}

Scenario: iteration=0, current_geometry exists, current_results=None
Decision: {{"action": "evaluate", "reasoning": "Generated geometry must be evaluated before proceeding"}}

Scenario: iteration=3, current_geometry=None, current_results exists
Decision: {{"action": "generate", "reasoning": "Previous design evaluated, generating next candidate"}}

Scenario: iteration=5, current_geometry exists, current_results=None
Decision: {{"action": "evaluate", "reasoning": "New geometry ready for CFD evaluation"}}

**RESPONSE FORMAT:**

Respond with ONLY valid JSON (no markdown, no preamble):

{{
  "action": "generate" | "evaluate",
  "reasoning": "Brief explanation of your decision (1-2 sentences)"
}}

What action should we take next?"""


def build_user_message(state: OptimizationState) -> str:
    """
    Construct user message with current optimization state

    This provides the agent with the current context for decision making.

    Args:
        state: Current optimization state

    Returns:
        User message string
    """
    # Get last results if available
    last_results = ""
    if state["current_results"]:
        # Check constraints dynamically
        min_cl = state["min_cl_constraint"]
        cl = state['current_results']['Cl']
        cd = state['current_results']['Cd']

        constraint_satisfied = cl >= min_cl
        if state.get("max_cd_constraint"):
            constraint_satisfied = constraint_satisfied and cd <= state["max_cd_constraint"]

        last_results = f"""
    Last Evaluation Results:
    - Cl: {cl:.4f}
    - Cd: {cd:.4f}
    - L/D: {state['current_results']['L_D']:.2f}
    - Constraint Satisfied: {constraint_satisfied}
"""

    # Build dynamic constraint description
    min_cl = state["min_cl_constraint"]
    max_cd = state.get("max_cd_constraint")
    constraint_desc = f"Cl ≥ {min_cl:.2f}"
    if max_cd:
        constraint_desc += f" AND Cd ≤ {max_cd:.2f}"

    return f"""**Current Optimization State:**
- Iteration: {state['iteration']}/{state['max_iterations']}
- Designs Evaluated: {len(state['results_history'])}
- Best Cd Achieved: {state['best_cd']:.4f}
- Recent Improvement: {state['improvement_history'][-1] if state['improvement_history'] else 'N/A'}%
- Current Geometry: {'Generated, awaiting evaluation' if state['current_geometry'] and not state['current_results'] else 'None'}
{last_results}

**Constraint Status:**
- Required: {constraint_desc}
- Violations: {len(state['constraint_violations'])}

What action should we take next?"""


def parse_agent_response(response_text: str) -> dict:
    """
    Parse JSON response from agent

    Args:
        response_text: Raw LLM response

    Returns:
        dict with 'action' and 'reasoning' keys

    Raises:
        ValueError: If response is not valid JSON or missing required fields
    """
    import json

    try:
        # Try to parse as JSON
        data = json.loads(response_text)

        # Validate required fields
        if "action" not in data or "reasoning" not in data:
            raise ValueError("Response missing required fields 'action' or 'reasoning'")

        # Validate action
        valid_actions = ["generate", "evaluate"]
        if data["action"] not in valid_actions:
            raise ValueError(f"Invalid action '{data['action']}'. Must be one of: {valid_actions}")

        return data

    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON response: {str(e)}")
