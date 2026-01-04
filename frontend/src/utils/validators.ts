/**
 * Input validation utilities
 */

export interface ValidationResult {
  isValid: boolean;
  error?: string;
}

/**
 * Validate max iterations input
 *
 * Rules:
 * - Must be a number
 * - Must be between 1 and 100
 *
 * @param value - Input value to validate
 * @returns Validation result with error message if invalid
 */
export function validateMaxIterations(value: string | number): ValidationResult {
  const num = typeof value === 'string' ? parseInt(value, 10) : value;

  if (isNaN(num)) {
    return {
      isValid: false,
      error: 'Must be a valid number',
    };
  }

  if (num < 1) {
    return {
      isValid: false,
      error: 'Must be at least 1',
    };
  }

  if (num > 100) {
    return {
      isValid: false,
      error: 'Must be 100 or less',
    };
  }

  return { isValid: true };
}

/**
 * Validate angle of attack input
 *
 * Rules:
 * - Must be a number
 * - Must be between -5.0 and 15.0 degrees
 *
 * @param value - Input value to validate
 * @returns Validation result with error message if invalid
 */
export function validateAngleOfAttack(value: string | number): ValidationResult {
  const num = typeof value === 'string' ? parseFloat(value) : value;

  if (isNaN(num)) {
    return { isValid: false, error: 'Must be a number' };
  }

  if (num < -5.0) {
    return { isValid: false, error: 'Must be ≥ -5.0°' };
  }

  if (num > 15.0) {
    return { isValid: false, error: 'Must be ≤ 15.0°' };
  }

  return { isValid: true };
}

/**
 * Validate airfoil thickness input
 *
 * Rules:
 * - Must be a number
 * - Must be between 0.08 and 0.20 (8% - 20% of chord)
 *
 * @param value - Input value to validate
 * @returns Validation result with error message if invalid
 */
export function validateThickness(value: string | number): ValidationResult {
  const num = typeof value === 'string' ? parseFloat(value) : value;

  if (isNaN(num)) {
    return { isValid: false, error: 'Must be a number' };
  }

  if (num < 0.08) {
    return { isValid: false, error: 'Must be ≥ 0.08' };
  }

  if (num > 0.20) {
    return { isValid: false, error: 'Must be ≤ 0.20' };
  }

  return { isValid: true };
}

/**
 * Validate maximum camber input
 *
 * Rules:
 * - Must be a number
 * - Must be between 0.0 and 0.08 (0% - 8% of chord)
 *
 * @param value - Input value to validate
 * @returns Validation result with error message if invalid
 */
export function validateMaxCamber(value: string | number): ValidationResult {
  const num = typeof value === 'string' ? parseFloat(value) : value;

  if (isNaN(num)) {
    return { isValid: false, error: 'Must be a number' };
  }

  if (num < 0.0) {
    return { isValid: false, error: 'Must be ≥ 0.0' };
  }

  if (num > 0.08) {
    return { isValid: false, error: 'Must be ≤ 0.08' };
  }

  return { isValid: true };
}

/**
 * Validate camber position input
 *
 * Rules:
 * - Must be a number
 * - Must be between 0.2 and 0.6 (20% - 60% of chord)
 *
 * @param value - Input value to validate
 * @returns Validation result with error message if invalid
 */
export function validateCamberPosition(value: string | number): ValidationResult {
  const num = typeof value === 'string' ? parseFloat(value) : value;

  if (isNaN(num)) {
    return { isValid: false, error: 'Must be a number' };
  }

  if (num < 0.2) {
    return { isValid: false, error: 'Must be ≥ 0.2' };
  }

  if (num > 0.6) {
    return { isValid: false, error: 'Must be ≤ 0.6' };
  }

  return { isValid: true };
}

/**
 * Validate minimum Cl constraint
 *
 * Rules:
 * - Must be a number
 * - Must be between 0.0 and 2.0
 *
 * @param value - Input value to validate
 * @returns Validation result with error message if invalid
 */
export function validateMinCl(value: string | number): ValidationResult {
  const num = typeof value === 'string' ? parseFloat(value) : value;

  if (isNaN(num)) {
    return { isValid: false, error: 'Must be a number' };
  }

  if (num < 0.0) {
    return { isValid: false, error: 'Must be ≥ 0.0' };
  }

  if (num > 2.0) {
    return { isValid: false, error: 'Must be ≤ 2.0' };
  }

  return { isValid: true };
}

/**
 * Validate maximum Cd constraint (optional)
 *
 * Rules:
 * - Must be a number
 * - Must be between 0.0 and 1.0
 *
 * @param value - Input value to validate
 * @returns Validation result with error message if invalid
 */
export function validateMaxCd(value: string | number): ValidationResult {
  const num = typeof value === 'string' ? parseFloat(value) : value;

  if (isNaN(num)) {
    return { isValid: false, error: 'Must be a number' };
  }

  if (num < 0.0) {
    return { isValid: false, error: 'Must be ≥ 0.0' };
  }

  if (num > 1.0) {
    return { isValid: false, error: 'Must be ≤ 1.0' };
  }

  return { isValid: true };
}
