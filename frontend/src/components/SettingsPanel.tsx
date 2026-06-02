import React from 'react';
import { useSelector } from 'react-redux';
import { RootState } from '../store';
import { Cpu, Database, Shield, Info } from 'lucide-react';

export const SettingsPanel: React.FC = () => {
  const { llmConfig, currentSession } = useSelector((state: RootState) => state.session);

  return (
    <div className="space-y-6 max-w-2xl">
      <h2 className="text-lg font-semibold text-gray-900">Settings</h2>

      {/* LLM Configuration */}
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <div className="flex items-center gap-2 mb-4">
          <Cpu size={18} className="text-primary-600" />
          <h3 className="text-sm font-semibold text-gray-800">LLM Configuration</h3>
        </div>
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-medium text-gray-500 mb-1 block">Provider</label>
              <div className="px-3 py-2 bg-gray-50 rounded-lg text-sm text-gray-700 font-medium">
                {llmConfig.provider === 'claude' ? 'Claude Sonnet 4' :
                 llmConfig.provider === 'gpt' ? 'GPT-4o' : 'Gemini 2.5 Flash'}
              </div>
            </div>
            <div>
              <label className="text-xs font-medium text-gray-500 mb-1 block">Model</label>
              <div className="px-3 py-2 bg-gray-50 rounded-lg text-sm text-gray-700 font-medium">
                {llmConfig.model}
              </div>
            </div>
          </div>
          <div className="flex items-start gap-2 bg-blue-50 p-3 rounded-lg">
            <Info size={14} className="text-blue-600 mt-0.5" />
            <p className="text-xs text-blue-700">
              API keys are configured via backend environment variables (.env file). 
              Contact your administrator to change endpoints or models.
            </p>
          </div>
        </div>
      </div>

      {/* Session Info */}
      {currentSession && (
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <div className="flex items-center gap-2 mb-4">
            <Shield size={18} className="text-primary-600" />
            <h3 className="text-sm font-semibold text-gray-800">Session Information</h3>
          </div>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between py-2 border-b border-gray-100">
              <span className="text-gray-500">Session ID</span>
              <span className="font-mono text-gray-700">{currentSession.id}</span>
            </div>
            <div className="flex justify-between py-2 border-b border-gray-100">
              <span className="text-gray-500">Created</span>
              <span className="text-gray-700">{new Date(currentSession.createdAt).toLocaleString()}</span>
            </div>
            <div className="flex justify-between py-2">
              <span className="text-gray-500">Active LLM</span>
              <span className="text-gray-700">{currentSession.llmProvider}</span>
            </div>
          </div>
        </div>
      )}

      {/* About */}
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <div className="flex items-center gap-2 mb-4">
          <Database size={18} className="text-primary-600" />
          <h3 className="text-sm font-semibold text-gray-800">About</h3>
        </div>
        <div className="text-sm text-gray-600 space-y-2">
          <p>Snowflake Query Optimizer POC v0.1.0</p>
          <p>Multi-agent system with adaptive learning for Snowflake SQL optimization.</p>
          <div className="flex flex-wrap gap-2 mt-3">
            <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">React 18</span>
            <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">Redux Toolkit</span>
            <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">FastAPI</span>
            <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">PostgreSQL</span>
            <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">FAISS</span>
          </div>
        </div>
      </div>
    </div>
  );
};
