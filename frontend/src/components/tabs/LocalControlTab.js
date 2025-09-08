import React from 'react';
import CameraPanel from '../CameraPanel';
import ActionPanel from '../ActionPanel';

const LocalControlTab = ({ 
  connectionType,
  setConnectionType,
  availableDevices,
  selectedDevice,
  connectedDevice,
  scanning,
  scanStatus,
  bluetoothSupported,
  handleScan,
  handleDeviceSelect,
  connectDevice,
  disconnectDevice,
  handleDirection,
  handleSpeedChange,
  handleActionExecute,
  currentSpeed,
  selectedAction,
  setSelectedAction,
  actionParams,
  setActionParams,
  isExecuting,
  // 카메라 관련 props
  cameraStream,
  cameraError,
  isCameraActive,
  cameraDirection,
  setCameraDirection,
  startCamera,
  stopCamera,
  // 분석 관련 props
  analysisEnabled,
  setAnalysisEnabled,
  analysisGrid,
  analysisObjects,
  addLog
}) => {
  return (
    <div className="space-y-6">
      {/* 2열 레이아웃: 왼쪽에 로컬 기기 제어, 오른쪽에 카메라 제어와 모니터 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* 왼쪽: 로컬 기기 제어 */}
        <div className="space-y-6">
          {/* 로컬 기기 연결 섹션 */}
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-2xl font-bold mb-4">로컬 기기 연결</h2>
            <p className="mb-6 text-gray-600">
              블루투스 또는 USB를 통해 로컬 기기에 연결하여 직접 제어할 수 있습니다.
            </p>
            
            {/* 블루투스 지원 상태 표시 */}
            <div className={`mb-4 p-3 border rounded-md ${
              bluetoothSupported ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'
            }`}>
              <div className="flex items-center space-x-2">
                <span className={bluetoothSupported ? 'text-green-600' : 'text-red-600'}>
                  {bluetoothSupported ? '✅' : '⚠️'}
                </span>
                <span className={`text-sm font-medium ${
                  bluetoothSupported ? 'text-green-800' : 'text-red-800'
                }`}>
                  {bluetoothSupported ? '블루투스 API 지원됨' : '블루투스 API 미지원'}
                </span>
              </div>
              <p className={`text-xs mt-1 ${
                bluetoothSupported ? 'text-green-600' : 'text-red-600'
              }`}>
                {bluetoothSupported 
                  ? '블루투스 기기 검색 및 연결이 가능합니다.' 
                  : 'Chrome, Edge, Opera 등 최신 브라우저를 사용해주세요.'
                }
              </p>
            </div>
            
            {/* 연결 타입 선택 및 기기 검색 - 1열로 배치 */}
            <div className="space-y-4">
              <h3 className="text-lg font-medium text-gray-700">연결 방식 선택</h3>
              <div className="flex space-x-4">
                <label className="flex items-center">
                  <input
                    type="radio"
                    name="connectionType"
                    value="bluetooth"
                    checked={connectionType === 'bluetooth'}
                    onChange={(e) => setConnectionType(e.target.value)}
                    className="mr-2"
                  />
                  <span className="text-sm">🔵 블루투스</span>
                </label>
                <label className="flex items-center">
                  <input
                    type="radio"
                    name="connectionType"
                    value="usb"
                    checked={connectionType === 'usb'}
                    onChange={(e) => setConnectionType(e.target.value)}
                    className="mr-2"
                  />
                  <span className="text-sm">🔌 USB</span>
                </label>
              </div>
              
              <button
                onClick={handleScan}
                disabled={scanning}
                className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white py-2 px-4 rounded-md text-sm font-medium transition"
              >
                {scanning ? '🔍 스캔 중...' : '🔍 기기 검색'}
              </button>
              
              {/* 검색 상태 표시 */}
              {scanStatus && (
                <div className="text-xs text-gray-500 text-center">
                  {scanStatus}
                </div>
              )}
            </div>

            {/* 선택된 기기 상단 드롭다운 리스트 */}
            {availableDevices.length > 0 && (
              <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
                <h4 className="text-sm font-medium text-blue-800 mb-2">🔍 검색된 기기 목록</h4>
                <div className="space-y-2">
                  {availableDevices.map((device) => (
                    <div 
                      key={device.id}
                      className={`flex items-center justify-between p-2 rounded cursor-pointer transition ${
                        selectedDevice?.id === device.id 
                          ? 'bg-blue-200 border border-blue-300' 
                          : 'bg-white hover:bg-blue-100 border border-transparent'
                      }`}
                      onClick={() => handleDeviceSelect(device)}
                    >
                      <div className="flex items-center space-x-2">
                        <span className="text-lg">
                          {device.type === 'bluetooth' ? '🔵' : '🔌'}
                        </span>
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {device.name}
                          </div>
                          <div className="text-xs text-gray-500">
                            {device.type === 'bluetooth' ? device.address : device.port}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        {selectedDevice?.id === device.id && (
                          <span className="text-blue-600 text-sm">✓ 선택됨</span>
                        )}
                        {connectedDevice?.id === device.id && (
                          <span className="text-green-600 text-sm">🔗 연결됨</span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 연결/해제 버튼 */}
            <div className="mt-4 flex justify-end space-x-3">
              {!connectedDevice ? (
                <button
                  onClick={connectDevice}
                  disabled={!selectedDevice}
                  className="bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white py-2 px-6 rounded-md text-sm font-medium transition"
                >
                  연결
                </button>
              ) : (
                <button
                  onClick={disconnectDevice}
                  className="bg-red-600 hover:bg-red-700 text-white py-2 px-6 rounded-md text-sm font-medium transition"
                >
                  연결 해제
                </button>
              )}
            </div>

            {/* 연결 상태 표시 */}
            {connectedDevice && (
              <div className="mt-3 p-3 bg-green-50 border border-green-200 rounded-md">
                <div className="flex items-center space-x-2">
                  <span className="text-green-600">●</span>
                  <span className="text-sm font-medium text-green-800">
                    {connectedDevice.name}에 연결되었습니다
                  </span>
                </div>
                <p className="text-xs text-green-600 mt-1">
                  연결 방식: {connectionType === 'bluetooth' ? '블루투스' : 'USB'}
                </p>
              </div>
            )}
          </div>

          {/* 기기 제어 섹션 - 연결된 기기가 있을 때만 표시 */}
          {connectedDevice && (
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-medium text-gray-700 mb-4">기기 제어</h3>
              
              {/* 방향 제어 */}
              <div className="space-y-4">
                <h4 className="text-md font-medium text-gray-700">수동 제어</h4>
                
                {/* 방향 버튼 */}
                <div className="flex flex-col items-center space-y-4">
                  {/* 전진 */}
                  <button
                    onClick={() => handleDirection('forward')}
                    className="w-16 h-16 bg-blue-500 hover:bg-blue-600 text-white rounded-lg flex items-center justify-center text-2xl font-bold transition"
                  >
                    ↑
                  </button>
                  
                  {/* 좌우 및 후진 */}
                  <div className="flex items-center space-x-4">
                    <button
                      onClick={() => handleDirection('left')}
                      className="w-16 h-16 bg-blue-500 hover:bg-blue-600 text-white rounded-lg flex items-center justify-center text-2xl font-bold transition"
                    >
                      ←
                    </button>
                    
                    <button
                      onClick={() => handleDirection('backward')}
                      className="w-16 h-16 bg-blue-500 hover:bg-blue-600 text-white rounded-lg flex items-center justify-center text-2xl font-bold transition"
                    >
                      ↓
                    </button>
                    
                    <button
                      onClick={() => handleDirection('right')}
                      className="w-16 h-16 bg-blue-500 hover:bg-blue-600 text-white rounded-lg flex items-center justify-center text-2xl font-bold transition"
                    >
                      →
                    </button>
                  </div>
                  
                  {/* 정지 */}
                  <button
                    onClick={() => handleDirection('stop')}
                    className="w-16 h-16 bg-red-500 hover:bg-red-600 text-white rounded-lg flex items-center justify-center text-lg font-bold transition"
                  >
                    ■
                  </button>
                </div>

                {/* 추가 제어 버튼들 */}
                <div className="mt-4">
                  <h4 className="text-md font-medium text-gray-700 mb-3">추가 제어</h4>
                  <div className="grid grid-cols-2 gap-3">
                    {/* 제자리 회전 */}
                    <div className="space-y-2">
                      <button
                        onClick={() => handleDirection('rotateLeft')}
                        className="w-full py-2 px-3 bg-purple-500 hover:bg-purple-600 text-white rounded-md text-sm font-medium transition"
                      >
                        🔄 제자리 왼쪽
                      </button>
                      <button
                        onClick={() => handleDirection('rotateRight')}
                        className="w-full py-2 px-3 bg-purple-500 hover:bg-purple-600 text-white rounded-md text-sm font-medium transition"
                      >
                        🔄 제자리 오른쪽
                      </button>
                    </div>
                    
                    {/* 수평 이동 */}
                    <div className="space-y-2">
                      <button
                        onClick={() => handleDirection('strafeLeft')}
                        className="w-full py-2 px-3 bg-orange-500 hover:bg-orange-600 text-white rounded-md text-sm font-medium transition"
                      >
                        ↔️ 수평 왼쪽
                      </button>
                      <button
                        onClick={() => handleDirection('strafeRight')}
                        className="w-full py-2 px-3 bg-orange-500 hover:bg-orange-600 text-white rounded-md text-sm font-medium transition"
                      >
                        ↔️ 수평 오른쪽
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              {/* 속도 제어 */}
              <div className="mt-6">
                <h4 className="text-md font-medium text-gray-700 mb-3">속도 제어</h4>
                <div className="flex items-center space-x-4">
                  <span className="text-sm text-gray-600">속도:</span>
                  <input
                    type="range"
                    min="0"
                    max="5"
                    step="0.5"
                    value={currentSpeed}
                    onChange={handleSpeedChange}
                    className="flex-1"
                  />
                  <span className="text-sm font-medium w-8">{currentSpeed}</span>
                </div>
              </div>
            </div>
          )}

          {/* 액션 패널 */}
          {connectedDevice && (
            <ActionPanel
              selectedAction={selectedAction}
              setSelectedAction={setSelectedAction}
              actionParams={actionParams}
              setActionParams={setActionParams}
              onExecute={handleActionExecute}
              isExecuting={isExecuting}
            />
          )}
        </div>

        {/* 오른쪽: 카메라 제어 및 모니터 */}
        <div className="space-y-6">
          <CameraPanel
            cameraStream={cameraStream}
            cameraError={cameraError}
            isCameraActive={isCameraActive}
            cameraDirection={cameraDirection}
            setCameraDirection={setCameraDirection}
            onStartCamera={startCamera}
            onStopCamera={stopCamera}
            onControl={(action) => {
              switch (action) {
                case 'front':
                  setCameraDirection('front');
                  break;
                case 'back':
                  setCameraDirection('back');
                  break;
                case 'on':
                  startCamera();
                  break;
                case 'off':
                  stopCamera();
                  break;
                default:
                  break;
              }
            }}
            analysisEnabled={analysisEnabled}
            setAnalysisEnabled={setAnalysisEnabled}
            analysisGrid={analysisGrid}
            analysisObjects={analysisObjects}
            addLog={addLog}
          />
        </div>
      </div>
    </div>
  );
};

export default LocalControlTab;
