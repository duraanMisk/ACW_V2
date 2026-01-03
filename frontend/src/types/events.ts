/**
 * WebSocket event types for real-time optimization updates
 */

import type { GeometryParams, AeroResults } from './geometry';
import type { OptimizationStatus } from './optimization';

export type WebSocketEventType =
  | 'connected'
  | 'iteration_start'
  | 'agent_decision'
  | 'geometry_generated'
  | 'cfd_result'
  | 'optimization_complete'
  | 'error';

export interface BaseWebSocketEvent {
  type: WebSocketEventType;
  timestamp: string;
  session_id: string;
}

export interface ConnectedEvent extends BaseWebSocketEvent {
  type: 'connected';
  status: OptimizationStatus;
}

export interface IterationStartEvent extends BaseWebSocketEvent {
  type: 'iteration_start';
  iteration: number;
}

export interface AgentDecisionEvent extends BaseWebSocketEvent {
  type: 'agent_decision';
  action: 'generate' | 'evaluate';
  reasoning: string;
  iteration: number;
}

export interface GeometryGeneratedEvent extends BaseWebSocketEvent {
  type: 'geometry_generated';
  geometry: GeometryParams;
  iteration: number;
}

export interface CFDResultEvent extends BaseWebSocketEvent {
  type: 'cfd_result';
  results: AeroResults;
  constraint_satisfied: boolean;
  improved: boolean;
  improvement_pct: number;
  iteration: number;
}

export interface OptimizationCompleteEvent extends BaseWebSocketEvent {
  type: 'optimization_complete';
  convergence_reason: string;
  best_design: GeometryParams | null;
  best_cd: number | null;
  total_iterations: number;
  constraint_violations_count: number;
}

export interface ErrorEvent extends BaseWebSocketEvent {
  type: 'error';
  message: string;
  error_code: string | null;
}

export type WebSocketEvent =
  | ConnectedEvent
  | IterationStartEvent
  | AgentDecisionEvent
  | GeometryGeneratedEvent
  | CFDResultEvent
  | OptimizationCompleteEvent
  | ErrorEvent;
