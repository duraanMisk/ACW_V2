/**
 * Main orchestration hook for optimization lifecycle
 */

import { useState, useEffect, useCallback } from 'react';
import { api } from '../services/api';
import { useWebSocket } from './useWebSocket';
import type { OptimizationStatus, StartOptimizationRequest } from '../types/optimization';
import type { AeroResults, GeometryParams } from '../types/geometry';
import type { WebSocketEvent } from '../types/events';

export interface UseOptimizationReturn {
  // Session state
  sessionId: string | null;
  status: OptimizationStatus;
  currentIteration: number | null;
  maxIterations: number | null;
  error: string | null;

  // Actions
  startOptimization: (request: StartOptimizationRequest) => Promise<void>;
  stopOptimization: () => Promise<void>;

  // Real-time data
  latestResults: AeroResults | null;
  latestGeometry: GeometryParams | null;
  agentReasoning: string;
  events: WebSocketEvent[];
  isConnected: boolean;

  // Convergence info
  convergenceReason: string | null;
  bestCd: number | null;

  // Loading states
  isStarting: boolean;
  isStopping: boolean;
}

/**
 * Main optimization orchestration hook
 *
 * Manages the complete optimization lifecycle:
 * - Starting/stopping optimizations
 * - WebSocket connection management
 * - Real-time event processing
 * - State aggregation
 *
 * @example
 * const {
 *   sessionId,
 *   status,
 *   currentIteration,
 *   startOptimization,
 *   stopOptimization,
 *   latestResults
 * } = useOptimization();
 *
 * // Start optimization
 * await startOptimization({
 *   max_iterations: 10,
 *   angle_of_attack: 2.0,
 *   initial_thickness: 0.12,
 *   initial_max_camber: 0.02,
 *   initial_camber_position: 0.4,
 *   min_cl_constraint: 0.30
 * });
 *
 * // Monitor progress
 * console.log(`Iteration ${currentIteration}: Cd = ${latestResults?.Cd}`);
 */
export function useOptimization(): UseOptimizationReturn {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [status, setStatus] = useState<OptimizationStatus>('idle');
  const [currentIteration, setCurrentIteration] = useState<number | null>(null);
  const [maxIterations, setMaxIterations] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [latestResults, setLatestResults] = useState<AeroResults | null>(null);
  const [latestGeometry, setLatestGeometry] = useState<GeometryParams | null>(null);
  const [agentReasoning, setAgentReasoning] = useState<string>('');
  const [convergenceReason, setConvergenceReason] = useState<string | null>(null);
  const [bestCd, setBestCd] = useState<number | null>(null);

  const [isStarting, setIsStarting] = useState(false);
  const [isStopping, setIsStopping] = useState(false);

  const { events, isConnected, connect, disconnect, clearEvents } = useWebSocket();

  /**
   * Process WebSocket events to extract latest data
   */
  useEffect(() => {
    if (events.length === 0) return;

    const latestEvent = events[events.length - 1];

    switch (latestEvent.type) {
      case 'connected':
        setStatus(latestEvent.status);
        break;

      case 'iteration_start':
        setCurrentIteration(latestEvent.iteration);
        setStatus('running');
        break;

      case 'agent_decision':
        setAgentReasoning(latestEvent.reasoning);
        setCurrentIteration(latestEvent.iteration);
        break;

      case 'geometry_generated':
        setLatestGeometry(latestEvent.geometry);
        setCurrentIteration(latestEvent.iteration);
        break;

      case 'cfd_result':
        setLatestResults(latestEvent.results);
        setCurrentIteration(latestEvent.iteration);
        break;

      case 'optimization_complete':
        setStatus('completed');
        setConvergenceReason(latestEvent.convergence_reason);
        setBestCd(latestEvent.best_cd);
        setCurrentIteration(latestEvent.total_iterations);
        break;

      case 'error':
        setStatus('failed');
        setError(latestEvent.message);
        break;
    }
  }, [events]);

  /**
   * Start a new optimization
   */
  const startOptimization = useCallback(
    async (request: StartOptimizationRequest) => {
      setIsStarting(true);
      setError(null);

      try {
        // Reset state
        setCurrentIteration(null);
        setLatestResults(null);
        setLatestGeometry(null);
        setAgentReasoning('');
        setConvergenceReason(null);
        setBestCd(null);
        clearEvents();

        // Start optimization via API
        const response = await api.startOptimization(request);

        setSessionId(response.session_id);
        setStatus(response.status);
        setMaxIterations(request.max_iterations);

        // Connect to WebSocket
        connect(response.session_id);

        console.log(`[Optimization] Started session: ${response.session_id}`);
      } catch (err) {
        const errorMessage =
          err instanceof Error ? err.message : 'Failed to start optimization';
        setError(errorMessage);
        setStatus('failed');
        console.error('[Optimization] Start failed:', err);
      } finally {
        setIsStarting(false);
      }
    },
    [connect, clearEvents]
  );

  /**
   * Stop a running optimization
   */
  const stopOptimization = useCallback(async () => {
    if (!sessionId) return;

    setIsStopping(true);

    try {
      await api.stopOptimization(sessionId);
      setStatus('stopped');
      disconnect();

      console.log(`[Optimization] Stopped session: ${sessionId}`);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to stop optimization';
      setError(errorMessage);
      console.error('[Optimization] Stop failed:', err);
    } finally {
      setIsStopping(false);
    }
  }, [sessionId, disconnect]);

  /**
   * Cleanup on unmount
   */
  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  return {
    // Session state
    sessionId,
    status,
    currentIteration,
    maxIterations,
    error,

    // Actions
    startOptimization,
    stopOptimization,

    // Real-time data
    latestResults,
    latestGeometry,
    agentReasoning,
    events,
    isConnected,

    // Convergence info
    convergenceReason,
    bestCd,

    // Loading states
    isStarting,
    isStopping,
  };
}
