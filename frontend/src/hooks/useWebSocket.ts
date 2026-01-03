/**
 * WebSocket hook for real-time optimization updates
 */

import { useState, useEffect, useRef, useCallback } from 'react';
import type { WebSocketEvent } from '../types/events';
import { apiConfig } from '../services/api';

export interface UseWebSocketReturn {
  events: WebSocketEvent[];
  isConnected: boolean;
  error: Error | null;
  connect: (sessionId: string) => void;
  disconnect: () => void;
  clearEvents: () => void;
}

const RECONNECT_DELAY = 3000; // 3 seconds
const MAX_RECONNECT_ATTEMPTS = 5;

/**
 * Custom hook for managing WebSocket connections
 *
 * Features:
 * - Automatic reconnection on failure
 * - Event stream accumulation
 * - Connection status tracking
 * - Cleanup on unmount
 *
 * @example
 * const { events, isConnected, connect, disconnect } = useWebSocket();
 *
 * // Connect when session starts
 * connect('api_20260103_123456_abc12345');
 *
 * // Access real-time events
 * events.forEach(event => {
 *   if (event.type === 'cfd_result') {
 *     console.log('Cd:', event.results.Cd);
 *   }
 * });
 */
export function useWebSocket(): UseWebSocketReturn {
  const [events, setEvents] = useState<WebSocketEvent[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const sessionIdRef = useRef<string | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const reconnectTimeoutRef = useRef<number | null>(null);

  /**
   * Connect to WebSocket server
   */
  const connect = useCallback((sessionId: string) => {
    // Clear any existing reconnect timeout
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    // Close existing connection if any
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    sessionIdRef.current = sessionId;
    const wsUrl = `${apiConfig.wsBaseUrl}/ws/${sessionId}`;

    try {
      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log(`[WebSocket] Connected to ${wsUrl}`);
        setIsConnected(true);
        setError(null);
        reconnectAttemptsRef.current = 0;
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data) as WebSocketEvent;
          console.log(`[WebSocket] Event received:`, data.type);

          setEvents((prev) => [...prev, data]);
        } catch (err) {
          console.error('[WebSocket] Failed to parse message:', err);
        }
      };

      ws.onerror = (event) => {
        console.error('[WebSocket] Error:', event);
        const wsError = new Error('WebSocket connection error');
        setError(wsError);
      };

      ws.onclose = (event) => {
        console.log(`[WebSocket] Connection closed (code: ${event.code})`);
        setIsConnected(false);

        // Attempt reconnection if not a normal closure
        if (
          event.code !== 1000 &&
          reconnectAttemptsRef.current < MAX_RECONNECT_ATTEMPTS &&
          sessionIdRef.current
        ) {
          reconnectAttemptsRef.current += 1;
          console.log(
            `[WebSocket] Reconnecting... (attempt ${reconnectAttemptsRef.current}/${MAX_RECONNECT_ATTEMPTS})`
          );

          reconnectTimeoutRef.current = window.setTimeout(() => {
            if (sessionIdRef.current) {
              connect(sessionIdRef.current);
            }
          }, RECONNECT_DELAY);
        } else if (reconnectAttemptsRef.current >= MAX_RECONNECT_ATTEMPTS) {
          console.error('[WebSocket] Max reconnection attempts reached');
          setError(new Error('Failed to reconnect after multiple attempts'));
        }
      };

      wsRef.current = ws;
    } catch (err) {
      console.error('[WebSocket] Failed to create connection:', err);
      setError(err instanceof Error ? err : new Error('Unknown error'));
    }
  }, []);

  /**
   * Disconnect from WebSocket server
   */
  const disconnect = useCallback(() => {
    console.log('[WebSocket] Disconnecting...');

    // Clear reconnect timeout
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    // Close WebSocket
    if (wsRef.current) {
      wsRef.current.close(1000, 'Client disconnect');
      wsRef.current = null;
    }

    sessionIdRef.current = null;
    reconnectAttemptsRef.current = 0;
    setIsConnected(false);
  }, []);

  /**
   * Clear accumulated events
   */
  const clearEvents = useCallback(() => {
    setEvents([]);
  }, []);

  /**
   * Cleanup on unmount
   */
  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  return {
    events,
    isConnected,
    error,
    connect,
    disconnect,
    clearEvents,
  };
}
