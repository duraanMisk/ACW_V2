"""
Session manager for handling concurrent optimization sessions

This module provides thread-safe session management with:
- Concurrent optimization execution (max 5 by default)
- Real-time state streaming via asyncio.Queue
- Session lifecycle management (create, run, stop, cleanup)
"""
import asyncio
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, Optional, Any, Literal
from app.api.services.optimization_runner import run_optimization_sync
from app.config import settings


@dataclass
class OptimizationSession:
    """
    Represents an active or completed optimization session

    Attributes:
        session_id: Unique identifier
        status: Current status (queued/running/completed/failed/stopped)
        state_queue: Asyncio queue for real-time WebSocket events
        thread_future: Future for background thread execution
        final_state: Final optimization state after completion
        error: Error message if failed
        created_at: Session creation timestamp
        updated_at: Last update timestamp
        max_iterations: Maximum iterations for this session
        angle_of_attack: Angle of attack in degrees
        initial_thickness: Initial airfoil thickness
        initial_max_camber: Initial maximum camber
        initial_camber_position: Initial camber position
        min_cl_constraint: Minimum required lift coefficient
        max_cd_constraint: Optional maximum drag coefficient
        stop_flag: Dict with 'stop' key to signal termination
    """
    session_id: str
    status: Literal["queued", "running", "completed", "failed", "stopped"]
    state_queue: asyncio.Queue
    thread_future: Optional[asyncio.Future] = None
    final_state: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    max_iterations: int = 10
    angle_of_attack: float = 2.0
    initial_thickness: float = 0.12
    initial_max_camber: float = 0.02
    initial_camber_position: float = 0.4
    min_cl_constraint: float = 0.30
    max_cd_constraint: Optional[float] = None
    stop_flag: Dict[str, bool] = field(default_factory=lambda: {"stop": False})


class SessionManager:
    """
    Thread-safe manager for optimization sessions

    Handles:
    - Creating new sessions
    - Running optimizations in background threads
    - Tracking session status
    - Enforcing concurrency limits
    - Cleaning up stale sessions
    """

    def __init__(self, max_concurrent: int = 5):
        """
        Initialize session manager

        Args:
            max_concurrent: Maximum number of concurrent optimizations
        """
        self._sessions: Dict[str, OptimizationSession] = {}
        self._lock = asyncio.Lock()
        self._executor = ThreadPoolExecutor(max_workers=max_concurrent)
        self._max_concurrent = max_concurrent

    async def create_session(
        self,
        session_id: str,
        max_iterations: int,
        angle_of_attack: float,
        initial_thickness: float,
        initial_max_camber: float,
        initial_camber_position: float,
        min_cl_constraint: float,
        max_cd_constraint: Optional[float]
    ) -> OptimizationSession:
        """
        Create a new optimization session

        Args:
            session_id: Unique session identifier
            max_iterations: Maximum iterations for optimization
            angle_of_attack: Angle of attack in degrees
            initial_thickness: Initial airfoil thickness
            initial_max_camber: Initial maximum camber
            initial_camber_position: Initial camber position
            min_cl_constraint: Minimum required lift coefficient
            max_cd_constraint: Optional maximum drag coefficient

        Returns:
            Created OptimizationSession

        Raises:
            ValueError: If session_id already exists
        """
        async with self._lock:
            if session_id in self._sessions:
                raise ValueError(f"Session {session_id} already exists")

            session = OptimizationSession(
                session_id=session_id,
                status="queued",
                state_queue=asyncio.Queue(),
                max_iterations=max_iterations,
                angle_of_attack=angle_of_attack,
                initial_thickness=initial_thickness,
                initial_max_camber=initial_max_camber,
                initial_camber_position=initial_camber_position,
                min_cl_constraint=min_cl_constraint,
                max_cd_constraint=max_cd_constraint
            )

            self._sessions[session_id] = session
            return session

    async def get_session(self, session_id: str) -> Optional[OptimizationSession]:
        """
        Retrieve a session by ID

        Args:
            session_id: Session identifier

        Returns:
            OptimizationSession if found, None otherwise
        """
        async with self._lock:
            return self._sessions.get(session_id)

    async def _count_running(self) -> int:
        """
        Count number of currently running optimizations

        Returns:
            Number of sessions with status='running'
        """
        count = 0
        for session in self._sessions.values():
            if session.status == "running":
                count += 1
        return count

    async def _set_status(
        self,
        session_id: str,
        status: Literal["queued", "running", "completed", "failed", "stopped"],
        error: Optional[str] = None
    ):
        """
        Update session status

        Args:
            session_id: Session to update
            status: New status
            error: Optional error message
        """
        async with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id].status = status
                self._sessions[session_id].updated_at = datetime.now()
                if error:
                    self._sessions[session_id].error = error

    async def run_optimization(self, session_id: str):
        """
        Run optimization in background thread

        This method:
        1. Waits if at capacity
        2. Marks session as running
        3. Executes optimization in thread pool
        4. Streams events to WebSocket queue
        5. Updates final status

        Args:
            session_id: Session to run
        """
        session = await self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")

        # Wait if at capacity
        while await self._count_running() >= self._max_concurrent:
            await asyncio.sleep(1)

        # Mark as running
        await self._set_status(session_id, "running")

        # Get event loop for thread-to-async bridge
        loop = asyncio.get_event_loop()

        try:
            # Run optimization in thread pool
            final_state = await loop.run_in_executor(
                self._executor,
                run_optimization_sync,
                session_id,
                session.max_iterations,
                session.angle_of_attack,
                session.initial_thickness,
                session.initial_max_camber,
                session.initial_camber_position,
                session.min_cl_constraint,
                session.max_cd_constraint,
                session.state_queue,
                loop,
                session.stop_flag
            )

            # Update session with final state
            async with self._lock:
                session.final_state = final_state
                session.status = "completed" if not session.stop_flag.get('stop') else "stopped"
                session.updated_at = datetime.now()

        except Exception as e:
            # Mark as failed
            await self._set_status(session_id, "failed", error=str(e))

            # Send error event to queue
            error_event = {
                "type": "error",
                "timestamp": datetime.now().isoformat(),
                "session_id": session_id,
                "message": str(e),
                "error_code": "EXECUTION_ERROR"
            }
            await session.state_queue.put(error_event)

    async def stop_session(self, session_id: str) -> bool:
        """
        Stop a running optimization

        Args:
            session_id: Session to stop

        Returns:
            True if stopped successfully, False if not found or not running
        """
        session = await self.get_session(session_id)
        if not session:
            return False

        if session.status != "running":
            return False

        # Set stop flag (checked by optimization_runner)
        session.stop_flag['stop'] = True

        return True

    async def cleanup_stale_sessions(self, timeout_minutes: int = 60):
        """
        Remove sessions older than timeout

        Args:
            timeout_minutes: Age threshold for cleanup
        """
        cutoff_time = datetime.now() - timedelta(minutes=timeout_minutes)

        async with self._lock:
            stale_ids = []
            for session_id, session in self._sessions.items():
                if session.updated_at < cutoff_time:
                    if session.status in ["completed", "failed", "stopped"]:
                        stale_ids.append(session_id)

            for session_id in stale_ids:
                del self._sessions[session_id]

    async def get_all_sessions(self) -> Dict[str, OptimizationSession]:
        """
        Get all sessions (for debugging/monitoring)

        Returns:
            Dictionary of all sessions
        """
        async with self._lock:
            return self._sessions.copy()


# Global session manager instance
session_manager = SessionManager(
    max_concurrent=getattr(settings, 'max_concurrent_optimizations', 5)
)
