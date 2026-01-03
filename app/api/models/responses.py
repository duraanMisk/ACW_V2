"""
Pydantic models for API responses
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class SessionResponse(BaseModel):
    """Basic session information"""
    session_id: str
    status: str  # "queued" | "running" | "completed" | "failed" | "stopped"
    created_at: str

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "api_20260102_123456_abc12345",
                "status": "queued",
                "created_at": "2026-01-02T12:34:56.789012"
            }
        }


class OptimizationStatusResponse(BaseModel):
    """Detailed optimization status"""
    session_id: str
    status: str  # "queued" | "running" | "completed" | "failed" | "stopped"
    created_at: str
    updated_at: Optional[str] = None
    current_iteration: Optional[int] = None
    max_iterations: Optional[int] = None
    best_cd: Optional[float] = None
    convergence_reason: Optional[str] = None
    error: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "api_20260102_123456_abc12345",
                "status": "running",
                "created_at": "2026-01-02T12:34:56.789012",
                "updated_at": "2026-01-02T12:35:10.123456",
                "current_iteration": 3,
                "max_iterations": 10,
                "best_cd": 0.0245,
                "convergence_reason": None,
                "error": None
            }
        }


class BestDesignResponse(BaseModel):
    """Best design found during optimization"""
    session_id: str
    best_design: Optional[Dict[str, Any]]
    best_cd: Optional[float]
    convergence_reason: Optional[str]

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "api_20260102_123456_abc12345",
                "best_design": {
                    "thickness": 0.120,
                    "max_camber": 0.040,
                    "camber_position": 0.40,
                    "geometry_id": "geo_005"
                },
                "best_cd": 0.0245,
                "convergence_reason": "Improvement below 0.5% threshold for 2 iterations"
            }
        }


class HistoryResponse(BaseModel):
    """Complete optimization history"""
    session_id: str
    designs: list[Dict[str, Any]]
    results: list[Dict[str, Any]]

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "api_20260102_123456_abc12345",
                "designs": [
                    {"thickness": 0.12, "max_camber": 0.04, "camber_position": 0.4, "geometry_id": "geo_001"}
                ],
                "results": [
                    {"Cl": 0.45, "Cd": 0.025, "L_D": 18.0, "converged": True, "geometry_id": "geo_001"}
                ]
            }
        }
