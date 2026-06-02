import React, { useState } from 'react';
import { QueryEditor } from './QueryEditor';
import { AgentWorkflowVisualizer } from './AgentWorkflowVisualizer';
import { SideBySideComparator } from './SideBySideComparator';
import { CostDashboard } from './CostDashboard';
import { FeedbackPanel } from './FeedbackPanel';
import { useSelector } from 'react-redux';
import { RootState } from '../store';
import { LayoutGrid, GitCompare, BarChart3, Activity } from 'lucide-react';

type Tab = 'comparison' | 'agents' | 'cost';

export const QueryPanel: React.FC = () => {
  const [activeTab, setActiveTab] = useState<Tab>('comparison');
  const { isOptimizing, result } = useSelector((state: RootState) => state.optimization);

  const tabs: { id: Tab; label: string; icon: React.ElementType }[] = [
    { id: 'comparison', label: 'Comparison', icon: GitCompare },
    { id: 'agents', label: 'Agent Trace', icon: Activity },
    { id: 'cost', label: 'Cost Analysis', icon: BarChart3 },
  ];

  return (
    <div className="space-y-4">
      <QueryEditor />

      {/* Tab Bar */}
      {result && (
        <div className="flex items-center gap-1 bg-gray-100 p-1 rounded-lg w-fit">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-all ${
                  activeTab === tab.id
                    ? 'bg-white text-primary-700 shadow-sm'
                    : 'text-gray-600 hover:text-gray-800'
                }`}
              >
                <Icon size={14} />
                {tab.label}
              </button>
            );
          })}
        </div>
      )}

      {/* Tab Content */}
      {activeTab === 'comparison' && <SideBySideComparator />}
      {activeTab === 'agents' && <AgentWorkflowVisualizer />}
      {activeTab === 'cost' && <CostDashboard />}

      {/* Feedback */}
      {result && <FeedbackPanel />}
    </div>
  );
};
