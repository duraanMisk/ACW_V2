/**
 * Optimization control panel component
 */

import { useState } from 'react';
import { useOptimizationContext } from '../../context/OptimizationContext';
import { validateMaxIterations } from '../../utils/validators';

export function OptimizationControl() {
  const {
    status,
    sessionId,
    startOptimization,
    stopOptimization,
    isStarting,
    isStopping,
  } = useOptimizationContext();

  const [maxIterations, setMaxIterations] = useState<string>('10');
  const [validationError, setValidationError] = useState<string>('');

  const isRunning = status === 'running' || status === 'queued';
  const isDisabled = isStarting || isStopping || isRunning;

  const handleMaxIterationsChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setMaxIterations(value);

    // Clear validation error when user types
    if (validationError) {
      setValidationError('');
    }
  };

  const handleStart = async () => {
    // Validate input
    const validation = validateMaxIterations(maxIterations);

    if (!validation.isValid) {
      setValidationError(validation.error || 'Invalid input');
      return;
    }

    // Clear error and start optimization
    setValidationError('');
    await startOptimization(parseInt(maxIterations, 10));
  };

  const handleStop = async () => {
    await stopOptimization();
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !isDisabled) {
      handleStart();
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Optimization Control</h2>

      <div className="space-y-4">
        {/* Max Iterations Input */}
        <div>
          <label htmlFor="max-iterations" className="block text-sm font-medium text-gray-700 mb-2">
            Max Iterations
          </label>
          <input
            id="max-iterations"
            type="number"
            min="1"
            max="100"
            value={maxIterations}
            onChange={handleMaxIterationsChange}
            onKeyPress={handleKeyPress}
            disabled={isRunning}
            className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent transition ${
              validationError
                ? 'border-danger focus:ring-danger'
                : 'border-gray-300'
            } disabled:bg-gray-100 disabled:cursor-not-allowed`}
            placeholder="Enter number of iterations (1-100)"
          />
          {validationError && (
            <p className="mt-1 text-sm text-danger">{validationError}</p>
          )}
          <p className="mt-1 text-xs text-gray-500">
            Number of optimization iterations to run (1-100)
          </p>
        </div>

        {/* Session ID Display */}
        {sessionId && (
          <div className="bg-gray-50 rounded-lg p-3">
            <p className="text-xs font-medium text-gray-600 mb-1">Session ID:</p>
            <p className="text-sm font-mono text-gray-800 break-all">{sessionId}</p>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-3">
          {!isRunning ? (
            <button
              onClick={handleStart}
              disabled={isDisabled}
              className="flex-1 bg-primary text-white px-6 py-3 rounded-lg font-medium hover:bg-blue-600 transition disabled:opacity-50 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2"
            >
              {isStarting ? (
                <span className="flex items-center justify-center gap-2">
                  <svg
                    className="animate-spin h-5 w-5"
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
                  Starting...
                </span>
              ) : (
                'Start Optimization'
              )}
            </button>
          ) : (
            <button
              onClick={handleStop}
              disabled={isStopping}
              className="flex-1 bg-danger text-white px-6 py-3 rounded-lg font-medium hover:bg-red-600 transition disabled:opacity-50 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-danger focus:ring-offset-2"
            >
              {isStopping ? (
                <span className="flex items-center justify-center gap-2">
                  <svg
                    className="animate-spin h-5 w-5"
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
                  Stopping...
                </span>
              ) : (
                'Stop Optimization'
              )}
            </button>
          )}
        </div>

        {/* Help Text */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
          <p className="text-sm text-blue-800">
            <strong>Tip:</strong> The optimization will automatically stop when it converges or
            reaches the maximum iterations. You can also stop it manually at any time.
          </p>
        </div>
      </div>
    </div>
  );
}
