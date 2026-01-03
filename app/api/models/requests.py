"""
Pydantic models for API requests
"""
from pydantic import BaseModel, Field


class StartOptimizationRequest(BaseModel):
    """Request to start a new optimization session"""
    max_iterations: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum number of optimization iterations"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "max_iterations": 10
            }
        }
