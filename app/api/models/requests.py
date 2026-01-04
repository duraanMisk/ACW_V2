"""
Pydantic models for API requests
"""
from typing import Optional
from pydantic import BaseModel, Field


class StartOptimizationRequest(BaseModel):
    """Request to start a new optimization session"""
    max_iterations: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum number of optimization iterations"
    )

    # Angle of Attack
    angle_of_attack: float = Field(
        default=2.0,
        ge=-5.0,
        le=15.0,
        description="Angle of attack in degrees (affects Cl baseline)"
    )

    # Initial Geometry
    initial_thickness: float = Field(
        default=0.12,
        ge=0.08,
        le=0.20,
        description="Initial airfoil thickness (fraction of chord)"
    )
    initial_max_camber: float = Field(
        default=0.02,
        ge=0.0,
        le=0.08,
        description="Initial maximum camber (fraction of chord)"
    )
    initial_camber_position: float = Field(
        default=0.4,
        ge=0.2,
        le=0.6,
        description="Initial camber position (fraction of chord)"
    )

    # Constraints
    min_cl_constraint: float = Field(
        default=0.30,
        ge=0.0,
        le=2.0,
        description="Minimum required lift coefficient"
    )
    max_cd_constraint: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional maximum drag coefficient"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "max_iterations": 10,
                "angle_of_attack": 2.0,
                "initial_thickness": 0.12,
                "initial_max_camber": 0.02,
                "initial_camber_position": 0.4,
                "min_cl_constraint": 0.30,
                "max_cd_constraint": None
            }
        }
