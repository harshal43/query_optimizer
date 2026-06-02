import React from 'react';
import { useSelector } from 'react-redux';
import { RootState } from '../store';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { TrendingDown, DollarSign, Clock, Database } from 'lucide-react';

export const CostDashboard: React.FC = () => {
  const { result } = useSelector((state: RootState) => state.optimization);

  if (!result) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-8 text-center">
        <p className="text-gray-500 text-sm">Submit a query to see cost analysis</p>
      </div>
    );
  }

  const chartData = [
    { name: 'Original', credits: result.originalCredits, fill: '#ef4444' },
    { name: 'Optimized', credits: result.optimizedCredits, fill: '#22c55e' },
  ];

  const savings = result.originalCredits - result.optimizedCredits;
  const estimatedTimeSaved = Math.round(savings * 2.5); // Rough heuristic: 2.5 min per credit

  return (
    <div className="space-y-4">
      {/* Metric Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <div className="flex items-center gap-2 mb-2">
            <DollarSign size={16} className="text-primary-600" />
            <span className="text-xs font-medium text-gray-500">Original Cost</span>
          </div>
          <p className="text-2xl font-bold text-gray-900">{result.originalCredits.toFixed(2)}</p>
          <p className="text-xs text-gray-400 mt-1">credits</p>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <div className="flex items-center gap-2 mb-2">
            <TrendingDown size={16} className="text-success-600" />
            <span className="text-xs font-medium text-gray-500">Savings</span>
          </div>
          <p className="text-2xl font-bold text-success-600">-{result.savingsPercent.toFixed(1)}%</p>
          <p className="text-xs text-gray-400 mt-1">{savings.toFixed(2)} credits saved</p>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <div className="flex items-center gap-2 mb-2">
            <Clock size={16} className="text-primary-600" />
            <span className="text-xs font-medium text-gray-500">Est. Time Saved</span>
          </div>
          <p className="text-2xl font-bold text-gray-900">~{estimatedTimeSaved}</p>
          <p className="text-xs text-gray-400 mt-1">minutes per run</p>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <div className="flex items-center gap-2 mb-2">
            <Database size={16} className="text-primary-600" />
            <span className="text-xs font-medium text-gray-500">Warehouse</span>
          </div>
          <p className="text-2xl font-bold text-gray-900">{result.warehouseRecommendation || 'SMALL'}</p>
          <p className="text-xs text-gray-400 mt-1">recommended size</p>
        </div>
      </div>

      {/* Chart */}
      <div className="bg-white rounded-xl border border-gray-200 p-4">
        <h3 className="text-sm font-semibold text-gray-800 mb-4">Credit Comparison</h3>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={chartData} barSize={60}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
            <XAxis dataKey="name" tick={{ fontSize: 12 }} />
            <YAxis tick={{ fontSize: 12 }} />
            <Tooltip
              contentStyle={{ borderRadius: '8px', border: '1px solid #e5e7eb', fontSize: '12px' }}
            />
            <Bar dataKey="credits" radius={[4, 4, 0, 0]}>
              {chartData.map((entry, index) => (
                <Cell key={index} fill={entry.fill} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* A/B Test Results if available */}
      {result.variantA && result.variantB && (
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-800 mb-3">A/B Test Results</h3>
          <div className="grid grid-cols-2 gap-4">
            <div className={`p-3 rounded-lg border ${result.abWinner === 'A' ? 'border-success-300 bg-success-50' : 'border-gray-200 bg-gray-50'}`}>
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-gray-600">Variant A (Conservative)</span>
                {result.abWinner === 'A' && <span className="text-xs text-success-600 font-medium">Winner</span>}
              </div>
              <p className="text-lg font-bold text-gray-900">{result.variantACredits?.toFixed(2)} credits</p>
            </div>
            <div className={`p-3 rounded-lg border ${result.abWinner === 'B' ? 'border-success-300 bg-success-50' : 'border-gray-200 bg-gray-50'}`}>
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-gray-600">Variant B (Aggressive)</span>
                {result.abWinner === 'B' && <span className="text-xs text-success-600 font-medium">Winner</span>}
              </div>
              <p className="text-lg font-bold text-gray-900">{result.variantBCredits?.toFixed(2)} credits</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
