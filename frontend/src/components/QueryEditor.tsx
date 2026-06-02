import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { setOriginalSql } from '../store/querySlice';
import { RootState } from '../store';
import { Play, RotateCcw, Sparkles, Wand2, Terminal } from 'lucide-react';
import { useSSE } from '../hooks/useSSE';

export const QueryEditor: React.FC = () => {
  const dispatch = useDispatch();
  const { originalSql, warehouse, abTestEnabled, isOptimizing } = useSelector((state: RootState) => state.query);
  const { currentSession, llmConfig } = useSelector((state: RootState) => state.session);
  const { startStream } = useSSE();
  const [code, setCode] = useState(originalSql);

  useEffect(() => {
    dispatch(setOriginalSql(code));
  }, [code, dispatch]);

  const handleOptimize = () => {
    if (!currentSession?.id || !code.trim()) return;
    startStream(code, currentSession.id, warehouse, abTestEnabled, llmConfig.provider);
  };

  const handleClear = () => {
    setCode('');
  };

  const insertSample = () => {
    const samples = [
      `SELECT * FROM patients p, medical_records mr WHERE p.patient_id = mr.patient_id AND p.registration_date > '2024-01-01'`,
      `SELECT patient_id, (SELECT COUNT(*) FROM prescriptions WHERE patient_id = patients.patient_id) AS rx_count FROM patients WHERE last_name LIKE 'S%'`,
      `SELECT * FROM insurance_claims ic, patients p WHERE ic.patient_id = p.patient_id AND ic.claim_date >= '2024-01-01'`,
      `SELECT * FROM lab_results WHERE test_type = 'BLOOD_GLUCOSE' AND result_value > 140 ORDER BY test_date DESC`,
    ];
    const random = samples[Math.floor(Math.random() * samples.length)];
    setCode(random);
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="flex items-center justify-between px-4 py-3 border-b border-gray-100 bg-gray-50">
        <div className="flex items-center gap-2">
          <Terminal size={16} className="text-gray-500" />
          <span className="text-sm font-medium text-gray-700">SQL Editor</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={insertSample}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-primary-600 bg-primary-50 rounded-lg hover:bg-primary-100 transition-colors"
          >
            <Sparkles size={12} />
            Sample Query
          </button>
          <button
            onClick={handleClear}
            className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <RotateCcw size={14} />
          </button>
        </div>
      </div>

      <div className="relative">
        <textarea
          value={code}
          onChange={(e) => setCode(e.target.value)}
          className="w-full h-64 p-4 font-mono text-sm text-gray-800 bg-white resize-none focus:outline-none"
          placeholder="Paste your Snowflake SQL query here..."
          spellCheck={false}
        />
      </div>

      <div className="flex items-center justify-between px-4 py-3 border-t border-gray-100 bg-gray-50">
        <div className="flex items-center gap-4 text-xs text-gray-500">
          <span>{code.length} chars</span>
          <span>{code.split('\n').length} lines</span>
        </div>
        <button
          onClick={handleOptimize}
          disabled={isOptimizing || !currentSession}
          className="flex items-center gap-2 px-5 py-2.5 bg-primary-600 text-white rounded-lg text-sm font-medium hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-sm"
        >
          {isOptimizing ? (
            <>
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              Optimizing...
            </>
          ) : (
            <>
              <Wand2 size={16} />
              Optimize Query
            </>
          )}
        </button>
      </div>
    </div>
  );
};
