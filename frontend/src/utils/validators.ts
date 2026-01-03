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
