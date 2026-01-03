/**
 * Airfoil geometry and aerodynamic result types
 */

export interface GeometryParams {
  thickness: number;       // 0.08 - 0.20
  max_camber: number;      // 0.0 - 0.08
  camber_position: number; // 0.2 - 0.6
  geometry_id: string;
}

export interface AeroResults {
  Cl: number;          // Lift coefficient
  Cd: number;          // Drag coefficient
  L_D: number;         // Lift-to-drag ratio
  converged: boolean;  // CFD convergence status
  geometry_id: string;
}

export interface DesignWithResults {
  geometry: GeometryParams;
  results: AeroResults;
  iteration: number;
}
