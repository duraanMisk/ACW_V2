"""
WebSocket endpoint for real-time optimization progress streaming
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.api.services.session_manager import session_manager
from datetime import datetime


router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time optimization updates

    Streams events from the optimization as they occur:
    - connected: Initial connection confirmation
    - iteration_start: New iteration begins
    - agent_decision: LLM makes a decision
    - geometry_generated: New design created
    - cfd_result: Simulation completed
    - optimization_complete: Optimization finished
    - error: Error occurred

    Args:
        websocket: WebSocket connection
        session_id: Session to stream

    Example:
        ws://localhost:8000/ws/api_20260102_123456_abc12345

        Events received:
        {"type": "connected", "session_id": "...", "status": "running"}
        {"type": "iteration_start", "iteration": 1, ...}
        {"type": "agent_decision", "action": "generate", "reasoning": "...", ...}
        {"type": "geometry_generated", "geometry": {...}, ...}
        {"type": "cfd_result", "results": {...}, "improved": true, ...}
        ...
        {"type": "optimization_complete", "convergence_reason": "...", ...}
    """
    # Accept WebSocket connection
    await websocket.accept()

    # Verify session exists
    session = await session_manager.get_session(session_id)
    if not session:
        await websocket.send_json({
            "type": "error",
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "message": f"Session {session_id} not found",
            "error_code": "SESSION_NOT_FOUND"
        })
        await websocket.close(code=4004)
        return

    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connected",
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "status": session.status
        })

        # Stream events from queue
        while True:
            # Get next event from session queue (blocks until available)
            event = await session.state_queue.get()

            # Send event to client
            await websocket.send_json(event)

            # If optimization completed or failed, close connection
            if event.get("type") in ["optimization_complete", "error"]:
                # Allow client to process final message
                await websocket.close(code=1000)
                break

    except WebSocketDisconnect:
        # Client disconnected - session continues running in background
        # Client can reconnect or query REST endpoints for status
        pass

    except Exception as e:
        # Send error event before closing
        try:
            await websocket.send_json({
                "type": "error",
                "timestamp": datetime.now().isoformat(),
                "session_id": session_id,
                "message": str(e),
                "error_code": "WEBSOCKET_ERROR"
            })
        except:
            pass  # Connection might already be closed

        await websocket.close(code=1011)
