/**
 * Visualization panel container
 */

import { useOptimizationContext } from '../../context/OptimizationContext';
import { useHistoryData } from '../../hooks/useHistoryData';
import { ConvergencePlot } from './ConvergencePlot';

export function VisualizationPanel() {
  const { sessionId, status } = useOptimizationContext();
  const { results, isLoading } = useHistoryData(sessionId);

  const hasData = results.length > 0;
  const showPlot = status !== 'idle' && (hasData || status === 'running');

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-800">Visualization</h2>
        {isLoading && (
          <span className="text-sm text-gray-500">Loading data...</span>
        )}
      </div>

      {showPlot ? (
        <ConvergencePlot results={results} />
      ) : (
        <div className="text-center py-16">
          <svg
            className="mx-auto h-16 w-16 text-gray-400 mb-4"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
            />
          </svg>
          <p className="text-gray-500 mb-2">No visualization data available</p>
          <p className="text-sm text-gray-400">
            Start an optimization to see convergence plots
          </p>
        </div>
      )}
    </div>
  );
}
