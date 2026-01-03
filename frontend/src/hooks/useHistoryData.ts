/**
 * Hook for fetching optimization history data
 */

import { useState, useEffect, useCallback } from 'react';
import { api } from '../services/api';
import type { GeometryParams, AeroResults } from '../types/geometry';

export interface UseHistoryDataReturn {
  designs: GeometryParams[];
  results: AeroResults[];
  isLoading: boolean;
  error: Error | null;
  refetch: () => void;
}

/**
 * Fetch and manage optimization history data
 *
 * @param sessionId - Session ID to fetch history for
 * @returns History data with designs and results
 *
 * @example
 * const { designs, results, isLoading, refetch } = useHistoryData(sessionId);
 *
 * if (isLoading) return <Spinner />;
 *
 * return (
 *   <div>
 *     <p>{designs.length} designs evaluated</p>
 *     <button onClick={refetch}>Refresh</button>
 *   </div>
 * );
 */
export function useHistoryData(sessionId: string | null): UseHistoryDataReturn {
  const [designs, setDesigns] = useState<GeometryParams[]>([]);
  const [results, setResults] = useState<AeroResults[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchHistory = useCallback(async () => {
    if (!sessionId) {
      setDesigns([]);
      setResults([]);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await api.getHistory(sessionId);
      setDesigns(response.designs);
      setResults(response.results);
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to fetch history');
      setError(error);
      console.error('[useHistoryData] Fetch failed:', err);
    } finally {
      setIsLoading(false);
    }
  }, [sessionId]);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  return {
    designs,
    results,
    isLoading,
    error,
    refetch: fetchHistory,
  };
}
