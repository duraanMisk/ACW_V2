/**
 * Status badge component
 */

import type { OptimizationStatus } from '../../types/optimization';

interface StatusBadgeProps {
  status: OptimizationStatus;
}

const statusConfig: Record<
  OptimizationStatus,
  { label: string; className: string }
> = {
  idle: {
    label: 'Idle',
    className: 'bg-gray-100 text-gray-800',
  },
  queued: {
    label: 'Queued',
    className: 'bg-yellow-100 text-yellow-800',
  },
  running: {
    label: 'Running',
    className: 'bg-blue-100 text-blue-800',
  },
  completed: {
    label: 'Completed',
    className: 'bg-green-100 text-green-800',
  },
  failed: {
    label: 'Failed',
    className: 'bg-red-100 text-red-800',
  },
  stopped: {
    label: 'Stopped',
    className: 'bg-orange-100 text-orange-800',
  },
};

export function StatusBadge({ status }: StatusBadgeProps) {
  const config = statusConfig[status];

  return (
    <span
      className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${config.className}`}
    >
      {status === 'running' && (
        <svg
          className="animate-spin -ml-1 mr-2 h-4 w-4"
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
      )}
      {config.label}
    </span>
  );
}
