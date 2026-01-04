"""
LangGraph state schema - single source of truth for optimization
"""
from typing import TypedDict, List, Optional, Annotated
import operator


class GeometryParams(TypedDict):
    """NACA airfoil parameters"""
    thickness: float  # 0.08 - 0.20 (8% - 20% chord)
    max_camber: float  # 0.0 - 0.08 (0% - 8% chord)
    camber_position: float  # 0.2 - 0.6 (20% - 60% chord)
    geometry_id: str  # Unique identifier (e.g., "geo_001")


class AeroResults(TypedDict):
    """Aerodynamic simulation results"""
    Cl: float  # Lift coefficient
    Cd: float  # Drag coefficient
    L_D: float  # Lift-to-drag ratio
    converged: bool  # CFD convergence flag
    geometry_id: str  # Links to geometry


class OptimizationState(TypedDict):
    """
    LangGraph state - all data flows through this schema

    Note: Fields with Annotated[List, operator.add] append to existing list
          rather than replacing it (LangGraph convention)
    """

    # ===== Session Metadata =====
    session_id: str
    timestamp_start: str  # ISO format

    # ===== Iteration Tracking =====
    iteration: int  # Current iteration (0-indexed)
    max_iterations: int  # Stop condition

    # ===== User Configuration =====
    angle_of_attack: float  # Degrees, affects Cl calculation
    min_cl_constraint: float  # User-defined minimum Cl
    max_cd_constraint: Optional[float]  # User-defined maximum Cd (optional)

    # Initial geometry (only used at iteration 0)
    initial_thickness: float
    initial_max_camber: float
    initial_camber_position: float

    # ===== Current Candidate =====
    current_geometry: Optional[GeometryParams]  # Geometry being evaluated
    current_results: Optional[AeroResults]  # Results of current geometry

    # ===== Full History (Append-Only) =====
    design_history: Annotated[List[GeometryParams], operator.add]
    results_history: Annotated[List[AeroResults], operator.add]

    # ===== Agent Decision-Making =====
    next_action: str  # "generate" | "evaluate" | "converged"
    reasoning: str  # Agent's explanation for action

    # ===== Optimization Tracking =====
    best_design: Optional[GeometryParams]
    best_cd: float  # Best drag coefficient found
    improvement_history: Annotated[List[float], operator.add]  # % improvement each iter

    # ===== Convergence State =====
    converged: bool
    convergence_reason: str  # "max_iterations" | "improvement_threshold" | "manual_stop"

    # ===== Constraint Tracking =====
    constraint_violations: Annotated[List[str], operator.add]

    # ===== Error Handling =====
    retry_count: int
    last_error: Optional[str]
