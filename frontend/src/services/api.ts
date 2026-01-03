/**
 * Type-safe REST API client for ACW_v2 backend
 */

import type {
  StartOptimizationRequest,
  SessionResponse,
  OptimizationStatusResponse,
  BestDesignResponse,
  HistoryResponse,
} from '../types/optimization';
import { ApiException } from '../types/api';
import type { ApiConfig } from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

/**
 * Handle API response and throw typed errors
 */
async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail = `HTTP ${response.status}: ${response.statusText}`;

    try {
      const errorData = await response.json();
      detail = errorData.detail || detail;
    } catch {
      // If JSON parsing fails, use default error message
    }

    throw new ApiException(response.status, response.statusText, detail);
  }

  return response.json();
}

/**
 * ACW_v2 API Client
 */
export const api = {
  /**
   * Start a new optimization session
   *
   * @param params - Optimization parameters (max_iterations)
   * @returns Session response with session_id and initial status
   *
   * @example
   * const session = await api.startOptimization({ max_iterations: 10 });
   * console.log(session.session_id); // "api_20260103_123456_abc12345"
   */
  async startOptimization(params: StartOptimizationRequest): Promise<SessionResponse> {
    const response = await fetch(`${API_BASE_URL}/api/optimize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params),
    });

    return handleResponse<SessionResponse>(response);
  },

  /**
   * Get current optimization status
   *
   * @param sessionId - Session identifier
   * @returns Current status with progress information
   *
   * @example
   * const status = await api.getStatus('api_20260103_123456_abc12345');
   * console.log(status.current_iteration); // 3
   */
  async getStatus(sessionId: string): Promise<OptimizationStatusResponse> {
    const response = await fetch(`${API_BASE_URL}/api/optimize/${sessionId}/status`);
    return handleResponse<OptimizationStatusResponse>(response);
  },

  /**
   * Fetch complete iteration history
   *
   * @param sessionId - Session identifier
   * @returns All designs and results from CSV files
   *
   * @example
   * const history = await api.getHistory('api_20260103_123456_abc12345');
   * console.log(history.designs.length); // 10
   */
  async getHistory(sessionId: string): Promise<HistoryResponse> {
    const response = await fetch(`${API_BASE_URL}/api/optimize/${sessionId}/history`);
    return handleResponse<HistoryResponse>(response);
  },

  /**
   * Get best design found
   *
   * @param sessionId - Session identifier
   * @returns Best design with Cd value and convergence reason
   *
   * @example
   * const best = await api.getBestDesign('api_20260103_123456_abc12345');
   * console.log(best.best_cd); // 0.0245
   */
  async getBestDesign(sessionId: string): Promise<BestDesignResponse> {
    const response = await fetch(`${API_BASE_URL}/api/optimize/${sessionId}/best`);
    return handleResponse<BestDesignResponse>(response);
  },

  /**
   * Stop a running optimization
   *
   * @param sessionId - Session identifier
   * @returns Success message
   *
   * @example
   * await api.stopOptimization('api_20260103_123456_abc12345');
   */
  async stopOptimization(sessionId: string): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/api/optimize/${sessionId}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      let detail = `Failed to stop optimization: ${response.statusText}`;

      try {
        const errorData = await response.json();
        detail = errorData.detail || detail;
      } catch {
        // If JSON parsing fails, use default error message
      }

      throw new ApiException(response.status, response.statusText, detail);
    }
  },
};

/**
 * Configuration helper for API client
 */
export const apiConfig: ApiConfig = {
  baseUrl: API_BASE_URL,
  wsBaseUrl: import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000',
  timeout: 30000, // 30 seconds
};
