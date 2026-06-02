import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Header } from './components/Header';
import { Sidebar } from './components/Sidebar';
import { QueryPanel } from './components/QueryPanel';
import { HistoryPanel } from './components/HistoryPanel';
import { KnowledgePanel } from './components/KnowledgePanel';
import { SettingsPanel } from './components/SettingsPanel';
import { createSession } from './store/sessionSlice';
import { RootState } from './store';
import { Toaster } from 'react-hot-toast';

export const App: React.FC = () => {
  const dispatch = useDispatch();
  const { activePanel } = useSelector((state: RootState) => state.ui);
  const { currentSession } = useSelector((state: RootState) => state.session);

  useEffect(() => {
    if (!currentSession) {
      dispatch(createSession('claude'));
    }
  }, [dispatch, currentSession]);

  const renderPanel = () => {
    switch (activePanel) {
      case 'query':
        return <QueryPanel />;
      case 'history':
        return <HistoryPanel />;
      case 'knowledge':
        return <KnowledgePanel />;
      case 'settings':
        return <SettingsPanel />;
      default:
        return <QueryPanel />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 p-4 lg:p-6 overflow-y-auto h-[calc(100vh-4rem)]">
          {renderPanel()}
        </main>
      </div>
      <Toaster position="bottom-right" />
    </div>
  );
};
