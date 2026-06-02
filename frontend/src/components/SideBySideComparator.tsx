import React from 'react';
import { useSelector } from 'react-redux';
import { RootState } from '../store';
import { AlertTriangle, CheckCircle, ArrowRight } from 'lucide-react';

export const SideBySideComparator: React.FC = () => {
  const { result } = useSelector((state: RootState) => state.optimization);
  const { originalSql } = useSelector((state: RootState) => state.query);

  if (!result) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-8 text-center">
        <p className="text-gray-500 text-sm">Submit a query to see the optimization comparison</p>
      </div>
    );
  }

  const originalLines = originalSql.split('\n');
  const optimizedLines = (result.optimizedSql || '').split('\n');

  // Simple diff highlighting
  const maxLines = Math.max(originalLines.length, optimizedLines.length);
  const diffLines = [];
  for (let i = 0; i < maxLines; i++) {
    const orig = originalLines[i] || '';
    const opt = optimizedLines[i] || '';
    const changed = orig.trim() !== opt.trim() && (orig.trim() || opt.trim());
    diffLines.push({ original: orig, optimized: opt, changed });
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-100 bg-gray-50 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-gray-800">Query Comparison</h3>
        <div className="flex items-center gap-2">
          {result.isValid && result.isEquivalent ? (
            <span className="flex items-center gap-1 text-xs text-success-600 bg-success-50 px-2 py-1 rounded-full">
              <CheckCircle size={12} />
              Valid & Equivalent
            </span>
          ) : (
            <span className="flex items-center gap-1 text-xs text-warning-600 bg-warning-50 px-2 py-1 rounded-full">
              <AlertTriangle size={12} />
              Needs Review
            </span>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 divide-y lg:divide-y-0 lg:divide-x divide-gray-200">
        {/* Original */}
        <div className="p-4">
          <div className="flex items-center gap-2 mb-3">
            <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Original</span>
            <span className="text-xs text-gray-400">{result.originalCredits.toFixed(2)} credits</span>
          </div>
          <div className="bg-gray-50 rounded-lg p-3 overflow-x-auto">
            <pre className="text-xs font-mono text-gray-700 whitespace-pre-wrap">
              {originalSql}
            </pre>
          </div>
        </div>

        {/* Optimized */}
        <div className="p-4">
          <div className="flex items-center gap-2 mb-3">
            <span className="text-xs font-semibold text-success-600 uppercase tracking-wider">Optimized</span>
            <span className="text-xs text-success-600 font-medium">{result.optimizedCredits.toFixed(2)} credits</span>
            <span className="text-xs text-success-600 bg-success-50 px-1.5 py-0.5 rounded">
              -{result.savingsPercent.toFixed(1)}%
            </span>
          </div>
          <div className="bg-success-50 rounded-lg p-3 overflow-x-auto border border-success-100">
            <pre className="text-xs font-mono text-gray-800 whitespace-pre-wrap">
              {result.optimizedSql || 'No optimization applied'}
            </pre>
          </div>
        </div>
      </div>

      {/* Explanation */}
      {result.explanation && (
        <div className="px-4 py-3 border-t border-gray-100 bg-primary-50">
          <h4 className="text-xs font-semibold text-primary-700 mb-1">Optimization Explanation</h4>
          <p className="text-sm text-primary-800 whitespace-pre-wrap">{result.explanation}</p>
        </div>
      )}
    </div>
  );
};
