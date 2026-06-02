import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface UIState {
  activePanel: 'query' | 'history' | 'knowledge' | 'settings';
  theme: 'light' | 'dark';
  modals: {
    llmSelector: boolean;
    snowflakeConfig: boolean;
  };
  sidebarOpen: boolean;
}

const initialState: UIState = {
  activePanel: 'query',
  theme: 'light',
  modals: {
    llmSelector: false,
    snowflakeConfig: false,
  },
  sidebarOpen: true,
};

const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    setActivePanel: (state, action: PayloadAction<UIState['activePanel']>) => {
      state.activePanel = action.payload;
    },
    setTheme: (state, action: PayloadAction<'light' | 'dark'>) => {
      state.theme = action.payload;
    },
    toggleModal: (state, action: PayloadAction<{ modal: keyof UIState['modals']; open: boolean }>) => {
      state.modals[action.payload.modal] = action.payload.open;
    },
    toggleSidebar: (state) => {
      state.sidebarOpen = !state.sidebarOpen;
    },
  },
});

export const { setActivePanel, setTheme, toggleModal, toggleSidebar } = uiSlice.actions;
export default uiSlice.reducer;
