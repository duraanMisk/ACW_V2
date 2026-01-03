/**
 * Hook for fetching best design data
 */

import { useState, useEffect, useCallback } from 'react';
import { api } from '../services/api';
import type { GeometryParams } from '../types/geometry';

export interface UseBestDesignReturn {
  bestDesign: GeometryParams | null;
  bestCd: number | null;
  convergenceReason: string | null;
  isLoading: boolean;
  error: Error | null;
  refetch: () => void;
}

/**
 * Fetch and manage best design data
 *
 * @param sessionId - Session ID to fetch best design for
 * @returns Best design data
 */
export function useBestDesign(sessionId: string | null): UseBestDesignReturn {
  const [bestDesign, setBestDesign] = useState<GeometryParams | null>(null);
  const [bestCd, setBestCd] = useState<number | null>(null);
  const [convergenceReason, setConvergenceReason] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchBestDesign = useCallback(async () => {
    if (!sessionId) {
      setBestDesign(null);
      setBestCd(null);
      setConvergenceReason(null);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await api.getBestDesign(sessionId);
      setBestDesign(response.best_design);
      setBestCd(response.best_cd);
      setConvergenceReason(response.convergence_reason);
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch best design');
      setError(error);
      console.error('[useBestDesign] Fetch failed:', err);
    } finally {
      setIsLoading(false);
    }
  }, [sessionId]);

  useEffect(() => {
    fetchBestDesign();
  }, [fetchBestDesign]);

  return {
    bestDesign,
    bestCd,
    convergenceReason,
    isLoading,
    error,
    refetch: fetchBestDesign,
  };
}
