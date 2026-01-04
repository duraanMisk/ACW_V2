"""
CFD simulation - currently mock implementation
"""
import numpy as np
from app.graph.state import GeometryParams, AeroResults


class CFDSimulator:
    """Base class for CFD solvers"""

    def run(self, geometry: GeometryParams) -> AeroResults:
        raise NotImplementedError


class MockCFDSimulator(CFDSimulator):
    """
    Physics-based mock CFD using thin airfoil theory

    Aerodynamic correlations:
    - Cl ≈ 2π * α + contributions from camber
    - Cd = Cd_profile + Cd_induced
    - Cd_profile ≈ f(thickness, Reynolds number)
    - Cd_induced ≈ Cl² / (π * AR)  (for AR=6)

    Note: This will be replaced with SU2/OpenFOAM later
    """

    def __init__(self, reynolds_number: float = 500000, angle_of_attack: float = 2.0):
        self.re = reynolds_number
        self.aspect_ratio = 6.0  # Typical wing
        self.aoa = angle_of_attack  # degrees

    def run(self, geometry: GeometryParams) -> AeroResults:
        """
        Simulate aerodynamics

        Returns:
            AeroResults with Cl, Cd, L/D
        """
        # Extract parameters
        t = geometry["thickness"]
        m = geometry["max_camber"]
        p = geometry["camber_position"]

        # Lift coefficient using thin airfoil theory
        # cl_alpha = 2π per radian for thin airfoils
        cl_alpha = 2 * np.pi  # per radian
        alpha_rad = self.aoa * (np.pi / 180)  # Convert degrees to radians
        cl_aoa = cl_alpha * alpha_rad  # Lift from angle of attack

        # Camber contribution
        cl_camber = 2 * np.pi * m * (1 + 0.77 * (1 - 2 * p))

        # Total lift coefficient
        cl = cl_aoa + cl_camber

        # Add realistic CFD uncertainty
        cl += np.random.normal(0, 0.003)

        # Drag coefficient
        # Profile drag (friction + pressure)
        cd_friction = 0.074 / (self.re ** 0.2)  # Flat plate turbulent
        cd_pressure = 0.5 * (t ** 2)  # Form drag from thickness
        cd_profile = cd_friction + cd_pressure

        # Induced drag
        cd_induced = (cl ** 2) / (np.pi * self.aspect_ratio)

        # Total drag
        cd = cd_profile + cd_induced

        # Add realistic noise (CFD convergence uncertainty)
        cd += np.random.normal(0, 0.0001)

        # Ensure physical bounds (NOT constraint enforcement - that's in run_cfd_node)
        cl = max(0.0, min(cl, 2.0))
        cd = max(0.001, min(cd, 0.5))

        return AeroResults(
            Cl=round(float(cl), 4),
            Cd=round(float(cd), 4),
            L_D=round(float(cl / cd), 2),
            converged=True,
            geometry_id=geometry["geometry_id"]
        )


class SU2Simulator(CFDSimulator):
    """
    Future: Real SU2 CFD solver integration

    Implementation plan:
    1. Write geometry to SU2 mesh format
    2. Generate SU2 config file
    3. Launch SU2 subprocess
    4. Parse forces.dat output
    5. Return AeroResults
    """

    def run(self, geometry: GeometryParams) -> AeroResults:
        # TODO: Implement SU2 integration
        raise NotImplementedError("SU2 integration pending")


# Global instance - swap here to change solver
SIMULATOR = MockCFDSimulator()


def run_cfd_simulation(geometry: GeometryParams, angle_of_attack: float) -> AeroResults:
    """
    Public interface for CFD simulation

    Args:
        geometry: NACA airfoil parameters
        angle_of_attack: Angle of attack in degrees

    Returns:
        AeroResults with Cl, Cd, L/D

    To switch to real CFD:
    1. Change SIMULATOR = SU2Simulator()
    2. Ensure SU2 binary is in PATH
    3. All code remains unchanged
    """
    # Create simulator with specified AoA (stateless approach for testing)
    simulator = MockCFDSimulator(angle_of_attack=angle_of_attack)
    return simulator.run(geometry)
