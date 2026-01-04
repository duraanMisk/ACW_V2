"""
Shared optimization runner for CLI and API

This module provides the core optimization logic that can be run either:
- Synchronously in CLI mode (no state_queue)
- In a background thread for API mode (with state_queue for WebSocket streaming)
"""
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from app.graph.graph import create_optimization_graph
from app.graph.state import OptimizationState
from app.storage.csv_manager import create_session_directory


def build_initial_state(
    session_id: str,
    max_iterations: int,
    angle_of_attack: float,
    initial_thickness: float,
    initial_max_camber: float,
    initial_camber_position: float,
    min_cl_constraint: float,
    max_cd_constraint: Optional[float]
) -> Dict[str, Any]:
    """
    Build initial state for optimization

    Args:
        session_id: Unique session identifier
        max_iterations: Maximum number of iterations
        angle_of_attack: Angle of attack in degrees
        initial_thickness: Initial airfoil thickness (fraction)
        initial_max_camber: Initial maximum camber (fraction)
        initial_camber_position: Initial camber position (fraction)
        min_cl_constraint: Minimum required lift coefficient
        max_cd_constraint: Optional maximum drag coefficient

    Returns:
        Initial state dictionary
    """
    return {
        "session_id": session_id,
        "timestamp_start": datetime.now().isoformat(),
        "iteration": 0,
        "max_iterations": max_iterations,

        # User configuration
        "angle_of_attack": angle_of_attack,
        "min_cl_constraint": min_cl_constraint,
        "max_cd_constraint": max_cd_constraint,
        "initial_thickness": initial_thickness,
        "initial_max_camber": initial_max_camber,
        "initial_camber_position": initial_camber_position,

        # Optimization state
        "current_geometry": None,
        "current_results": None,
        "design_history": [],
        "results_history": [],
        "next_action": "generate",
        "reasoning": "",
        "best_design": None,
        "best_cd": float('inf'),
        "improvement_history": [],
        "converged": False,
        "convergence_reason": "",
        "constraint_violations": [],
        "retry_count": 0,
        "last_error": None
    }


def extract_state(graph_output: Any) -> Dict[str, Any]:
    """
    Extract state dict from LangGraph output

    LangGraph returns a dict with node name as key. This extracts the actual state.

    Args:
        graph_output: Raw output from graph.stream()

    Returns:
        State dictionary
    """
    if isinstance(graph_output, dict):
        # Get the first (and only) value from the dict
        return list(graph_output.values())[0]
    return graph_output


def build_websocket_event(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build WebSocket event from state update

    Args:
        state: Current optimization state

    Returns:
        WebSocket event dictionary
    """
    timestamp = datetime.now().isoformat()
    session_id = state.get("session_id", "unknown")
    iteration = state.get("iteration", 0)

    # Check for convergence
    if state.get("converged"):
        return {
            "type": "optimization_complete",
            "timestamp": timestamp,
            "session_id": session_id,
            "convergence_reason": state.get("convergence_reason", "Unknown"),
            "best_design": state.get("best_design"),
            "best_cd": state.get("best_cd"),
            "total_iterations": iteration,
            "constraint_violations_count": len(state.get("constraint_violations", []))
        }

    # Check for agent decision
    if state.get("next_action") and state.get("reasoning"):
        return {
            "type": "agent_decision",
            "timestamp": timestamp,
            "session_id": session_id,
            "action": state.get("next_action"),
            "reasoning": state.get("reasoning"),
            "iteration": iteration
        }

    # Check for new geometry
    current_geometry = state.get("current_geometry")
    if current_geometry and not state.get("current_results"):
        return {
            "type": "geometry_generated",
            "timestamp": timestamp,
            "session_id": session_id,
            "geometry": current_geometry,
            "iteration": iteration
        }

    # Check for CFD results
    current_results = state.get("current_results")
    if current_results:
        # Check constraints dynamically
        min_cl = state.get("min_cl_constraint", 0.30)
        constraint_satisfied = current_results.get("Cl", 0) >= min_cl

        # Optional: Check max_cd_constraint
        if state.get("max_cd_constraint"):
            max_cd = state["max_cd_constraint"]
            constraint_satisfied = constraint_satisfied and current_results.get("Cd", float('inf')) <= max_cd

        # Calculate improvement
        improvement_history = state.get("improvement_history", [])
        improvement_pct = improvement_history[-1] if improvement_history else 0.0
        improved = improvement_pct > 0

        return {
            "type": "cfd_result",
            "timestamp": timestamp,
            "session_id": session_id,
            "results": current_results,
            "constraint_satisfied": constraint_satisfied,
            "improved": improved,
            "improvement_pct": improvement_pct,
            "iteration": iteration
        }

    # Default: iteration start
    return {
        "type": "iteration_start",
        "timestamp": timestamp,
        "session_id": session_id,
        "iteration": iteration
    }


def run_optimization_sync(
    session_id: str,
    max_iterations: int,
    angle_of_attack: float,
    initial_thickness: float,
    initial_max_camber: float,
    initial_camber_position: float,
    min_cl_constraint: float,
    max_cd_constraint: Optional[float],
    state_queue: Optional[asyncio.Queue] = None,
    loop: Optional[asyncio.AbstractEventLoop] = None,
    stop_flag: Optional[Dict[str, bool]] = None
) -> OptimizationState:
    """
    Run optimization graph synchronously

    This function can be called in two modes:
    1. CLI mode: state_queue=None, runs synchronously with no streaming
    2. API mode: state_queue provided, streams events to WebSocket clients

    Args:
        session_id: Unique session identifier
        max_iterations: Maximum number of iterations
        angle_of_attack: Angle of attack in degrees
        initial_thickness: Initial airfoil thickness
        initial_max_camber: Initial maximum camber
        initial_camber_position: Initial camber position
        min_cl_constraint: Minimum required lift coefficient
        max_cd_constraint: Optional maximum drag coefficient
        state_queue: Optional asyncio.Queue for streaming events (API mode)
        loop: Optional event loop for async queue operations (API mode)
        stop_flag: Optional dict with 'stop' key to signal early termination

    Returns:
        Final optimization state

    Raises:
        Exception: Any errors during optimization are propagated
    """
    # Create session directory
    create_session_directory(session_id)

    # Build initial state
    initial_state = build_initial_state(
        session_id=session_id,
        max_iterations=max_iterations,
        angle_of_attack=angle_of_attack,
        initial_thickness=initial_thickness,
        initial_max_camber=initial_max_camber,
        initial_camber_position=initial_camber_position,
        min_cl_constraint=min_cl_constraint,
        max_cd_constraint=max_cd_constraint
    )

    # Compile graph
    graph = create_optimization_graph()

    # Track final state
    final_state = initial_state

    try:
        # Stream graph execution
        for state_update in graph.stream(initial_state, {"recursion_limit": 100}):
            # Extract state from graph output
            state = extract_state(state_update)
            final_state = state

            # If API mode, stream to WebSocket queue
            if state_queue and loop:
                event = build_websocket_event(state)
                # Bridge sync thread to async queue
                asyncio.run_coroutine_threadsafe(
                    state_queue.put(event),
                    loop
                )

            # Check for stop signal (API mode)
            if stop_flag and stop_flag.get('stop', False):
                # Send stopped event
                if state_queue and loop:
                    stopped_event = {
                        "type": "optimization_complete",
                        "timestamp": datetime.now().isoformat(),
                        "session_id": session_id,
                        "convergence_reason": "Manually stopped",
                        "best_design": state.get("best_design"),
                        "best_cd": state.get("best_cd"),
                        "total_iterations": state.get("iteration", 0),
                        "constraint_violations_count": len(state.get("constraint_violations", []))
                    }
                    asyncio.run_coroutine_threadsafe(
                        state_queue.put(stopped_event),
                        loop
                    )
                break

            # Check if converged
            if state.get("converged"):
                break

    except Exception as e:
        # Send error event if in API mode
        if state_queue and loop:
            error_event = {
                "type": "error",
                "timestamp": datetime.now().isoformat(),
                "session_id": session_id,
                "message": str(e),
                "error_code": "OPTIMIZATION_ERROR"
            }
            asyncio.run_coroutine_threadsafe(
                state_queue.put(error_event),
                loop
            )
        raise

    return final_state
