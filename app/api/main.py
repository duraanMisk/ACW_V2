"""
FastAPI application for CFD Optimization API

Provides REST + WebSocket interface for real-time optimization control.
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import optimization, websocket
from app.api.services.session_manager import session_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan manager

    Handles startup and shutdown tasks:
    - Startup: Launch background cleanup task
    - Shutdown: Cleanup resources
    """
    # Startup: Launch session cleanup task
    cleanup_task = asyncio.create_task(cleanup_loop())

    yield

    # Shutdown: Cancel cleanup task
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        pass


async def cleanup_loop():
    """
    Background task to cleanup stale sessions

    Runs every 5 minutes to remove completed/failed sessions older than timeout.
    """
    while True:
        try:
            await asyncio.sleep(300)  # Every 5 minutes
            await session_manager.cleanup_stale_sessions(
                timeout_minutes=settings.session_timeout_minutes
            )
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"[ERROR] Cleanup task failed: {e}")


# Create FastAPI application
app = FastAPI(
    title="ACW_v2 CFD Optimization API",
    description="AI-powered airfoil optimization agent with real-time progress streaming",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# Include routers
app.include_router(optimization.router)
app.include_router(websocket.router)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "ACW_v2 CFD Optimization API",
        "status": "operational",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check"""
    sessions = await session_manager.get_all_sessions()
    running_count = sum(1 for s in sessions.values() if s.status == "running")

    return {
        "status": "healthy",
        "total_sessions": len(sessions),
        "running_sessions": running_count,
        "max_concurrent": settings.max_concurrent_optimizations
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
