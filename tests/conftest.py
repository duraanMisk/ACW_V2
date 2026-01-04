"""
Shared pytest fixtures for Phase 2 tests

This module provides common fixtures for:
- Session management (unique test session IDs)
- AWS credentials verification
- Auto-cleanup of test sessions
- Performance tracking
"""
import pytest
import os
import shutil
import time
import uuid
from datetime import datetime
from pathlib import Path
from app.config import settings
from app.graph.state import GeometryParams, AeroResults


@pytest.fixture(scope="session")
def test_aws_credentials():
    """
    Verify AWS credentials are configured for Bedrock tests

    Skip tests if AWS credentials are not available
    """
    # Check for AWS credentials in environment or config
    has_credentials = (
        (settings.aws_access_key_id and settings.aws_secret_access_key) or
        settings.aws_profile or
        os.environ.get("AWS_ACCESS_KEY_ID")
    )

    if not has_credentials:
        pytest.skip("AWS credentials not configured - skipping Bedrock integration tests")

    return True


@pytest.fixture
def test_session_id():
    """
    Generate unique test session ID with 'test_' prefix

    Returns:
        str: Unique session ID for this test
    """
    return f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"


@pytest.fixture
def mock_initial_state(test_session_id):
    """
    Create initial OptimizationState for testing

    Args:
        test_session_id: Unique test session identifier

    Returns:
        dict: Initial state matching OptimizationState schema
    """
    return {
        "session_id": test_session_id,
        "timestamp_start": datetime.now().isoformat(),
        "iteration": 0,
        "max_iterations": 5,

        # Phase 5: User configuration parameters
        "angle_of_attack": 2.0,
        "min_cl_constraint": 0.30,
        "max_cd_constraint": None,
        "initial_thickness": 0.12,
        "initial_max_camber": 0.02,
        "initial_camber_position": 0.4,

        "current_geometry": None,
        "current_results": None,
        "design_history": [],
        "results_history": [],
        "messages": [],
        "next_action": "generate",
        "reasoning": "",
        "best_design": None,
        "best_cd": float('inf'),
        "improvement_history": [],
        "converged": False,
        "convergence_reason": "",
        "constraint_violations": [],
        "retry_count": 0,
        "last_error": None
    }


@pytest.fixture
def sample_geometry():
    """
    Create sample GeometryParams for testing

    Returns:
        GeometryParams: Valid airfoil geometry
    """
    return GeometryParams(
        thickness=0.12,
        max_camber=0.02,
        camber_position=0.4,
        geometry_id="test_geo_001"
    )


@pytest.fixture
def sample_results():
    """
    Create sample AeroResults for testing

    Returns:
        AeroResults: Valid CFD results
    """
    return AeroResults(
        Cl=0.35,
        Cd=0.025,
        L_D=14.0,
        converged=True,
        geometry_id="test_geo_001"
    )


@pytest.fixture(autouse=True)
def cleanup_test_sessions(test_session_id):
    """
    Auto-cleanup test session files after each test

    This fixture runs after every test to clean up any session
    directories created during testing.

    Args:
        test_session_id: Test session identifier
    """
    yield  # Test runs here

    # Cleanup after test
    session_dir = Path(settings.sessions_dir) / test_session_id
    if session_dir.exists():
        try:
            shutil.rmtree(session_dir)
        except Exception as e:
            print(f"Warning: Failed to cleanup test session {test_session_id}: {e}")


@pytest.fixture
def performance_tracker():
    """
    Track timing metrics for performance testing

    Returns:
        PerformanceTracker: Utility for measuring execution times
    """
    class PerformanceTracker:
        def __init__(self):
            self.timings = {}

        def start(self, name: str):
            """Start timing an operation"""
            self.timings[name] = {"start": time.time()}

        def stop(self, name: str):
            """Stop timing an operation"""
            if name in self.timings and "start" in self.timings[name]:
                self.timings[name]["elapsed"] = time.time() - self.timings[name]["start"]

        def get_elapsed(self, name: str):
            """Get elapsed time for an operation"""
            return self.timings.get(name, {}).get("elapsed", None)

        def get_all_timings(self):
            """Get all recorded timings"""
            return {
                name: timing.get("elapsed")
                for name, timing in self.timings.items()
                if "elapsed" in timing
            }

    return PerformanceTracker()


# Pytest configuration
def pytest_configure(config):
    """
    Configure pytest markers
    """
    config.addinivalue_line(
        "markers", "integration: mark test as integration test (requires AWS Bedrock)"
    )
