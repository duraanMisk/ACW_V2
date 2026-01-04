"""
REST API endpoints for optimization control
"""
import asyncio
import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException
from app.api.models.requests import StartOptimizationRequest
from app.api.models.responses import (
    SessionResponse,
    OptimizationStatusResponse,
    BestDesignResponse,
    HistoryResponse
)
from app.api.services.session_manager import session_manager
from app.storage.csv_manager import load_history_csv


router = APIRouter(prefix="/api/optimize", tags=["optimization"])


@router.post("", status_code=201, response_model=SessionResponse)
async def start_optimization(request: StartOptimizationRequest):
    """
    Start a new optimization session

    Creates a new optimization session and launches it in the background.
    Returns immediately with session ID for tracking progress.

    Args:
        request: Optimization parameters

    Returns:
        SessionResponse with session_id and initial status

    Example:
        POST /api/optimize
        {
            "max_iterations": 10
        }

        Response:
        {
            "session_id": "api_20260102_123456_abc12345",
            "status": "queued",
            "created_at": "2026-01-02T12:34:56.789012"
        }
    """
    # Generate unique session ID
    session_id = f"api_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"

    # Create session
    try:
        session = await session_manager.create_session(
            session_id=session_id,
            max_iterations=request.max_iterations,
            angle_of_attack=request.angle_of_attack,
            initial_thickness=request.initial_thickness,
            initial_max_camber=request.initial_max_camber,
            initial_camber_position=request.initial_camber_position,
            min_cl_constraint=request.min_cl_constraint,
            max_cd_constraint=request.max_cd_constraint
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Launch background optimization
    asyncio.create_task(session_manager.run_optimization(session_id))

    return SessionResponse(
        session_id=session_id,
        status=session.status,
        created_at=session.created_at.isoformat()
    )


@router.get("/{session_id}/status", response_model=OptimizationStatusResponse)
async def get_status(session_id: str):
    """
    Get current optimization status

    Args:
        session_id: Session identifier

    Returns:
        OptimizationStatusResponse with current status and progress

    Raises:
        HTTPException: 404 if session not found

    Example:
        GET /api/optimize/api_20260102_123456_abc12345/status

        Response:
        {
            "session_id": "api_20260102_123456_abc12345",
            "status": "running",
            "created_at": "2026-01-02T12:34:56.789012",
            "updated_at": "2026-01-02T12:35:10.123456",
            "current_iteration": 3,
            "max_iterations": 10,
            "best_cd": 0.0245,
            "convergence_reason": null,
            "error": null
        }
    """
    session = await session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    # Extract current iteration from final_state if available
    current_iteration = None
    best_cd = None
    convergence_reason = None

    if session.final_state:
        current_iteration = session.final_state.get("iteration")
        best_cd = session.final_state.get("best_cd")
        if best_cd == float('inf'):
            best_cd = None
        convergence_reason = session.final_state.get("convergence_reason")

    return OptimizationStatusResponse(
        session_id=session_id,
        status=session.status,
        created_at=session.created_at.isoformat(),
        updated_at=session.updated_at.isoformat() if session.updated_at else None,
        current_iteration=current_iteration,
        max_iterations=session.max_iterations,
        best_cd=best_cd,
        convergence_reason=convergence_reason,
        error=session.error
    )


@router.get("/{session_id}/history", response_model=HistoryResponse)
async def get_history(session_id: str):
    """
    Fetch complete iteration history

    Retrieves all designs and results from CSV files.

    Args:
        session_id: Session identifier

    Returns:
        HistoryResponse with designs and results

    Raises:
        HTTPException: 404 if session not found or no data available

    Example:
        GET /api/optimize/api_20260102_123456_abc12345/history

        Response:
        {
            "session_id": "api_20260102_123456_abc12345",
            "designs": [...],
            "results": [...]
        }
    """
    session = await session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    try:
        # Load from CSV files
        designs, results = load_history_csv(session_id)

        return HistoryResponse(
            session_id=session_id,
            designs=[dict(d) for d in designs],
            results=[dict(r) for r in results]
        )
    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail=f"No history data found for session {session_id}"
        )


@router.get("/{session_id}/best", response_model=BestDesignResponse)
async def get_best(session_id: str):
    """
    Get best design found

    Retrieves the optimal design from completed or running optimization.

    Args:
        session_id: Session identifier

    Returns:
        BestDesignResponse with best design and Cd value

    Raises:
        HTTPException: 404 if session not found or no valid design exists

    Example:
        GET /api/optimize/api_20260102_123456_abc12345/best

        Response:
        {
            "session_id": "api_20260102_123456_abc12345",
            "best_design": {
                "thickness": 0.120,
                "max_camber": 0.040,
                "camber_position": 0.40,
                "geometry_id": "geo_005"
            },
            "best_cd": 0.0245,
            "convergence_reason": "Improvement below 0.5% threshold"
        }
    """
    session = await session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    if not session.final_state:
        raise HTTPException(
            status_code=404,
            detail=f"No results available yet for session {session_id}"
        )

    best_design = session.final_state.get("best_design")
    best_cd = session.final_state.get("best_cd")

    if not best_design or best_cd == float('inf'):
        raise HTTPException(
            status_code=404,
            detail=f"No valid design found for session {session_id} (all designs violated constraints)"
        )

    return BestDesignResponse(
        session_id=session_id,
        best_design=best_design,
        best_cd=best_cd,
        convergence_reason=session.final_state.get("convergence_reason")
    )


@router.delete("/{session_id}")
async def stop_optimization(session_id: str):
    """
    Stop a running optimization

    Gracefully stops an in-progress optimization. The session will complete
    its current iteration and then terminate.

    Args:
        session_id: Session identifier

    Returns:
        Success message

    Raises:
        HTTPException: 404 if session not found or not running

    Example:
        DELETE /api/optimize/api_20260102_123456_abc12345

        Response:
        {
            "message": "Optimization stopped",
            "session_id": "api_20260102_123456_abc12345"
        }
    """
    success = await session_manager.stop_session(session_id)

    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Session {session_id} not found or not running"
        )

    return {
        "message": "Optimization stopped",
        "session_id": session_id
    }
