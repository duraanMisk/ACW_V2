"""
Pydantic models for API requests, responses, and events
"""
from .requests import StartOptimizationRequest
from .responses import OptimizationStatusResponse, SessionResponse
from .events import (
    WebSocketEvent,
    ConnectedEvent,
    IterationStartEvent,
    AgentDecisionEvent,
    GeometryGeneratedEvent,
    CFDResultEvent,
    OptimizationCompleteEvent,
    ErrorEvent
)

__all__ = [
    "StartOptimizationRequest",
    "OptimizationStatusResponse",
    "SessionResponse",
    "WebSocketEvent",
    "ConnectedEvent",
    "IterationStartEvent",
    "AgentDecisionEvent",
    "GeometryGeneratedEvent",
    "CFDResultEvent",
    "OptimizationCompleteEvent",
    "ErrorEvent"
]
