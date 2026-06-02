import React, { useEffect, useState } from 'react';
import { getSnowflakeHistory } from '../api';
import { QueryHistoryItem } from '../types';
import { Clock, Database, CheckCircle, AlertCircle } from 'lucide-react';

export const HistoryPanel: React.FC = () => {
  const [history, setHistory] = useState<QueryHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      const data = await getSnowflakeHistory();
      setHistory(data.queries || []);
    } catch (err) {
      console.error('Failed to load history:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-6 h-6 border-2 border-primary-600 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Query History</h2>
        <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded-full">
          {history.length} queries
        </span>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Query</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Warehouse</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Credits</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Duration</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {history.map((item) => (
                <tr key={item.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3">
                    <p className="font-mono text-xs text-gray-700 truncate max-w-md">{item.queryText}</p>
                  </td>
                  <td className="px-4 py-3">
                    <span className="text-xs font-medium text-gray-600">{item.warehouse}</span>
                  </td>
                  <td className="px-4 py-3">
                    <span className="text-xs font-medium text-gray-900">{item.creditsUsed.toFixed(2)}</span>
                  </td>
                  <td className="px-4 py-3">
                    <span className="text-xs text-gray-500">{(item.durationMs / 1000).toFixed(1)}s</span>
                  </td>
                  <td className="px-4 py-3">
                    {item.status === 'SUCCESS' ? (
                      <span className="flex items-center gap-1 text-xs text-success-600">
                        <CheckCircle size={12} />
                        Success
                      </span>
                    ) : (
                      <span className="flex items-center gap-1 text-xs text-warning-600">
                        <AlertCircle size={12} />
                        {item.status}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
