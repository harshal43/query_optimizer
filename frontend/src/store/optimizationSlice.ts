import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { AgentStep, OptimizationResult, SSEEvent } from '../types';

interface OptimizationState {
  result: OptimizationResult | null;
  agentSteps: AgentStep[];
  currentStep: number;
  totalSteps: number;
  isComplete: boolean;
  isError: boolean;
  errorMessage: string | null;
  sideBySide: {
    showDiff: boolean;
    highlightSyntax: boolean;
  };
  feedback: {
    rating: -1 | 0 | 1 | null;
    comment: string;
  };
}

const initialState: OptimizationState = {
  result: null,
  agentSteps: [],
  currentStep: 0,
  totalSteps: 7,
  isComplete: false,
  isError: false,
  errorMessage: null,
  sideBySide: {
    showDiff: true,
    highlightSyntax: true,
  },
  feedback: {
    rating: null,
    comment: '',
  },
};

const optimizationSlice = createSlice({
  name: 'optimization',
  initialState,
  reducers: {
    addAgentStep: (state, action: PayloadAction<AgentStep>) => {
      state.agentSteps.push(action.payload);
      state.currentStep = action.payload.stepOrder;
    },
    setResult: (state, action: PayloadAction<OptimizationResult>) => {
      state.result = action.payload;
      state.isComplete = true;
      state.isOptimizing = false;
    },
    setTotalSteps: (state, action: PayloadAction<number>) => {
      state.totalSteps = action.payload;
    },
    setError: (state, action: PayloadAction<string>) => {
      state.isError = true;
      state.errorMessage = action.payload;
      state.isOptimizing = false;
    },
    resetOptimization: (state) => {
      state.result = null;
      state.agentSteps = [];
      state.currentStep = 0;
      state.isComplete = false;
      state.isError = false;
      state.errorMessage = null;
      state.feedback = { rating: null, comment: '' };
    },
    setSideBySide: (state, action: PayloadAction<{ showDiff?: boolean; highlightSyntax?: boolean }>) => {
      state.sideBySide = { ...state.sideBySide, ...action.payload };
    },
    setFeedback: (state, action: PayloadAction<{ rating: -1 | 0 | 1; comment?: string }>) => {
      state.feedback = { ...state.feedback, ...action.payload };
    },
    processSSEEvent: (state, action: PayloadAction<SSEEvent>) => {
      const event = action.payload;
      switch (event.type) {
        case 'start':
          state.totalSteps = event.data.total_steps || 7;
          state.isComplete = false;
          state.isError = false;
          break;
        case 'step_running':
          state.currentStep = event.data.step;
          break;
        case 'step_completed':
          state.agentSteps.push({
            agentName: event.data.agent,
            stepOrder: event.data.step,
            outputData: event.data.output,
            timestamp: event.timestamp,
          });
          state.currentStep = event.data.step;
          break;
        case 'completed':
          state.result = event.data;
          state.isComplete = true;
          break;
        case 'error':
          state.isError = true;
          state.errorMessage = event.data.message;
          break;
      }
    },
  },
});

export const {
  addAgentStep,
  setResult,
  setTotalSteps,
  setError,
  resetOptimization,
  setSideBySide,
  setFeedback,
  processSSEEvent,
} = optimizationSlice.actions;
export default optimizationSlice.reducer;
