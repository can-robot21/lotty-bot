import React from 'react';

const DashboardTab = ({ 
  devices, 
  stats, 
  connectionType, 
  availableDevices, 
  selectedDevice, 
  connectedDevice, 
  scanning, 
  isExecuting, 
  currentSpeed, 
  selectedAction, 
  actionParams, 
  handleScan, 
  handleDeviceSelect, 
  connectDevice, 
  disconnectDevice, 
  handleDirection, 
  handleSpeedChange, 
  handleActionExecute,
  scanStatus 
}) => {
  return (
    <div className="space-y-6">
      {/* 대시보드 개요 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <span className="text-2xl">📊</span>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">총 기기</p>
              <p className="text-2xl font-bold text-gray-900">{stats.total}</p>
            </div>
          </div>
        </div>
        
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <span className="text-2xl">🟢</span>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">온라인</p>
              <p className="text-2xl font-bold text-gray-900">{stats.online}</p>
            </div>
          </div>
        </div>
        
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center">
            <div className="p-2 bg-red-100 rounded-lg">
              <span className="text-2xl">🔴</span>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">오프라인</p>
              <p className="text-2xl font-bold text-gray-900">{stats.offline}</p>
            </div>
          </div>
        </div>
        
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <span className="text-2xl">⚠️</span>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">경고</p>
              <p className="text-2xl font-bold text-gray-900">{stats.warning}</p>
            </div>
          </div>
        </div>
      </div>

      {/* 빠른 연결 및 제어 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-xl font-bold mb-4">빠른 연결</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* 연결 상태 */}
          <div>
            <h3 className="text-lg font-medium text-gray-700 mb-3">연결 상태</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">연결 방식:</span>
                <span className="text-sm font-medium">
                  {connectionType === 'bluetooth' ? '🔵 블루투스' : '🔌 USB'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">연결된 기기:</span>
                <span className="text-sm font-medium">
                  {connectedDevice ? connectedDevice.name : '없음'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">스캔 상태:</span>
                <span className="text-sm font-medium">
                  {scanning ? '🔍 스캔 중...' : '대기 중'}
                </span>
              </div>
            </div>
          </div>

          {/* 빠른 제어 */}
          <div>
            <h3 className="text-lg font-medium text-gray-700 mb-3">빠른 제어</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">현재 속도:</span>
                <input
                  type="range"
                  min="0"
                  max="5"
                  step="0.5"
                  value={currentSpeed}
                  onChange={handleSpeedChange}
                  className="w-24"
                />
                <span className="text-sm font-medium w-8">{currentSpeed}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">선택된 동작:</span>
                <span className="text-sm font-medium">
                  {selectedAction || '없음'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 기기 목록 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-xl font-bold mb-4">연결된 기기 목록</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  기기명
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  상태
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  연결 방식
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  마지막 업데이트
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {devices.map((device) => (
                <tr key={device.id}>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className="flex-shrink-0 h-10 w-10">
                        <div className="h-10 w-10 rounded-full bg-gray-300 flex items-center justify-center">
                          <span className="text-sm font-medium text-gray-700">
                            {device.name.charAt(0)}
                          </span>
                        </div>
                      </div>
                      <div className="ml-4">
                        <div className="text-sm font-medium text-gray-900">
                          {device.name}
                        </div>
                        <div className="text-sm text-gray-500">
                          {device.id}
                        </div>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      device.status === 'online' 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {device.status === 'online' ? '온라인' : '오프라인'}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {device.connectionType === 'bluetooth' ? '🔵 블루투스' : '🔌 USB'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {device.lastUpdate || '알 수 없음'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default DashboardTab;
