/**
 * Optimization state and lifecycle types
 */

export type OptimizationStatus =
  | 'idle'
  | 'queued'
  | 'running'
  | 'completed'
  | 'failed'
  | 'stopped';

export interface StartOptimizationRequest {
  max_iterations: number;
  angle_of_attack: number;
  initial_thickness: number;
  initial_max_camber: number;
  initial_camber_position: number;
  min_cl_constraint: number;
  max_cd_constraint?: number;
}

export interface SessionResponse {
  session_id: string;
  status: OptimizationStatus;
  created_at: string;
}

export interface OptimizationStatusResponse {
  session_id: string;
  status: OptimizationStatus;
  created_at: string;
  updated_at: string | null;
  current_iteration: number | null;
  max_iterations: number | null;
  best_cd: number | null;
  convergence_reason: string | null;
  error: string | null;
}

export interface BestDesignResponse {
  session_id: string;
  best_design: {
    thickness: number;
    max_camber: number;
    camber_position: number;
    geometry_id: string;
  } | null;
  best_cd: number | null;
  convergence_reason: string | null;
}

export interface HistoryResponse {
  session_id: string;
  designs: Array<{
    thickness: number;
    max_camber: number;
    camber_position: number;
    geometry_id: string;
  }>;
  results: Array<{
    Cl: number;
    Cd: number;
    L_D: number;
    converged: boolean;
    geometry_id: string;
  }>;
}
