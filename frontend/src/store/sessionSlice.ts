import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { Session, LLMConfig } from '../types';
import { api } from '../api';

interface SessionState {
  currentSession: Session | null;
  llmConfig: LLMConfig;
  snowflakeMock: {
    status: 'disconnected' | 'connected';
    warehouse: string;
    database: string;
    schema: string;
  };
  loading: boolean;
  error: string | null;
}

const initialState: SessionState = {
  currentSession: null,
  llmConfig: {
    provider: 'claude',
    model: 'claude-sonnet-4',
  },
  snowflakeMock: {
    status: 'disconnected',
    warehouse: 'SMALL',
    database: 'HEALTHCARE_DEMO',
    schema: 'PUBLIC',
  },
  loading: false,
  error: null,
};

export const createSession = createAsyncThunk(
  'session/create',
  async (llmProvider: string) => {
    const response = await api.post('/api/v1/sessions', {
      llm_provider: llmProvider,
    });
    return response.data;
  }
);

export const updateLLMProvider = createAsyncThunk(
  'session/updateLLM',
  async ({ sessionId, provider }: { sessionId: string; provider: string }) => {
    const response = await api.put(`/api/v1/sessions/${sessionId}/llm`, {
      llm_provider: provider,
    });
    return response.data;
  }
);

export const connectSnowflake = createAsyncThunk(
  'session/connectSnowflake',
  async (config: { warehouse: string; database: string; schema: string }) => {
    const response = await api.post('/api/v1/snowflake/connect', config);
    return response.data;
  }
);

const sessionSlice = createSlice({
  name: 'session',
  initialState,
  reducers: {
    setLLMProvider: (state, action: PayloadAction<string>) => {
      state.llmConfig.provider = action.payload as LLMConfig['provider'];
      if (action.payload === 'claude') state.llmConfig.model = 'claude-sonnet-4';
      if (action.payload === 'gpt') state.llmConfig.model = 'gpt-4o';
      if (action.payload === 'gemini') state.llmConfig.model = 'gemini-2.5-flash';
    },
    setSnowflakeWarehouse: (state, action: PayloadAction<string>) => {
      state.snowflakeMock.warehouse = action.payload;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(createSession.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createSession.fulfilled, (state, action) => {
        state.loading = false;
        state.currentSession = action.payload;
      })
      .addCase(createSession.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to create session';
      })
      .addCase(updateLLMProvider.fulfilled, (state, action) => {
        state.currentSession = action.payload;
        state.llmConfig.provider = action.payload.llm_provider as LLMConfig['provider'];
        state.llmConfig.model = action.payload.llm_model;
      })
      .addCase(connectSnowflake.fulfilled, (state) => {
        state.snowflakeMock.status = 'connected';
      });
  },
});

export const { setLLMProvider, setSnowflakeWarehouse, clearError } = sessionSlice.actions;
export default sessionSlice.reducer;
