"""
LangGraph state machine assembly
"""
from langgraph.graph import StateGraph, END
from app.graph.state import OptimizationState
from app.graph.nodes import (
    agent_planner_node,
    generate_geometry_node,
    run_cfd_node,
    check_convergence_node,
    increment_iteration_node
)


def route_agent_action(state: OptimizationState) -> str:
    """
    Conditional edge: Route based on agent's decision

    Decision tree:
    - "generate" → generate_geometry_node
    - "evaluate" → run_cfd_node
    - Invalid → agent_planner_node (retry)

    Note: Convergence checking is now automatic after evaluation
    """
    action = state["next_action"]

    action_map = {
        "generate": "generate_geometry",
        "evaluate": "run_cfd"
    }

    return action_map.get(action, "agent_planner")  # Retry if invalid


def should_continue(state: OptimizationState) -> str:
    """
    Conditional edge: After convergence check, loop or end?

    Returns:
        "end" if converged, "increment" to continue
    """
    if state["converged"]:
        return "end"
    return "increment"


def create_optimization_graph():
    """
    Build the LangGraph state machine

    Graph Flow:
        START
          ↓
        agent_planner ←──────────────────┐
          ↓ (conditional)                │
        ┌─┴─┬──────────┐                 │
        │   │                            │
    generate run_cfd                     │
        │   │                            │
        │   ↓                            │
        │  check_convergence             │
        │   ↓                            │
        │  converged? ────NO───▶ increment ──┘
        │   │
        │  YES
        │   ↓
        │  END
        │
        └──▶ agent_planner (for evaluation)

    Returns:
        Compiled LangGraph executable
    """
    workflow = StateGraph(OptimizationState)

    # Add nodes
    workflow.add_node("agent_planner", agent_planner_node)
    workflow.add_node("generate_geometry", generate_geometry_node)
    workflow.add_node("run_cfd", run_cfd_node)
    workflow.add_node("check_convergence", check_convergence_node)
    workflow.add_node("increment", increment_iteration_node)

    # Set entry point
    workflow.set_entry_point("agent_planner")

    # Conditional routing from agent
    workflow.add_conditional_edges(
        "agent_planner",
        route_agent_action,
        {
            "generate_geometry": "generate_geometry",
            "run_cfd": "run_cfd",
            "agent_planner": "agent_planner"  # Retry loop
        }
    )

    # After generate, return to agent for evaluation decision
    workflow.add_edge("generate_geometry", "agent_planner")

    # After evaluation, automatically check convergence
    workflow.add_edge("run_cfd", "check_convergence")

    # Convergence check branches
    workflow.add_conditional_edges(
        "check_convergence",
        should_continue,
        {
            "end": END,
            "increment": "increment"
        }
    )

    # After increment, loop back to planning
    workflow.add_edge("increment", "agent_planner")

    return workflow.compile()
