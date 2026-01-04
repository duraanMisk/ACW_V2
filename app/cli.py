"""
CLI runner for testing the optimization graph
Usage: python -m app.cli optimize --iterations 5
"""
import argparse
import uuid
from datetime import datetime
from app.api.services.optimization_runner import run_optimization_sync


def run_optimization(max_iterations: int = 10):
    """
    Run optimization graph from CLI

    Args:
        max_iterations: Maximum number of iterations
    """
    # Generate session ID
    session_id = f"cli_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{str(uuid.uuid4())[:8]}"

    print(f"\n{'=' * 60}")
    print(f"CFD Optimization Agent - Phase 3 (API + CLI)")
    print(f"{'=' * 60}")
    print(f"Session ID: {session_id}")
    print(f"Max Iterations: {max_iterations}")
    print(f"{'=' * 60}\n")

    print("Starting optimization...\n")
    print(f"{'Iter':<6} {'Cd':<10} {'Cl':<10} {'Status':<20}")
    print("=" * 50)

    try:
        # Use shared optimization runner (CLI mode - no state_queue)
        # Use default parameters for Phase 5 (maintains backwards compatibility)
        final_state = run_optimization_sync(
            session_id=session_id,
            max_iterations=max_iterations,
            angle_of_attack=2.0,  # Default cruise AoA
            initial_thickness=0.12,  # NACA 2412
            initial_max_camber=0.02,
            initial_camber_position=0.4,
            min_cl_constraint=0.30,  # Default constraint
            max_cd_constraint=None  # No upper Cd limit
        )

        # Display results
        print("\n" + "=" * 50)
        print("OPTIMIZATION COMPLETE")
        print("=" * 50)
        print(f"Total Iterations: {final_state.get('iteration', 0)}")
        print(f"Convergence Reason: {final_state.get('convergence_reason', 'Unknown')}")
        print(f"\nBest Design Found:")

        best_design = final_state.get('best_design')
        if best_design:
            print(f"  Thickness: {best_design['thickness']:.3f}")
            print(f"  Max Camber: {best_design['max_camber']:.3f}")
            print(f"  Camber Position: {best_design['camber_position']:.2f}")
            print(f"  Best Cd: {final_state.get('best_cd', float('inf')):.4f}")
        else:
            print("  No valid design found (all designs violated constraints)")

        print(f"\nConstraint Violations: {len(final_state.get('constraint_violations', []))}")
        print(f"\nResults saved to: data/sessions/{session_id}/")

    except Exception as e:
        print(f"\n[ERROR] Error during optimization: {e}")
        import traceback
        traceback.print_exc()
        return 1

    print("\n" + "=" * 60)
    print("[OK] Phase 3 Test Complete")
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
