/**
 * Optimization control panel component
 */

import { useState } from 'react';
import { useOptimizationContext } from '../../context/OptimizationContext';
import type { StartOptimizationRequest } from '../../types/optimization';
import {
  validateMaxIterations,
  validateAngleOfAttack,
  validateThickness,
  validateMaxCamber,
  validateCamberPosition,
  validateMinCl,
  validateMaxCd,
} from '../../utils/validators';

export function OptimizationControl() {
  const {
    status,
    sessionId,
    startOptimization,
    stopOptimization,
    isStarting,
    isStopping,
  } = useOptimizationContext();

  // Basic settings
  const [maxIterations, setMaxIterations] = useState<string>('10');

  // Advanced settings toggle
  const [showAdvanced, setShowAdvanced] = useState<boolean>(false);

  // Advanced parameters - Phase 5
  const [angleOfAttack, setAngleOfAttack] = useState<string>('2.0');
  const [initialThickness, setInitialThickness] = useState<string>('0.12');
  const [initialMaxCamber, setInitialMaxCamber] = useState<string>('0.02');
  const [initialCamberPosition, setInitialCamberPosition] = useState<string>('0.4');
  const [minClConstraint, setMinClConstraint] = useState<string>('0.30');
  const [maxCdConstraint, setMaxCdConstraint] = useState<string>('');

  const [validationError, setValidationError] = useState<string>('');

  const isRunning = status === 'running' || status === 'queued';
  const isDisabled = isStarting || isStopping || isRunning;

  /**
   * Validate all inputs (basic and advanced)
   */
  const validateAllInputs = () => {
    // Basic validation
    const maxIterValidation = validateMaxIterations(maxIterations);
    if (!maxIterValidation.isValid) {
      return { isValid: false, error: `Max Iterations: ${maxIterValidation.error}` };
    }

    // Advanced validations (only if advanced mode is visible)
    if (showAdvanced) {
      const aoaValidation = validateAngleOfAttack(angleOfAttack);
      if (!aoaValidation.isValid) {
        return { isValid: false, error: `Angle of Attack: ${aoaValidation.error}` };
      }

      const thicknessValidation = validateThickness(initialThickness);
      if (!thicknessValidation.isValid) {
        return { isValid: false, error: `Thickness: ${thicknessValidation.error}` };
      }

      const camberValidation = validateMaxCamber(initialMaxCamber);
      if (!camberValidation.isValid) {
        return { isValid: false, error: `Max Camber: ${camberValidation.error}` };
      }

      const positionValidation = validateCamberPosition(initialCamberPosition);
      if (!positionValidation.isValid) {
        return { isValid: false, error: `Camber Position: ${positionValidation.error}` };
      }

      const minClValidation = validateMinCl(minClConstraint);
      if (!minClValidation.isValid) {
        return { isValid: false, error: `Min Cl: ${minClValidation.error}` };
      }

      if (maxCdConstraint) {
        const maxCdValidation = validateMaxCd(maxCdConstraint);
        if (!maxCdValidation.isValid) {
          return { isValid: false, error: `Max Cd: ${maxCdValidation.error}` };
        }
      }
    }

    return { isValid: true };
  };

  const handleStart = async () => {
    const validation = validateAllInputs();

    if (!validation.isValid) {
      setValidationError(validation.error || 'Invalid input');
      return;
    }

    setValidationError('');

    const request: StartOptimizationRequest = {
      max_iterations: parseInt(maxIterations, 10),
      angle_of_attack: parseFloat(angleOfAttack),
      initial_thickness: parseFloat(initialThickness),
      initial_max_camber: parseFloat(initialMaxCamber),
      initial_camber_position: parseFloat(initialCamberPosition),
      min_cl_constraint: parseFloat(minClConstraint),
      max_cd_constraint: maxCdConstraint ? parseFloat(maxCdConstraint) : undefined,
    };

    await startOptimization(request);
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
        {/* Max Iterations Input (Basic Setting) */}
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
            onChange={(e) => {
              setMaxIterations(e.target.value);
              if (validationError) setValidationError('');
            }}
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

        {/* Advanced Settings Toggle */}
        <div className="pt-2">
          <button
            onClick={() => setShowAdvanced(!showAdvanced)}
            disabled={isRunning}
            className="flex items-center text-sm font-medium text-primary hover:text-blue-600 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span className="mr-2">{showAdvanced ? '▼' : '▶'}</span>
            Advanced Settings
          </button>
        </div>

        {/* Advanced Settings Panel */}
        {showAdvanced && (
          <div className="space-y-6 border-t pt-4 mt-4">
            {/* Flight Conditions Section */}
            <div>
              <h3 className="text-md font-semibold text-gray-800 mb-3">Flight Conditions</h3>
              <div>
                <label htmlFor="angle-of-attack" className="block text-sm font-medium text-gray-700 mb-2">
                  Angle of Attack (degrees)
                </label>
                <input
                  id="angle-of-attack"
                  type="number"
                  step="0.1"
                  min="-5.0"
                  max="15.0"
                  value={angleOfAttack}
                  onChange={(e) => {
                    setAngleOfAttack(e.target.value);
                    if (validationError) setValidationError('');
                  }}
                  disabled={isRunning}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                />
                <p className="mt-1 text-xs text-gray-500">
                  Cruise angle of attack (-5° to 15°, default: 2°)
                </p>
              </div>
            </div>

            {/* Initial Geometry Section */}
            <div>
              <h3 className="text-md font-semibold text-gray-800 mb-3">Initial Airfoil Geometry</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* Thickness */}
                <div>
                  <label htmlFor="initial-thickness" className="block text-sm font-medium text-gray-700 mb-2">
                    Thickness
                  </label>
                  <input
                    id="initial-thickness"
                    type="number"
                    step="0.01"
                    min="0.08"
                    max="0.20"
                    value={initialThickness}
                    onChange={(e) => {
                      setInitialThickness(e.target.value);
                      if (validationError) setValidationError('');
                    }}
                    disabled={isRunning}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                  />
                  <p className="mt-1 text-xs text-gray-500">0.08 - 0.20</p>
                </div>

                {/* Max Camber */}
                <div>
                  <label htmlFor="initial-max-camber" className="block text-sm font-medium text-gray-700 mb-2">
                    Max Camber
                  </label>
                  <input
                    id="initial-max-camber"
                    type="number"
                    step="0.01"
                    min="0.0"
                    max="0.08"
                    value={initialMaxCamber}
                    onChange={(e) => {
                      setInitialMaxCamber(e.target.value);
                      if (validationError) setValidationError('');
                    }}
                    disabled={isRunning}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                  />
                  <p className="mt-1 text-xs text-gray-500">0.0 - 0.08</p>
                </div>

                {/* Camber Position */}
                <div>
                  <label htmlFor="initial-camber-position" className="block text-sm font-medium text-gray-700 mb-2">
                    Camber Position
                  </label>
                  <input
                    id="initial-camber-position"
                    type="number"
                    step="0.01"
                    min="0.2"
                    max="0.6"
                    value={initialCamberPosition}
                    onChange={(e) => {
                      setInitialCamberPosition(e.target.value);
                      if (validationError) setValidationError('');
                    }}
                    disabled={isRunning}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                  />
                  <p className="mt-1 text-xs text-gray-500">0.2 - 0.6</p>
                </div>
              </div>
              <div className="mt-2 bg-blue-50 border border-blue-200 rounded p-2">
                <p className="text-xs text-blue-800">
                  Default: NACA 2412 (thickness=0.12, camber=0.02, position=0.4)
                </p>
              </div>
            </div>

            {/* Constraints Section */}
            <div>
              <h3 className="text-md font-semibold text-gray-800 mb-3">Aerodynamic Constraints</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Min Cl */}
                <div>
                  <label htmlFor="min-cl-constraint" className="block text-sm font-medium text-gray-700 mb-2">
                    Minimum Cl (Required)
                  </label>
                  <input
                    id="min-cl-constraint"
                    type="number"
                    step="0.01"
                    min="0.0"
                    max="2.0"
                    value={minClConstraint}
                    onChange={(e) => {
                      setMinClConstraint(e.target.value);
                      if (validationError) setValidationError('');
                    }}
                    disabled={isRunning}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                  />
                  <p className="mt-1 text-xs text-gray-500">
                    Minimum lift coefficient (default: 0.30)
                  </p>
                </div>

                {/* Max Cd (Optional) */}
                <div>
                  <label htmlFor="max-cd-constraint" className="block text-sm font-medium text-gray-700 mb-2">
                    Maximum Cd (Optional)
                  </label>
                  <input
                    id="max-cd-constraint"
                    type="number"
                    step="0.001"
                    min="0.0"
                    max="1.0"
                    value={maxCdConstraint}
                    onChange={(e) => {
                      setMaxCdConstraint(e.target.value);
                      if (validationError) setValidationError('');
                    }}
                    disabled={isRunning}
                    placeholder="None (no upper limit)"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                  />
                  <p className="mt-1 text-xs text-gray-500">
                    Optional maximum drag coefficient
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}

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
