"""
Pydantic models for WebSocket events
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, Literal
from datetime import datetime


class WebSocketEvent(BaseModel):
    """Base event structure for all WebSocket messages"""
    type: str
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    session_id: str


class ConnectedEvent(WebSocketEvent):
    """Sent when client successfully connects to WebSocket"""
    type: Literal["connected"] = "connected"
    status: str  # Current optimization status

    class Config:
        json_schema_extra = {
            "example": {
                "type": "connected",
                "timestamp": "2026-01-02T12:34:56.789012",
                "session_id": "api_20260102_123456_abc12345",
                "status": "running"
            }
        }


class IterationStartEvent(WebSocketEvent):
    """Sent when a new iteration begins"""
    type: Literal["iteration_start"] = "iteration_start"
    iteration: int

    class Config:
        json_schema_extra = {
            "example": {
                "type": "iteration_start",
                "timestamp": "2026-01-02T12:34:57.123456",
                "session_id": "api_20260102_123456_abc12345",
                "iteration": 3
            }
        }


class AgentDecisionEvent(WebSocketEvent):
    """Sent when LLM makes a decision"""
    type: Literal["agent_decision"] = "agent_decision"
    action: Literal["generate", "evaluate"]
    reasoning: str
    iteration: int

    class Config:
        json_schema_extra = {
            "example": {
                "type": "agent_decision",
                "timestamp": "2026-01-02T12:34:58.234567",
                "session_id": "api_20260102_123456_abc12345",
                "action": "generate",
                "reasoning": "Need to explore thinner airfoils to reduce drag",
                "iteration": 3
            }
        }


class GeometryGeneratedEvent(WebSocketEvent):
    """Sent when new geometry is generated"""
    type: Literal["geometry_generated"] = "geometry_generated"
    geometry: Dict[str, Any]
    iteration: int

    class Config:
        json_schema_extra = {
            "example": {
                "type": "geometry_generated",
                "timestamp": "2026-01-02T12:34:59.345678",
                "session_id": "api_20260102_123456_abc12345",
                "geometry": {
                    "thickness": 0.115,
                    "max_camber": 0.038,
                    "camber_position": 0.42,
                    "geometry_id": "geo_004"
                },
                "iteration": 3
            }
        }


class CFDResultEvent(WebSocketEvent):
    """Sent when CFD simulation completes"""
    type: Literal["cfd_result"] = "cfd_result"
    results: Dict[str, Any]
    constraint_satisfied: bool
    improved: bool
    improvement_pct: float
    iteration: int

    class Config:
        json_schema_extra = {
            "example": {
                "type": "cfd_result",
                "timestamp": "2026-01-02T12:35:00.456789",
                "session_id": "api_20260102_123456_abc12345",
                "results": {
                    "Cl": 0.452,
                    "Cd": 0.0242,
                    "L_D": 18.68,
                    "converged": True,
                    "geometry_id": "geo_004"
                },
                "constraint_satisfied": True,
                "improved": True,
                "improvement_pct": 1.2,
                "iteration": 3
            }
        }


class OptimizationCompleteEvent(WebSocketEvent):
    """Sent when optimization finishes"""
    type: Literal["optimization_complete"] = "optimization_complete"
    convergence_reason: str
    best_design: Optional[Dict[str, Any]]
    best_cd: Optional[float]
    total_iterations: int
    constraint_violations_count: int

    class Config:
        json_schema_extra = {
            "example": {
                "type": "optimization_complete",
                "timestamp": "2026-01-02T12:35:15.567890",
                "session_id": "api_20260102_123456_abc12345",
                "convergence_reason": "Improvement below 0.5% threshold for 2 iterations",
                "best_design": {
                    "thickness": 0.115,
                    "max_camber": 0.038,
                    "camber_position": 0.42,
                    "geometry_id": "geo_004"
                },
                "best_cd": 0.0242,
                "total_iterations": 8,
                "constraint_violations_count": 1
            }
        }


class ErrorEvent(WebSocketEvent):
    """Sent when an error occurs"""
    type: Literal["error"] = "error"
    message: str
    error_code: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "type": "error",
                "timestamp": "2026-01-02T12:35:05.678901",
                "session_id": "api_20260102_123456_abc12345",
                "message": "AWS Bedrock API rate limit exceeded",
                "error_code": "RATE_LIMIT"
            }
        }
