import { configureStore } from '@reduxjs/toolkit';
import sessionReducer from './sessionSlice';
import queryReducer from './querySlice';
import optimizationReducer from './optimizationSlice';
import uiReducer from './uiSlice';

export const store = configureStore({
  reducer: {
    session: sessionReducer,
    query: queryReducer,
    optimization: optimizationReducer,
    ui: uiReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
