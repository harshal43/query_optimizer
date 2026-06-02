import React from 'react';
import { useSelector } from 'react-redux';
import { RootState } from '../store';
import { CheckCircle, Circle, AlertCircle, Loader, Bot, Search, Lightbulb, PenTool, DollarSign, Shield, MessageSquare } from 'lucide-react';

const AGENT_ICONS: Record<string, React.ElementType> = {
  'QueryAnalyzer': Bot,
  'KnowledgeRetrievalAgent': Search,
  'OptimizationStrategist': Lightbulb,
  'QueryRewriter': PenTool,
  'CostEstimator': DollarSign,
  'Validator': Shield,
  'ExplanationAgent': MessageSquare,
};

const AGENT_NAMES: Record<string, string> = {
  'QueryAnalyzer': 'Query Analyzer',
  'KnowledgeRetrievalAgent': 'Knowledge Retrieval',
  'OptimizationStrategist': 'Optimization Strategist',
  'QueryRewriter': 'Query Rewriter',
  'CostEstimator': 'Cost Estimator',
  'Validator': 'Validator',
  'ExplanationAgent': 'Explanation Agent',
};

export const AgentWorkflowVisualizer: React.FC = () => {
  const { agentSteps, currentStep, totalSteps, isComplete, isError } = useSelector(
    (state: RootState) => state.optimization
  );
  const { isOptimizing } = useSelector((state: RootState) => state.query);

  const agents = [
    'QueryAnalyzer',
    'KnowledgeRetrievalAgent',
    'OptimizationStrategist',
    'QueryRewriter',
    'CostEstimator',
    'Validator',
    'ExplanationAgent',
  ];

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-100 bg-gray-50">
        <h3 className="text-sm font-semibold text-gray-800">Agent Workflow</h3>
      </div>
      <div className="p-4">
        <div className="space-y-3">
          {agents.map((agent, index) => {
            const Icon = AGENT_ICONS[agent] || Circle;
            const stepNumber = index + 1;
            const step = agentSteps.find((s) => s.stepOrder === stepNumber);
            const isRunning = isOptimizing && currentStep === stepNumber && !step;
            const isDone = !!step || (isComplete && stepNumber <= currentStep);
            const hasError = isError && stepNumber === currentStep;

            return (
              <div
                key={agent}
                className={`flex items-start gap-3 p-3 rounded-lg transition-all ${
                  isRunning ? 'bg-primary-50 border border-primary-200' : 
                  isDone ? 'bg-gray-50' : 'bg-white'
                }`}
              >
                <div className="flex-shrink-0 mt-0.5">
                  {hasError ? (
                    <AlertCircle size={18} className="text-danger-500" />
                  ) : isDone ? (
                    <CheckCircle size={18} className="text-success-500" />
                  ) : isRunning ? (
                    <Loader size={18} className="text-primary-600 animate-spin" />
                  ) : (
                    <Circle size={18} className="text-gray-300" />
                  )}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <Icon size={14} className="text-gray-400" />
                    <span className={`text-sm font-medium ${
                      isDone ? 'text-gray-900' : isRunning ? 'text-primary-700' : 'text-gray-400'
                    }`}>
                      {AGENT_NAMES[agent] || agent}
                    </span>
                    <span className="text-xs text-gray-400">Step {stepNumber}</span>
                  </div>
                  {step?.reasoning && (
                    <p className="text-xs text-gray-500 mt-1 line-clamp-2">{step.reasoning}</p>
                  )}
                  {step?.outputData && (
                    <p className="text-xs text-gray-400 mt-1 font-mono line-clamp-1">{step.outputData}</p>
                  )}
                  {isRunning && (
                    <p className="text-xs text-primary-600 mt-1 animate-pulse">Processing...</p>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {/* Progress bar */}
        <div className="mt-4">
          <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-primary-600 rounded-full transition-all duration-500"
              style={{ width: `${((currentStep) / totalSteps) * 100}%` }}
            />
          </div>
          <div className="flex justify-between mt-1">
            <span className="text-xs text-gray-400">
              {isComplete ? 'Complete' : `Step ${currentStep} of ${totalSteps}`}
            </span>
            <span className="text-xs text-gray-400">
              {Math.round(((currentStep) / totalSteps) * 100)}%
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};
