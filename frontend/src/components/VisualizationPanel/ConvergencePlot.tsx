/**
 * Convergence plot component with dual y-axis
 */

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts';
import type { AeroResults } from '../../types/geometry';

interface ConvergencePlotProps {
  results: AeroResults[];
}

interface ChartDataPoint {
  iteration: number;
  Cd: number;
  Cl: number;
}

const CL_CONSTRAINT = 0.3; // Minimum Cl requirement

export function ConvergencePlot({ results }: ConvergencePlotProps) {
  if (results.length === 0) {
    return (
      <div className="flex items-center justify-center h-64 bg-gray-50 rounded-lg">
        <p className="text-gray-500">No data to display</p>
      </div>
    );
  }

  // Prepare chart data
  const chartData: ChartDataPoint[] = results.map((result, index) => ({
    iteration: index + 1,
    Cd: result.Cd,
    Cl: result.Cl,
  }));

  return (
    <div className="bg-white rounded-lg p-4">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">Convergence Plot</h3>

      <ResponsiveContainer width="100%" height={400}>
        <LineChart
          data={chartData}
          margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />

          {/* X Axis */}
          <XAxis
            dataKey="iteration"
            label={{ value: 'Iteration', position: 'insideBottom', offset: -5 }}
            stroke="#6b7280"
          />

          {/* Left Y Axis (Cd) */}
          <YAxis
            yAxisId="left"
            label={{ value: 'Cd (Drag Coefficient)', angle: -90, position: 'insideLeft' }}
            stroke="#ef4444"
            domain={['auto', 'auto']}
          />

          {/* Right Y Axis (Cl) */}
          <YAxis
            yAxisId="right"
            orientation="right"
            label={{ value: 'Cl (Lift Coefficient)', angle: 90, position: 'insideRight' }}
            stroke="#3b82f6"
            domain={[0, 'auto']}
          />

          {/* Constraint line */}
          <ReferenceLine
            yAxisId="right"
            y={CL_CONSTRAINT}
            stroke="#10b981"
            strokeDasharray="5 5"
            label={{ value: 'Cl ≥ 0.30', position: 'right', fill: '#10b981' }}
          />

          {/* Tooltip */}
          <Tooltip
            contentStyle={{
              backgroundColor: '#ffffff',
              border: '1px solid #e5e7eb',
              borderRadius: '0.5rem',
            }}
            formatter={(value) => (typeof value === 'number' ? value.toFixed(4) : value)}
          />

          {/* Legend */}
          <Legend />

          {/* Lines */}
          <Line
            yAxisId="left"
            type="monotone"
            dataKey="Cd"
            stroke="#ef4444"
            strokeWidth={2}
            dot={{ fill: '#ef4444', r: 4 }}
            activeDot={{ r: 6 }}
            name="Drag Coefficient"
          />
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="Cl"
            stroke="#3b82f6"
            strokeWidth={2}
            dot={{ fill: '#3b82f6', r: 4 }}
            activeDot={{ r: 6 }}
            name="Lift Coefficient"
          />
        </LineChart>
      </ResponsiveContainer>

      {/* Summary Stats */}
      <div className="mt-4 grid grid-cols-2 gap-4">
        <div className="bg-red-50 rounded-lg p-3">
          <p className="text-xs text-red-600 mb-1">Best Cd</p>
          <p className="text-xl font-bold text-red-900">
            {Math.min(...results.map((r) => r.Cd)).toFixed(4)}
          </p>
        </div>
        <div className="bg-blue-50 rounded-lg p-3">
          <p className="text-xs text-blue-600 mb-1">Best Cl</p>
          <p className="text-xl font-bold text-blue-900">
            {Math.max(...results.map((r) => r.Cl)).toFixed(4)}
          </p>
        </div>
      </div>
    </div>
  );
}
