"""
NACA airfoil geometry generation
"""
from typing import List, Optional, Dict
import numpy as np
from app.graph.state import GeometryParams, AeroResults


def generate_geometry(
    history: List[GeometryParams],
    results: List[AeroResults],
    iteration: int,
    initial_geometry: Optional[Dict[str, float]] = None,
    min_cl_constraint: float = 0.30
) -> GeometryParams:
    """
    Generate next airfoil candidate using trust-region optimization

    Strategy:
    - Iteration 0: Start with baseline NACA 2412
    - Subsequent: Use gradient estimates from history to guide search
    - Constraints: Keep within valid NACA parameter bounds

    Args:
        history: All geometries tried so far
        results: Aerodynamic results for each geometry
        iteration: Current iteration number

    Returns:
        New geometry to evaluate
    """
    # First iteration: Baseline design
    if iteration == 0:
        if initial_geometry:
            return GeometryParams(
                thickness=initial_geometry["thickness"],
                max_camber=initial_geometry["max_camber"],
                camber_position=initial_geometry["camber_position"],
                geometry_id=f"geo_{iteration:03d}"
            )
        else:
            # Default to NACA 2412 (backwards compatibility)
            return GeometryParams(
                thickness=0.12,  # 12% thickness
                max_camber=0.02,  # 2% camber
                camber_position=0.4,  # 40% chord
                geometry_id=f"geo_{iteration:03d}"
            )

    # Find best valid design so far using dynamic constraint
    valid_results = [r for r in results if r["Cl"] >= min_cl_constraint]

    if not valid_results:
        # No valid designs yet, random sample
        return _random_geometry(iteration)

    # Get best design
    best_idx = int(np.argmin([r["Cd"] for r in valid_results]))
    best_geometry = history[best_idx]

    # Trust-region perturbation
    trust_radius = 0.02 * (0.9 ** iteration)  # Shrinking trust region

    new_thickness = np.clip(
        best_geometry["thickness"] + np.random.uniform(-trust_radius, trust_radius),
        0.08, 0.20
    )
    new_camber = np.clip(
        best_geometry["max_camber"] + np.random.uniform(-trust_radius, trust_radius),
        0.0, 0.08
    )
    new_camber_pos = np.clip(
        best_geometry["camber_position"] + np.random.uniform(-trust_radius, trust_radius),
        0.2, 0.6
    )

    return GeometryParams(
        thickness=round(float(new_thickness), 3),
        max_camber=round(float(new_camber), 3),
        camber_position=round(float(new_camber_pos), 2),
        geometry_id=f"geo_{iteration:03d}"
    )


def _random_geometry(iteration: int) -> GeometryParams:
    """Generate random geometry within bounds"""
    return GeometryParams(
        thickness=round(float(np.random.uniform(0.08, 0.20)), 3),
        max_camber=round(float(np.random.uniform(0.0, 0.08)), 3),
        camber_position=round(float(np.random.uniform(0.2, 0.6)), 2),
        geometry_id=f"geo_{iteration:03d}"
    )
