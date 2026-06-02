import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { setLLMProvider, updateLLMProvider } from '../store/sessionSlice';
import { RootState } from '../store';
import { Cpu, Brain, Sparkles } from 'lucide-react';

const PROVIDERS = [
  { id: 'claude', name: 'Claude Sonnet 4', icon: Brain, color: 'bg-orange-100 text-orange-700' },
  { id: 'gpt', name: 'GPT-4o', icon: Sparkles, color: 'bg-green-100 text-green-700' },
  { id: 'gemini', name: 'Gemini 2.5 Flash', icon: Cpu, color: 'bg-blue-100 text-blue-700' },
];

export const LLMProviderSelector: React.FC = () => {
  const dispatch = useDispatch();
  const { llmConfig, currentSession } = useSelector((state: RootState) => state.session);

  const handleChange = (provider: string) => {
    dispatch(setLLMProvider(provider));
    if (currentSession?.id) {
      dispatch(updateLLMProvider({ sessionId: currentSession.id, provider }));
    }
  };

  return (
    <div className="flex items-center gap-2">
      <span className="text-sm text-gray-500 font-medium">LLM:</span>
      <div className="flex bg-gray-100 rounded-lg p-1 gap-1">
        {PROVIDERS.map((provider) => {
          const Icon = provider.icon;
          const isActive = llmConfig.provider === provider.id;
          return (
            <button
              key={provider.id}
              onClick={() => handleChange(provider.id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm font-medium transition-all ${
                isActive
                  ? `${provider.color} shadow-sm`
                  : 'text-gray-600 hover:bg-gray-200'
              }`}
            >
              <Icon size={14} />
              <span className="hidden sm:inline">{provider.name}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
};
