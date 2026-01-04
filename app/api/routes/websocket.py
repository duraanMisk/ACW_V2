"""
WebSocket endpoint for real-time optimization progress streaming
"""
import asyncio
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
    - keepalive: Periodic ping to keep connection alive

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

        # Check if session already completed before WebSocket connected
        if session.status in ["completed", "failed", "stopped"]:
            print(f"[WebSocket] Session {session_id} already {session.status}, sending final event")

            # Send final event based on status
            if session.status == "completed" and session.final_state:
                final_event = {
                    "type": "optimization_complete",
                    "timestamp": datetime.now().isoformat(),
                    "session_id": session_id,
                    "convergence_reason": session.final_state.get("convergence_reason", "Unknown"),
                    "best_design": session.final_state.get("best_design"),
                    "best_cd": session.final_state.get("best_cd"),
                    "total_iterations": session.final_state.get("iteration", 0),
                    "constraint_violations_count": len(session.final_state.get("constraint_violations", []))
                }
            elif session.status == "failed":
                final_event = {
                    "type": "error",
                    "timestamp": datetime.now().isoformat(),
                    "session_id": session_id,
                    "message": session.error or "Optimization failed",
                    "error_code": "OPTIMIZATION_FAILED"
                }
            else:  # stopped
                final_event = {
                    "type": "optimization_complete",
                    "timestamp": datetime.now().isoformat(),
                    "session_id": session_id,
                    "convergence_reason": "Manually stopped",
                    "best_design": session.final_state.get("best_design") if session.final_state else None,
                    "best_cd": session.final_state.get("best_cd") if session.final_state else float('inf'),
                    "total_iterations": session.final_state.get("iteration", 0) if session.final_state else 0,
                    "constraint_violations_count": 0
                }

            await websocket.send_json(final_event)
            await websocket.close(code=1000)
            return

        # Stream events from queue (with keepalive timeout)
        while True:
            try:
                # Wait for event with 30 second timeout
                event = await asyncio.wait_for(
                    session.state_queue.get(),
                    timeout=30.0
                )

                print(f"[WebSocket] Sending event: {event.get('type')} for session {session_id}")

                # Send event to client
                await websocket.send_json(event)

                # If optimization completed or failed, close connection gracefully
                if event.get("type") in ["optimization_complete", "error"]:
                    print(f"[WebSocket] Optimization finished, closing connection for {session_id}")
                    # Give client time to process final message
                    await asyncio.sleep(0.1)
                    await websocket.close(code=1000)
                    break

            except asyncio.TimeoutError:
                # No events in 30 seconds - send keepalive
                print(f"[WebSocket] Sending keepalive for session {session_id}")
                await websocket.send_json({
                    "type": "keepalive",
                    "timestamp": datetime.now().isoformat(),
                    "session_id": session_id,
                    "status": session.status
                })

    except WebSocketDisconnect:
        # Client disconnected - session continues running in background
        # Client can reconnect or query REST endpoints for status
        print(f"[WebSocket] Client disconnected from session {session_id}")
        pass

    except Exception as e:
        # Send error event before closing
        print(f"[WebSocket] Error for session {session_id}: {e}")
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

        try:
            await websocket.close(code=1011)
        except:
            pass