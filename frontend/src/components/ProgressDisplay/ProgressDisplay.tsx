/**
 * Progress display component
 */

import { useOptimizationContext } from '../../context/OptimizationContext';
import { StatusBadge } from './StatusBadge';
import { formatNumber } from '../../utils/formatters';

export function ProgressDisplay() {
  const {
    status,
    currentIteration,
    maxIterations,
    latestResults,
    latestGeometry,
    agentReasoning,
    isConnected,
    convergenceReason,
    bestCd,
  } = useOptimizationContext();

  const progressPercent =
    currentIteration && maxIterations
      ? Math.min((currentIteration / maxIterations) * 100, 100)
      : 0;

  const isActive = status === 'running' || status === 'queued';

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-800">Progress</h2>
        <div className="flex items-center gap-3">
          <StatusBadge status={status} />
          {isConnected && (
            <span className="flex items-center gap-1.5 text-sm text-green-600">
              <span className="h-2 w-2 bg-green-500 rounded-full animate-pulse" />
              Connected
            </span>
          )}
        </div>
      </div>

      {/* Progress Bar */}
      {isActive && (
        <div className="mb-6">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-gray-700">
              Iteration {currentIteration ?? 0} / {maxIterations}
            </span>
            <span className="text-sm font-medium text-gray-700">
              {progressPercent.toFixed(0)}%
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2.5">
            <div
              className="bg-primary h-2.5 rounded-full transition-all duration-300"
              style={{ width: `${progressPercent}%` }}
            />
          </div>
        </div>
      )}

      {/* Latest Results */}
      {latestResults && (
        <div className="mb-6 grid grid-cols-3 gap-4">
          <div className="bg-blue-50 rounded-lg p-4">
            <p className="text-xs font-medium text-blue-600 mb-1">Drag Coefficient</p>
            <p className="text-2xl font-bold text-blue-900">
              {formatNumber(latestResults.Cd, 4)}
            </p>
          </div>
          <div className="bg-green-50 rounded-lg p-4">
            <p className="text-xs font-medium text-green-600 mb-1">Lift Coefficient</p>
            <p className="text-2xl font-bold text-green-900">
              {formatNumber(latestResults.Cl, 4)}
            </p>
          </div>
          <div className="bg-purple-50 rounded-lg p-4">
            <p className="text-xs font-medium text-purple-600 mb-1">L/D Ratio</p>
            <p className="text-2xl font-bold text-purple-900">
              {formatNumber(latestResults.L_D, 2)}
            </p>
          </div>
        </div>
      )}

      {/* Latest Geometry */}
      {latestGeometry && (
        <div className="mb-6 bg-gray-50 rounded-lg p-4">
          <p className="text-sm font-medium text-gray-700 mb-3">Current Design</p>
          <div className="grid grid-cols-3 gap-3 text-sm">
            <div>
              <p className="text-xs text-gray-500">Thickness</p>
              <p className="font-medium text-gray-900">
                {formatNumber(latestGeometry.thickness, 3)}
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-500">Max Camber</p>
              <p className="font-medium text-gray-900">
                {formatNumber(latestGeometry.max_camber, 3)}
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-500">Camber Position</p>
              <p className="font-medium text-gray-900">
                {formatNumber(latestGeometry.camber_position, 2)}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Agent Reasoning */}
      {agentReasoning && (
        <div className="mb-6 bg-indigo-50 border border-indigo-200 rounded-lg p-4">
          <p className="text-sm font-medium text-indigo-900 mb-2">Agent Decision</p>
          <p className="text-sm text-indigo-700">{agentReasoning}</p>
        </div>
      )}

      {/* Convergence Info */}
      {status === 'completed' && convergenceReason && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <p className="text-sm font-medium text-green-900 mb-2">Optimization Complete</p>
          <p className="text-sm text-green-700 mb-2">{convergenceReason}</p>
          {bestCd && (
            <p className="text-sm text-green-700">
              <strong>Best Cd:</strong> {formatNumber(bestCd, 4)}
            </p>
          )}
        </div>
      )}

      {/* Idle State */}
      {status === 'idle' && (
        <div className="text-center py-8">
          <svg
            className="mx-auto h-12 w-12 text-gray-400 mb-3"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M13 10V3L4 14h7v7l9-11h-7z"
            />
          </svg>
          <p className="text-gray-500 text-sm">
            Start an optimization to see real-time progress
          </p>
        </div>
      )}
    </div>
  );
}
