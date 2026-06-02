import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { setActivePanel } from '../store/uiSlice';
import { RootState } from '../store';
import { Terminal, History, BookOpen, Settings, ChevronRight } from 'lucide-react';

const NAV_ITEMS = [
  { id: 'query' as const, label: 'Query Optimizer', icon: Terminal },
  { id: 'history' as const, label: 'History', icon: History },
  { id: 'knowledge' as const, label: 'Knowledge Base', icon: BookOpen },
  { id: 'settings' as const, label: 'Settings', icon: Settings },
];

export const Sidebar: React.FC = () => {
  const dispatch = useDispatch();
  const { activePanel, sidebarOpen } = useSelector((state: RootState) => state.ui);

  if (!sidebarOpen) return null;

  return (
    <aside className="w-64 bg-gray-50 border-r border-gray-200 h-[calc(100vh-4rem)] sticky top-16 overflow-y-auto">
      <nav className="p-3 space-y-1">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = activePanel === item.id;
          return (
            <button
              key={item.id}
              onClick={() => dispatch(setActivePanel(item.id))}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                isActive
                  ? 'bg-primary-50 text-primary-700'
                  : 'text-gray-600 hover:bg-gray-100'
              }`}
            >
              <Icon size={18} />
              <span className="flex-1 text-left">{item.label}</span>
              {isActive && <ChevronRight size={14} />}
            </button>
          );
        })}
      </nav>

      <div className="px-4 py-3 mt-4">
        <div className="bg-white rounded-lg border border-gray-200 p-3">
          <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">System Status</h4>
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-600">Agents</span>
              <span className="text-success-600 font-medium">7 Active</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-600">Knowledge</span>
              <span className="text-primary-600 font-medium">Indexed</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-600">Mode</span>
              <span className="text-warning-600 font-medium">Demo</span>
            </div>
          </div>
        </div>
      </div>
    </aside>
  );
};
