/**
 * Global optimization state via React Context
 */

import { createContext, useContext } from 'react';
import type { ReactNode } from 'react';
import { useOptimization } from '../hooks/useOptimization';
import type { UseOptimizationReturn } from '../hooks/useOptimization';

const OptimizationContext = createContext<UseOptimizationReturn | undefined>(undefined);

/**
 * Provider component for optimization state
 *
 * Wraps the app and provides optimization state to all children
 *
 * @example
 * <OptimizationProvider>
 *   <App />
 * </OptimizationProvider>
 */
export function OptimizationProvider({ children }: { children: ReactNode }) {
  const optimization = useOptimization();

  return (
    <OptimizationContext.Provider value={optimization}>
      {children}
    </OptimizationContext.Provider>
  );
}

/**
 * Hook to access optimization context
 *
 * Must be used within OptimizationProvider
 *
 * @throws Error if used outside OptimizationProvider
 *
 * @example
 * function MyComponent() {
 *   const { sessionId, status, startOptimization } = useOptimizationContext();
 *
 *   return (
 *     <button onClick={() => startOptimization({
 *       max_iterations: 10,
 *       angle_of_attack: 2.0,
 *       initial_thickness: 0.12,
 *       initial_max_camber: 0.02,
 *       initial_camber_position: 0.4,
 *       min_cl_constraint: 0.30
 *     })}>
 *       Start ({status})
 *     </button>
 *   );
 * }
 */
export function useOptimizationContext(): UseOptimizationReturn {
  const context = useContext(OptimizationContext);

  if (!context) {
    throw new Error('useOptimizationContext must be used within OptimizationProvider');
  }

  return context;
}
