"""
CLI runner for testing the optimization graph
Usage: python -m app.cli optimize --iterations 5
"""
import argparse
import uuid
from datetime import datetime
from app.graph.graph import create_optimization_graph
from app.storage.csv_manager import create_session_directory


def run_optimization(max_iterations: int = 10):
    """
    Run optimization graph from CLI

    Args:
        max_iterations: Maximum number of iterations
    """
    # Generate session ID
    session_id = f"cli_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{str(uuid.uuid4())[:8]}"

    print(f"\n{'=' * 60}")
    print(f"CFD Optimization Agent - Phase 2 (LLM-Powered)")
    print(f"{'=' * 60}")
    print(f"Session ID: {session_id}")
    print(f"Max Iterations: {max_iterations}")
    print(f"{'=' * 60}\n")

    # Create session directory
    create_session_directory(session_id)
    print(f"[OK] Created session directory: data/sessions/{session_id}\n")

    # Initialize state
    initial_state = {
        "session_id": session_id,
        "timestamp_start": datetime.now().isoformat(),
        "iteration": 0,
        "max_iterations": max_iterations,
        "current_geometry": None,
        "current_results": None,
        "design_history": [],
        "results_history": [],
        "messages": [],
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

    # Create and run graph
    print("Building LangGraph...")
    graph = create_optimization_graph()
    print("[OK] Graph compiled successfully\n")

    print("Starting optimization...\n")
    print(f"{'Iter':<6} {'Action':<12} {'Reasoning':<45} {'Cd':<10} {'Cl':<10}")
    print("=" * 90)

    try:
        # Stream graph execution (with higher recursion limit)
        for state in graph.stream(initial_state, {"recursion_limit": 100}):
            # Extract the actual state from the graph output
            # LangGraph returns a dict with node name as key
            if isinstance(state, dict):
                # Get the first (and only) value from the dict
                state = list(state.values())[0]

            # Display progress
            iteration = state.get("iteration", 0)
            action = state.get("next_action", "")
            reasoning = state.get("reasoning", "")[:42]

            # Get current results if available
            current_results = state.get("current_results")
            cd = f"{current_results['Cd']:.4f}" if current_results else "-"
            cl = f"{current_results['Cl']:.4f}" if current_results else "-"

            print(f"{iteration:<6} {action:<12} {reasoning:<45} {cd:<10} {cl:<10}")

            # Check if converged
            if state.get("converged"):
                print("\n" + "=" * 90)
                print("OPTIMIZATION COMPLETE")
                print("=" * 90)
                print(f"Total Iterations: {state['iteration']}")
                print(f"Convergence Reason: {state['convergence_reason']}")
                print(f"\nBest Design Found:")
                if state['best_design']:
                    print(f"  Thickness: {state['best_design']['thickness']:.3f}")
                    print(f"  Max Camber: {state['best_design']['max_camber']:.3f}")
                    print(f"  Camber Position: {state['best_design']['camber_position']:.2f}")
                    print(f"  Best Cd: {state['best_cd']:.4f}")
                print(f"\nConstraint Violations: {len(state['constraint_violations'])}")
                print(f"\nResults saved to: data/sessions/{session_id}/")
                break

    except Exception as e:
        print(f"\n[ERROR] Error during optimization: {e}")
        import traceback
        traceback.print_exc()
        return 1

    print("\n" + "=" * 60)
    print("[OK] Phase 2 Test Complete")
    print("=" * 60 + "\n")

    return 0


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="CFD Optimization Agent CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Optimize command
    optimize_parser = subparsers.add_parser("optimize", help="Run optimization")
    optimize_parser.add_argument(
        "--iterations",
        type=int,
        default=10,
        help="Maximum number of iterations (default: 10)"
    )

    args = parser.parse_args()

    if args.command == "optimize":
        return run_optimization(max_iterations=args.iterations)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    exit(main())
