import React, { useState, useEffect } from 'react';
import { searchKnowledge, getKnowledgeStats } from '../api';
import { KnowledgeEntry } from '../types';
import { Search, BookOpen, TrendingUp, Star } from 'lucide-react';

export const KnowledgePanel: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState<KnowledgeEntry[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      const data = await getKnowledgeStats();
      setStats(data);
    } catch (err) {
      console.error('Failed to load stats:', err);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    setLoading(true);
    try {
      const data = await searchKnowledge(searchQuery);
      setResults(data.results || []);
    } catch (err) {
      console.error('Search failed:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Knowledge Base</h2>
        {stats && (
          <div className="flex items-center gap-3 text-xs text-gray-500">
            <span>Patterns: {stats.patterns?.total_entries || 0}</span>
            <span>Practices: {stats.best_practices?.total_entries || 0}</span>
            <span>Outcomes: {stats.outcomes?.total_entries || 0}</span>
          </div>
        )}
      </div>

      {/* Search */}
      <div className="flex items-center gap-2">
        <div className="flex-1 relative">
          <Search size={14} className="absolute left-3 top-2.5 text-gray-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            placeholder="Search optimization patterns and best practices..."
            className="w-full pl-9 pr-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <button
          onClick={handleSearch}
          disabled={loading}
          className="px-4 py-2 bg-primary-600 text-white rounded-lg text-sm font-medium hover:bg-primary-700 disabled:opacity-50 transition-colors"
        >
          {loading ? 'Searching...' : 'Search'}
        </button>
      </div>

      {/* Results */}
      <div className="space-y-3">
        {results.map((entry, index) => (
          <div key={index} className="bg-white rounded-xl border border-gray-200 p-4">
            <div className="flex items-start justify-between mb-2">
              <div className="flex items-center gap-2">
                <BookOpen size={16} className="text-primary-600" />
                <h3 className="text-sm font-semibold text-gray-800">{entry.title}</h3>
              </div>
              <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full">
                {entry.category}
              </span>
            </div>
            <p className="text-sm text-gray-600 mb-3">{entry.content}</p>
            <div className="flex items-center gap-4 text-xs text-gray-500">
              <span className="flex items-center gap-1">
                <Star size={12} />
                Success rate: {(entry.successRate * 100).toFixed(0)}%
              </span>
              <span className="flex items-center gap-1">
                <TrendingUp size={12} />
                Avg savings: {entry.avgSavings.toFixed(1)}%
              </span>
              {entry.similarityScore && (
                <span className="text-primary-600">
                  Similarity: {(entry.similarityScore * 100).toFixed(0)}%
                </span>
              )}
            </div>
          </div>
        ))}
        {results.length === 0 && !loading && searchQuery && (
          <div className="text-center py-8 text-gray-500 text-sm">No results found</div>
        )}
      </div>
    </div>
  );
};
