"""
CSV storage operations for optimization history
"""
import csv
import json
from pathlib import Path
from typing import List, Tuple, Optional
from app.graph.state import GeometryParams, AeroResults, OptimizationState
from app.config import settings


def create_session_directory(session_id: str) -> Path:
    """
    Create directory structure for a new optimization session

    Args:
        session_id: Unique session identifier

    Returns:
        Path to session directory
    """
    session_dir = settings.sessions_dir / session_id
    session_dir.mkdir(parents=True, exist_ok=True)

    # Initialize CSV files with headers
    design_file = session_dir / "design_history.csv"
    results_file = session_dir / "results_history.csv"

    # Write design history header
    with open(design_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["iteration", "geometry_id", "thickness", "max_camber", "camber_position"])

    # Write results history header
    with open(results_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["iteration", "geometry_id", "Cl", "Cd", "L_D", "converged"])

    return session_dir


def save_to_history(
    session_id: str,
    geometry: GeometryParams,
    results: AeroResults,
    iteration: Optional[int] = None
) -> None:
    """
    Append geometry and results to CSV files

    Args:
        session_id: Session identifier
        geometry: Geometry parameters
        results: Aerodynamic results
        iteration: Iteration number (optional, for display purposes)
    """
    session_dir = settings.sessions_dir / session_id

    # Append to design history
    design_file = session_dir / "design_history.csv"
    with open(design_file, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            iteration if iteration is not None else "",
            geometry["geometry_id"],
            geometry["thickness"],
            geometry["max_camber"],
            geometry["camber_position"]
        ])

    # Append to results history
    results_file = session_dir / "results_history.csv"
    with open(results_file, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            iteration if iteration is not None else "",
            results["geometry_id"],
            results["Cl"],
            results["Cd"],
            results["L_D"],
            results["converged"]
        ])


def save_state_snapshot(session_id: str, state: OptimizationState) -> None:
    """
    Save current state as JSON snapshot

    Args:
        session_id: Session identifier
        state: Current optimization state
    """
    session_dir = settings.sessions_dir / session_id
    state_file = session_dir / "state.json"

    # Convert state to serializable format
    state_dict = dict(state)
    # Remove non-serializable fields (messages)
    if "messages" in state_dict:
        state_dict["messages"] = [
            {"type": type(msg).__name__, "content": str(msg.content)}
            for msg in state_dict["messages"]
        ]

    with open(state_file, "w") as f:
        json.dump(state_dict, f, indent=2, default=str)


def load_history_csv(session_id: str) -> Tuple[List[GeometryParams], List[AeroResults]]:
    """
    Load optimization history from CSV files

    Args:
        session_id: Session identifier

    Returns:
        Tuple of (design_history, results_history)
    """
    session_dir = settings.sessions_dir / session_id
    design_file = session_dir / "design_history.csv"
    results_file = session_dir / "results_history.csv"

    designs = []
    results = []

    # Load designs
    if design_file.exists():
        with open(design_file, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                designs.append(GeometryParams(
                    thickness=float(row["thickness"]),
                    max_camber=float(row["max_camber"]),
                    camber_position=float(row["camber_position"]),
                    geometry_id=row["geometry_id"]
                ))

    # Load results
    if results_file.exists():
        with open(results_file, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                results.append(AeroResults(
                    Cl=float(row["Cl"]),
                    Cd=float(row["Cd"]),
                    L_D=float(row["L_D"]),
                    converged=row["converged"].lower() == "true",
                    geometry_id=row["geometry_id"]
                ))

    return designs, results


def load_session_state(session_id: str) -> Optional[dict]:
    """
    Load state snapshot from JSON

    Args:
        session_id: Session identifier

    Returns:
        State dictionary or None if not found
    """
    session_dir = settings.sessions_dir / session_id
    state_file = session_dir / "state.json"

    if not state_file.exists():
        return None

    with open(state_file, "r") as f:
        return json.load(f)
