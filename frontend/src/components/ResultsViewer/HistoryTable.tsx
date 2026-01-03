/**
 * History table component with sorting
 */

import { useState, useMemo } from 'react';
import { useOptimizationContext } from '../../context/OptimizationContext';
import { useHistoryData } from '../../hooks/useHistoryData';
import { formatNumber } from '../../utils/formatters';
import type { AeroResults, GeometryParams } from '../../types/geometry';

type SortField = 'iteration' | 'Cd' | 'Cl' | 'L_D' | 'thickness' | 'max_camber' | 'camber_position';
type SortDirection = 'asc' | 'desc';

interface TableRow {
  iteration: number;
  design: GeometryParams;
  result: AeroResults;
}

export function HistoryTable() {
  const { sessionId, status } = useOptimizationContext();
  const { designs, results, isLoading } = useHistoryData(sessionId);

  const [sortField, setSortField] = useState<SortField>('iteration');
  const [sortDirection, setSortDirection] = useState<SortDirection>('asc');

  const CL_CONSTRAINT = 0.3;

  // Combine designs and results into table rows
  const tableData: TableRow[] = useMemo(() => {
    return designs.map((design, index) => ({
      iteration: index + 1,
      design,
      result: results[index],
    }));
  }, [designs, results]);

  // Sort data
  const sortedData = useMemo(() => {
    if (tableData.length === 0) return [];

    const sorted = [...tableData].sort((a, b) => {
      let aVal: number;
      let bVal: number;

      switch (sortField) {
        case 'iteration':
          aVal = a.iteration;
          bVal = b.iteration;
          break;
        case 'Cd':
        case 'Cl':
        case 'L_D':
          aVal = a.result[sortField];
          bVal = b.result[sortField];
          break;
        case 'thickness':
        case 'max_camber':
        case 'camber_position':
          aVal = a.design[sortField];
          bVal = b.design[sortField];
          break;
        default:
          return 0;
      }

      return sortDirection === 'asc' ? aVal - bVal : bVal - aVal;
    });

    return sorted;
  }, [tableData, sortField, sortDirection]);

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('asc');
    }
  };

  const SortIcon = ({ field }: { field: SortField }) => {
    if (sortField !== field) {
      return <span className="text-gray-400">⇅</span>;
    }
    return <span>{sortDirection === 'asc' ? '↑' : '↓'}</span>;
  };

  if (status === 'idle') {
    return null;
  }

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Iteration History</h3>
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

  if (sortedData.length === 0) {
    return null;
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h3 className="text-xl font-bold text-gray-800 mb-4">
        Iteration History ({sortedData.length} designs)
      </h3>

      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th
                onClick={() => handleSort('iteration')}
                className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              >
                Iteration <SortIcon field="iteration" />
              </th>
              <th
                onClick={() => handleSort('Cd')}
                className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              >
                Cd <SortIcon field="Cd" />
              </th>
              <th
                onClick={() => handleSort('Cl')}
                className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              >
                Cl <SortIcon field="Cl" />
              </th>
              <th
                onClick={() => handleSort('L_D')}
                className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              >
                L/D <SortIcon field="L_D" />
              </th>
              <th
                onClick={() => handleSort('thickness')}
                className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              >
                Thickness <SortIcon field="thickness" />
              </th>
              <th
                onClick={() => handleSort('max_camber')}
                className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              >
                Camber <SortIcon field="max_camber" />
              </th>
              <th
                onClick={() => handleSort('camber_position')}
                className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              >
                Position <SortIcon field="camber_position" />
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {sortedData.map((row) => {
              const constraintViolation = row.result.Cl < CL_CONSTRAINT;

              return (
                <tr
                  key={row.iteration}
                  className={constraintViolation ? 'bg-red-50' : 'hover:bg-gray-50'}
                >
                  <td className="px-4 py-3 whitespace-nowrap text-sm font-medium text-gray-900">
                    {row.iteration}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-700">
                    {formatNumber(row.result.Cd, 4)}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-700">
                    {formatNumber(row.result.Cl, 4)}
                    {constraintViolation && (
                      <span className="ml-2 text-xs text-red-600">⚠</span>
                    )}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-700">
                    {formatNumber(row.result.L_D, 2)}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-700">
                    {formatNumber(row.design.thickness, 3)}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-700">
                    {formatNumber(row.design.max_camber, 3)}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-700">
                    {formatNumber(row.design.camber_position, 2)}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Legend */}
      <div className="mt-4 flex items-center gap-4 text-xs text-gray-500">
        <div className="flex items-center gap-1">
          <span className="h-3 w-3 bg-red-50 border border-red-200 rounded" />
          <span>Constraint violation (Cl &lt; 0.30)</span>
        </div>
      </div>
    </div>
  );
}
