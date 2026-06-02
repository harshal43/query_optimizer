import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface QueryState {
  originalSql: string;
  isOptimizing: boolean;
  optimizationId: string | null;
  error: string | null;
  warehouse: string;
  abTestEnabled: boolean;
}

const initialState: QueryState = {
  originalSql: `SELECT * FROM patients p, medical_records mr WHERE p.patient_id = mr.patient_id AND p.registration_date > '2024-01-01'`,
  isOptimizing: false,
  optimizationId: null,
  error: null,
  warehouse: 'SMALL',
  abTestEnabled: false,
};

const querySlice = createSlice({
  name: 'query',
  initialState,
  reducers: {
    setOriginalSql: (state, action: PayloadAction<string>) => {
      state.originalSql = action.payload;
    },
    setIsOptimizing: (state, action: PayloadAction<boolean>) => {
      state.isOptimizing = action.payload;
    },
    setOptimizationId: (state, action: PayloadAction<string | null>) => {
      state.optimizationId = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    setWarehouse: (state, action: PayloadAction<string>) => {
      state.warehouse = action.payload;
    },
    setAbTestEnabled: (state, action: PayloadAction<boolean>) => {
      state.abTestEnabled = action.payload;
    },
    resetQuery: (state) => {
      state.isOptimizing = false;
      state.optimizationId = null;
      state.error = null;
    },
  },
});

export const {
  setOriginalSql,
  setIsOptimizing,
  setOptimizationId,
  setError,
  setWarehouse,
  setAbTestEnabled,
  resetQuery,
} = querySlice.actions;
export default querySlice.reducer;
