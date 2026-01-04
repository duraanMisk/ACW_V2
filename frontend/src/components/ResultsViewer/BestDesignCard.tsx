/**
 * Best design card component
 */

import { useOptimizationContext } from '../../context/OptimizationContext';
import { useBestDesign } from '../../hooks/useBestDesign';
import { formatNumber } from '../../utils/formatters';

export function BestDesignCard() {
  const { sessionId, status } = useOptimizationContext();
  const { bestDesign, bestCd, convergenceReason, isLoading } = useBestDesign(sessionId);

  const hasResults = bestDesign && bestCd !== null;
  const showCard = status === 'completed' || (status === 'running' && hasResults);

  if (!showCard) {
    return (
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Best Design</h3>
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
              d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
          <p className="text-gray-500 text-sm">
            {status === 'running'
              ? 'Optimization in progress...'
              : 'No results available yet'}
          </p>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Best Design</h3>
        <div className="text-center py-8">
          <svg
            className="animate-spin h-8 w-8 mx-auto text-primary"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
        </div>
      </div>
    );
  }

  // Handle case where no valid design was found (all violated constraints)
  if (!bestDesign || bestCd === null) {
    return (
      <div className="bg-white rounded-lg shadow-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-bold text-gray-800">Best Design</h3>
          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
            No Valid Design
          </span>
        </div>
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 text-center">
          <svg
            className="mx-auto h-12 w-12 text-yellow-600 mb-3"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
            />
          </svg>
          <p className="text-yellow-800 font-medium mb-2">
            All designs violated constraints
          </p>
          <p className="text-sm text-yellow-700">
            No design achieved the minimum lift coefficient (Cl ≥ 0.30)
          </p>
        </div>
        {convergenceReason && (
          <div className="mt-4 bg-blue-50 border border-blue-200 rounded-lg p-4">
            <p className="text-xs font-medium text-blue-900 mb-2">Completion Reason</p>
            <p className="text-sm text-blue-700">{convergenceReason}</p>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-xl font-bold text-gray-800">Best Design</h3>
        <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
          Optimized
        </span>
      </div>

      {/* Best Cd Display */}
      <div className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg p-6 mb-6 text-center">
        <p className="text-sm font-medium text-green-600 mb-2">Best Drag Coefficient</p>
        <p className="text-5xl font-bold text-green-900">{formatNumber(bestCd, 4)}</p>
      </div>

      {/* Geometry Parameters */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-gray-50 rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Thickness</p>
          <p className="text-lg font-bold text-gray-900">
            {formatNumber(bestDesign.thickness, 3)}
          </p>
        </div>
        <div className="bg-gray-50 rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Max Camber</p>
          <p className="text-lg font-bold text-gray-900">
            {formatNumber(bestDesign.max_camber, 3)}
          </p>
        </div>
        <div className="bg-gray-50 rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Camber Position</p>
          <p className="text-lg font-bold text-gray-900">
            {formatNumber(bestDesign.camber_position, 2)}
          </p>
        </div>
      </div>

      {/* Geometry ID */}
      <div className="mb-6">
        <p className="text-xs text-gray-500 mb-1">Geometry ID</p>
        <p className="text-sm font-mono text-gray-800 bg-gray-50 rounded px-3 py-2">
          {bestDesign.geometry_id}
        </p>
      </div>

      {/* Convergence Reason */}
      {convergenceReason && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p className="text-xs font-medium text-blue-900 mb-2">Convergence</p>
          <p className="text-sm text-blue-700">{convergenceReason}</p>
        </div>
      )}
    </div>
  );
}