import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { connectSnowflake, setSnowflakeWarehouse } from '../store/sessionSlice';
import { RootState } from '../store';
import { Database, Wifi, WifiOff, ChevronDown, Settings } from 'lucide-react';

const WAREHOUSES = ['XSMALL', 'SMALL', 'MEDIUM', 'LARGE', 'XLARGE'];

export const SnowflakeConnector: React.FC = () => {
  const dispatch = useDispatch();
  const { snowflakeMock } = useSelector((state: RootState) => state.session);
  const [showConfig, setShowConfig] = useState(false);

  const handleConnect = () => {
    dispatch(connectSnowflake({
      warehouse: snowflakeMock.warehouse,
      database: snowflakeMock.database,
      schema: snowflakeMock.schema,
    }));
  };

  return (
    <div className="relative">
      <button
        onClick={() => setShowConfig(!showConfig)}
        className="flex items-center gap-2 px-3 py-2 rounded-lg border border-gray-200 bg-white hover:bg-gray-50 transition-colors"
      >
        <Database size={16} className="text-primary-600" />
        <div className="flex items-center gap-1.5">
          {snowflakeMock.status === 'connected' ? (
            <Wifi size={14} className="text-success-500" />
          ) : (
            <WifiOff size={14} className="text-gray-400" />
          )}
          <span className="text-sm font-medium text-gray-700">
            {snowflakeMock.status === 'connected' ? 'Demo' : 'Offline'}
          </span>
        </div>
        <ChevronDown size={14} className="text-gray-400" />
      </button>

      {showConfig && (
        <div className="absolute right-0 mt-2 w-72 bg-white rounded-xl shadow-lg border border-gray-200 p-4 z-50">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-800">Snowflake Config</h3>
            <span className="text-xs bg-yellow-100 text-yellow-700 px-2 py-0.5 rounded-full">Mock Mode</span>
          </div>

          <div className="space-y-3">
            <div>
              <label className="text-xs font-medium text-gray-500 mb-1 block">Warehouse</label>
              <select
                value={snowflakeMock.warehouse}
                onChange={(e) => dispatch(setSnowflakeWarehouse(e.target.value))}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                {WAREHOUSES.map((w) => (
                  <option key={w} value={w}>{w}</option>
                ))}
              </select>
            </div>

            <div className="text-xs text-gray-500 bg-gray-50 p-2 rounded-lg">
              <p>Database: <span className="font-medium">{snowflakeMock.database}</span></p>
              <p>Schema: <span className="font-medium">{snowflakeMock.schema}</span></p>
            </div>

            <button
              onClick={handleConnect}
              className="w-full py-2 bg-primary-600 text-white rounded-lg text-sm font-medium hover:bg-primary-700 transition-colors"
            >
              {snowflakeMock.status === 'connected' ? 'Reconnect' : 'Connect to Demo'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
