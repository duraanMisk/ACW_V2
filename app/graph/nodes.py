"""
LangGraph nodes - pure functions that transform state
"""
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.graph.state import OptimizationState
from app.tools.geometry import generate_geometry
from app.tools.cfd import run_cfd_simulation
from app.storage.csv_manager import save_to_history, save_state_snapshot
from app.llm.bedrock_client import get_bedrock_llm
from app.graph.prompts import build_agent_system_prompt, build_user_message, parse_agent_response
from app.config import settings
import time
import sys
from functools import wraps


def timed_node(func):
    """Decorator to time node execution and log performance metrics"""
    @wraps(func)
    def wrapper(state):
        start = time.time()
        result = func(state)
        elapsed = time.time() - start

        # Log timing
        print(f"[TIMING] {func.__name__}: {elapsed:.2f}s")

        # Log state size
        state_size = sys.getsizeof(str(state))
        print(f"[STATE] Size: {state_size / 1024:.1f} KB, Messages: {len(state.get('messages', []))}")

        return result
    return wrapper


@timed_node
def agent_planner_node(state: OptimizationState) -> OptimizationState:
    """
    LLM-powered decision maker using AWS Bedrock Claude

    Responsibilities:
    - Analyze current optimization state
    - Decide next action: generate, evaluate, or converged
    - Provide reasoning for decision

    Returns:
        Updated state with next_action and reasoning

    Raises:
        RuntimeError: If all retry attempts fail
    """
    llm = get_bedrock_llm()

    # Build context-aware prompts
    system_prompt = build_agent_system_prompt(state)
    user_message_text = build_user_message(state)

    # Construct messages
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message_text)
    ]

    # Retry logic - attempt up to 3 times
    action = None
    reasoning = None
    last_error = None

    for attempt in range(settings.llm_retry_attempts):
        try:
            # Invoke LLM with timing
            llm_start = time.time()
            response = llm.invoke(messages)
            llm_elapsed = time.time() - llm_start
            print(f"[LLM] Claude API call: {llm_elapsed:.2f}s (attempt {attempt + 1}/{settings.llm_retry_attempts})")

            # Parse structured output
            parsed = parse_agent_response(response.content)
            action = parsed["action"]
            reasoning = parsed["reasoning"]

            # Success! Break out of retry loop
            break

        except Exception as e:
            last_error = str(e)
            print(f"⚠️  Agent planner attempt {attempt + 1}/{settings.llm_retry_attempts} failed: {last_error}")

            # If not the last attempt, wait before retrying
            if attempt < settings.llm_retry_attempts - 1:
                time.sleep(1)  # Brief pause before retry
            continue

    # If all retries failed, raise error
    if action is None:
        raise RuntimeError(
            f"Agent planner failed after {settings.llm_retry_attempts} attempts. "
            f"Last error: {last_error}. "
            f"Please check your AWS Bedrock configuration and model availability."
        )

    # Return updated state with agent decision
    # Note: We don't add messages to state to prevent exponential growth
    # The messages field with operator.add causes exponential state size issues
    return {
        "next_action": action,
        "reasoning": reasoning
    }


@timed_node
def generate_geometry_node(state: OptimizationState) -> OptimizationState:
    """
    Generate new airfoil geometry using trust-region optimization

    Calls generate_geometry tool which uses:
    - Design history to avoid re-trying failed designs
    - Results history to guide search toward better regions
    - Trust-region method to balance exploration/exploitation

    Returns:
        Updated state with new current_geometry
    """
    # Build initial geometry dict for iteration 0
    initial_geometry = None
    if state["iteration"] == 0:
        initial_geometry = {
            "thickness": state["initial_thickness"],
            "max_camber": state["initial_max_camber"],
            "camber_position": state["initial_camber_position"]
        }

    new_geometry = generate_geometry(
        history=state["design_history"],
        results=state["results_history"],
        iteration=state["iteration"],
        initial_geometry=initial_geometry,
        min_cl_constraint=state["min_cl_constraint"]
    )

    return {
        "current_geometry": new_geometry,
        "current_results": None,  # Clear old results
        "design_history": [new_geometry]  # Appends due to operator.add
    }


@timed_node
def run_cfd_node(state: OptimizationState) -> OptimizationState:
    """
    Simulate aerodynamics for current geometry

    Process:
    1. Run CFD simulation (currently mock, later SU2/OpenFOAM)
    2. Check constraint (Cl >= 0.30)
    3. Update best design if improved
    4. Calculate improvement percentage
    5. Save to CSV history

    Returns:
        Updated state with current_results and updated best_design
    """
    if not state["current_geometry"]:
        raise ValueError("No geometry to evaluate - agent planning error")

    # Run simulation with user-specified angle of attack
    results = run_cfd_simulation(
        state["current_geometry"],
        angle_of_attack=state["angle_of_attack"]
    )

    # Check constraints dynamically
    min_cl = state["min_cl_constraint"]
    constraint_satisfied = results["Cl"] >= min_cl

    # Optional: Check max_cd_constraint
    if constraint_satisfied and state.get("max_cd_constraint"):
        constraint_satisfied = constraint_satisfied and results["Cd"] <= state["max_cd_constraint"]

    # Calculate improvement
    improvement = 0.0
    if constraint_satisfied and results["Cd"] < state["best_cd"]:
        improvement = ((state["best_cd"] - results["Cd"]) / state["best_cd"]) * 100

    # Update best design
    updated_state = {
        "current_results": results,
        "results_history": [results],
        "improvement_history": [improvement]
    }

    if constraint_satisfied and results["Cd"] < state["best_cd"]:
        updated_state["best_design"] = state["current_geometry"]
        updated_state["best_cd"] = results["Cd"]

    # Track constraint violations
    if not constraint_satisfied:
        violation = f"Iteration {state['iteration']}: Cl={results['Cl']:.3f} < {min_cl:.2f}"

        # Add max_cd violation if applicable
        if state.get("max_cd_constraint") and results["Cd"] > state["max_cd_constraint"]:
            max_cd = state["max_cd_constraint"]
            violation += f" AND Cd={results['Cd']:.4f} > {max_cd:.2f}"
        else:
            violation += f" (Cd={results['Cd']:.4f})"

        updated_state["constraint_violations"] = [violation]
        print(f"[DEBUG] Constraint violation recorded. Total violations: {len(state.get('constraint_violations', [])) + 1}")

    # Persist to CSV
    save_to_history(
        session_id=state["session_id"],
        geometry=state["current_geometry"],
        results=results,
        iteration=state["iteration"]
    )

    return updated_state


@timed_node
def check_convergence_node(state: OptimizationState) -> OptimizationState:
    """
    Evaluate if optimization should stop

    Convergence Criteria:
    1. Max iterations reached
    2. Improvement < 0.5% for 2 consecutive iterations
    3. Manual stop flag set (future feature)

    Returns:
        Updated state with converged flag and reason
    """
    # Rule 1: Max iterations
    if state["iteration"] >= state["max_iterations"]:
        return {
            "converged": True,
            "convergence_reason": "Maximum iterations reached",
            "iteration": state["iteration"],
            "max_iterations": state["max_iterations"],
            "retry_count": state.get("retry_count", 0)
        }

    # Rule 2: Diminishing returns (need at least 3 evaluations to check trend)
    # Only check if we have a valid best design (constraint satisfied)
    if len(state["results_history"]) >= 3 and state["best_design"] is not None:
        recent_improvements = state["improvement_history"][-2:]
        if all(imp < 0.5 for imp in recent_improvements):
            return {
                "converged": True,
                "convergence_reason": "Improvement below 0.5% threshold for 2 iterations",
                "iteration": state["iteration"],
                "max_iterations": state["max_iterations"],
                "retry_count": state.get("retry_count", 0)
            }

    # Continue optimization
    return state


@timed_node
def increment_iteration_node(state: OptimizationState) -> OptimizationState:
    """
    Simple counter increment

    Called after each complete iteration (generate → evaluate → check)
    Clears current_geometry and current_results to trigger new generation
    """
    # Also save state snapshot
    save_state_snapshot(state["session_id"], state)

    return {
        "iteration": state["iteration"] + 1,
        "current_geometry": None,  # Clear to trigger new generation
        "current_results": None  # Clear to trigger new evaluation
    }
