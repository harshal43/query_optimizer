import React from 'react';
import { LLMProviderSelector } from './LLMProviderSelector';
import { SnowflakeConnector } from './SnowflakeConnector';
import { Snowflake, Menu } from 'lucide-react';
import { useDispatch } from 'react-redux';
import { toggleSidebar } from '../store/uiSlice';

export const Header: React.FC = () => {
  const dispatch = useDispatch();

  return (
    <header className="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-4 lg:px-6 sticky top-0 z-40">
      <div className="flex items-center gap-3">
        <button
          onClick={() => dispatch(toggleSidebar())}
          className="lg:hidden p-2 hover:bg-gray-100 rounded-lg"
        >
          <Menu size={20} />
        </button>
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
            <Snowflake size={18} className="text-white" />
          </div>
          <div>
            <h1 className="font-bold text-gray-900 text-lg leading-tight">Query Optimizer</h1>
            <p className="text-xs text-gray-500">Snowflake • Healthcare POC</p>
          </div>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <LLMProviderSelector />
        <div className="h-6 w-px bg-gray-200" />
        <SnowflakeConnector />
      </div>
    </header>
  );
};
