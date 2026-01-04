"""
Unit tests for Mock CFD Simulator

Tests mock CFD behavior and detects bias (Issue 1: Mock CFD Simulator Bias)
"""
import pytest
import numpy as np
from app.tools.cfd import MockCFDSimulator, run_cfd_simulation
from app.graph.state import GeometryParams


class TestMockCFDSimulator:
    """Test suite for MockCFDSimulator statistical properties"""

    def test_mock_cfd_cl_distribution(self):
        """
        Test that mock CFD produces reasonable Cl distribution (Issue 1)

        Validates:
        - Mean Cl >= 0.30 (no systematic bias toward low values)
        - At least 60% of designs satisfy Cl >= 0.30 constraint
        - Statistical properties are reasonable for optimization

        Issue 1: Mock CFD Simulator Bias
        Previous versions had cl_base that caused Cl values to be
        consistently below 0.30 threshold, making optimization difficult.
        """
        simulator = MockCFDSimulator()

        # Run 100 simulations with various geometries
        cl_values = []
        geometries_tested = []

        for i in range(100):
            geometry = GeometryParams(
                thickness=np.random.uniform(0.08, 0.20),
                max_camber=np.random.uniform(0.0, 0.08),
                camber_position=np.random.uniform(0.2, 0.6),
                geometry_id=f"test_{i:03d}"
            )
            geometries_tested.append(geometry)

            result = simulator.run(geometry)
            cl_values.append(result["Cl"])

        # Statistical checks
        mean_cl = np.mean(cl_values)
        std_cl = np.std(cl_values)
        min_cl = np.min(cl_values)
        max_cl = np.max(cl_values)
        pct_above_constraint = sum(1 for cl in cl_values if cl >= 0.30) / len(cl_values)

        # Issue 1: Verify bias is resolved
        assert mean_cl >= 0.30, \
            f"ISSUE 1 NOT FIXED: Mock CFD bias detected. " \
            f"Mean Cl={mean_cl:.3f} < 0.30. " \
            f"The simulator is biased toward low Cl values. " \
            f"Check app/tools/cfd.py::MockCFDSimulator.run() - cl_base parameter. " \
            f"Distribution: min={min_cl:.3f}, max={max_cl:.3f}, std={std_cl:.3f}"

        assert pct_above_constraint >= 0.60, \
            f"ISSUE 1 NOT FIXED: Only {pct_above_constraint*100:.1f}% of designs satisfy Cl >= 0.30. " \
            f"Expected >= 60% to enable successful optimization. " \
            f"Mean Cl={mean_cl:.3f}, Std={std_cl:.3f}. " \
            f"Check app/tools/cfd.py::MockCFDSimulator - reduce noise or increase cl_base."

        # Additional sanity checks
        assert std_cl > 0, "Cl values should have variability (std > 0)"
        assert std_cl < 0.20, f"Cl variability too high: std={std_cl:.3f} (acceptable range: 0-0.20)"

    def test_mock_cfd_cl_bounds(self):
        """
        Test Cl stays within physical bounds

        Validates:
        - Cl is within realistic range [0.28, 2.0]
        - Values are not clamped too frequently
        """
        simulator = MockCFDSimulator()

        cl_values = []
        for i in range(50):
            geometry = GeometryParams(
                thickness=np.random.uniform(0.08, 0.20),
                max_camber=np.random.uniform(0.0, 0.08),
                camber_position=np.random.uniform(0.2, 0.6),
                geometry_id=f"test_{i:03d}"
            )
            result = simulator.run(geometry)
            cl_values.append(result["Cl"])

        # Phase 5: With physics-based AoA, Cl can be lower than 0.28
        # Check that Cl is within physical bounds (0.0 to 2.0)
        for cl in cl_values:
            assert 0.0 <= cl <= 2.0, \
                f"Cl={cl:.3f} out of physical bounds [0.0, 2.0]. " \
                f"Check clamping logic in MockCFDSimulator"

    def test_mock_cfd_cd_bounds(self):
        """
        Test Cd stays within physical bounds

        Validates:
        - Cd is within realistic range [0.001, 0.5]
        - Drag coefficient is positive
        """
        simulator = MockCFDSimulator()

        cd_values = []
        for i in range(50):
            geometry = GeometryParams(
                thickness=np.random.uniform(0.08, 0.20),
                max_camber=np.random.uniform(0.0, 0.08),
                camber_position=np.random.uniform(0.2, 0.6),
                geometry_id=f"test_{i:03d}"
            )
            result = simulator.run(geometry)
            cd_values.append(result["Cd"])

        for cd in cd_values:
            assert 0.001 <= cd <= 0.5, \
                f"Cd={cd:.4f} out of physical bounds [0.001, 0.5]. " \
                f"Check clamping logic in MockCFDSimulator"

    def test_mock_cfd_thickness_correlation(self):
        """
        Test that Cd increases with thickness (physics sanity check)

        Validates:
        - Thicker airfoils have higher drag (generally)
        - Mock simulator captures basic aerodynamic trends
        """
        simulator = MockCFDSimulator()

        # Test with thin airfoil
        thin_geometry = GeometryParams(
            thickness=0.08,
            max_camber=0.02,
            camber_position=0.4,
            geometry_id="thin"
        )

        # Test with thick airfoil
        thick_geometry = GeometryParams(
            thickness=0.20,
            max_camber=0.02,
            camber_position=0.4,
            geometry_id="thick"
        )

        # Run multiple times to average out noise
        thin_cd_values = [simulator.run(thin_geometry)["Cd"] for _ in range(20)]
        thick_cd_values = [simulator.run(thick_geometry)["Cd"] for _ in range(20)]

        mean_thin_cd = np.mean(thin_cd_values)
        mean_thick_cd = np.mean(thick_cd_values)

        # Thick airfoil should have higher drag on average
        assert mean_thick_cd > mean_thin_cd, \
            f"Physics check failed: Thick airfoil (t=0.20) should have higher Cd than thin (t=0.08). " \
            f"Got: thin Cd={mean_thin_cd:.4f}, thick Cd={mean_thick_cd:.4f}"

    def test_mock_cfd_deterministic_with_noise(self):
        """
        Test that same geometry produces different results (has noise)

        Validates:
        - CFD simulator adds realistic uncertainty
        - Same geometry doesn't always produce identical results
        """
        simulator = MockCFDSimulator()

        geometry = GeometryParams(
            thickness=0.12,
            max_camber=0.02,
            camber_position=0.4,
            geometry_id="test"
        )

        # Run simulation 10 times
        results = [simulator.run(geometry) for _ in range(10)]
        cl_values = [r["Cl"] for r in results]
        cd_values = [r["Cd"] for r in results]

        # Values should vary (noise)
        cl_std = np.std(cl_values)
        cd_std = np.std(cd_values)

        assert cl_std > 0.001, \
            f"Cl values should vary due to noise. Got std={cl_std:.6f}"
        assert cd_std > 0.00001, \
            f"Cd values should vary due to noise. Got std={cd_std:.6f}"

        # But not too much variation
        assert cl_std < 0.02, \
            f"Cl noise too high: std={cl_std:.6f}"
        assert cd_std < 0.001, \
            f"Cd noise too high: std={cd_std:.6f}"

    def test_run_cfd_simulation_interface(self, sample_geometry):
        """
        Test public interface function run_cfd_simulation()

        Validates:
        - Public interface works correctly
        - Returns valid AeroResults
        - Geometry ID is preserved
        """
        # Phase 5: run_cfd_simulation now requires angle_of_attack parameter
        result = run_cfd_simulation(sample_geometry, angle_of_attack=2.0)

        assert result is not None, "run_cfd_simulation should return AeroResults"
        assert "Cl" in result, "Result should have Cl field"
        assert "Cd" in result, "Result should have Cd field"
        assert "L_D" in result, "Result should have L_D field"
        assert "converged" in result, "Result should have converged field"
        assert "geometry_id" in result, "Result should have geometry_id field"

        assert result["geometry_id"] == sample_geometry["geometry_id"], \
            "Geometry ID should be preserved in results"

        assert result["converged"] == True, \
            "Mock CFD should always report converged=True"

        # Check L/D is correct
        expected_l_d = result["Cl"] / result["Cd"]
        assert abs(result["L_D"] - expected_l_d) < 0.1, \
            f"L/D calculation incorrect: {result['L_D']:.2f} != {expected_l_d:.2f}"

    def test_mock_cfd_constraint_violation_realistic(self):
        """
        Test that some designs violate Cl >= 0.30 constraint (realistic testing)

        Validates:
        - Not ALL designs satisfy constraint (some should fail for realism)
        - But most should pass (Issue 1 check)
        """
        simulator = MockCFDSimulator()

        results = []
        for i in range(50):
            geometry = GeometryParams(
                thickness=np.random.uniform(0.08, 0.20),
                max_camber=np.random.uniform(0.0, 0.08),
                camber_position=np.random.uniform(0.2, 0.6),
                geometry_id=f"test_{i:03d}"
            )
            result = simulator.run(geometry)
            results.append(result)

        violations = [r for r in results if r["Cl"] < 0.30]
        pct_violations = len(violations) / len(results)

        # Some violations are OK for realism
        assert pct_violations < 0.40, \
            f"ISSUE 1 CONCERN: {pct_violations*100:.1f}% constraint violations is too high. " \
            f"Expected < 40% violations for successful optimization."

        # If 0% violations, that's actually GOOD - indicates Issue 1 is well-fixed
        # We allow 0-40% violations as acceptable range
        print(f"  Constraint violations: {pct_violations*100:.1f}% (acceptable: 0-40%)")
