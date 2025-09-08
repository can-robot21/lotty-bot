import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const DeviceMonitor = () => {
  const { deviceId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [device, setDevice] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  // 더미 기기 데이터
  const dummyDeviceData = {
    1: {
      id: 1,
      name: 'Twinkle Bot #001',
      user: '김철수',
      status: 'online',
      lastAccess: '2024-01-15 14:30:25',
      softwareVersion: 'v2.1.0',
      hardwareVersion: 'v1.5.2',
      battery: 87,
      location: '서울시 강남구',
      temperature: 24.5,
      humidity: 45,
      wifiSignal: -45,
      bluetoothStatus: 'connected',
      stm32Status: 'normal',
      apiStatus: 'connected'
    },
    2: {
      id: 2,
      name: 'Twinkle Bot #002',
      user: '이영희',
      status: 'offline',
      lastAccess: '2024-01-15 12:15:10',
      softwareVersion: 'v2.0.8',
      hardwareVersion: 'v1.5.1',
      battery: 23,
      location: '부산시 해운대구',
      temperature: 26.2,
      humidity: 52,
      wifiSignal: -65,
      bluetoothStatus: 'disconnected',
      stm32Status: 'error',
      apiStatus: 'disconnected'
    }
  };

  useEffect(() => {
    // 실제 API 호출 대신 더미 데이터 사용
    setTimeout(() => {
      const deviceData = dummyDeviceData[deviceId];
      if (deviceData) {
        setDevice(deviceData);
      }
      setLoading(false);
    }, 1000);
  }, [deviceId]);

  const handleBack = () => {
    navigate('/dashboard');
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'online':
      case 'connected':
      case 'normal':
        return 'text-green-600';
      case 'offline':
      case 'disconnected':
      case 'error':
        return 'text-red-600';
      case 'warning':
        return 'text-yellow-600';
      default:
        return 'text-gray-600';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'online':
      case 'connected':
      case 'normal':
        return '🟢';
      case 'offline':
      case 'disconnected':
      case 'error':
        return '🔴';
      case 'warning':
        return '⚠️';
      default:
        return '⚪';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="spinner"></div>
      </div>
    );
  }

  if (!device) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">기기를 찾을 수 없습니다</h2>
          <button
            onClick={handleBack}
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md"
          >
            대시보드로 돌아가기
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* 헤더 */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center space-x-4">
              <button
                onClick={handleBack}
                className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-md text-sm font-medium"
              >
                ← 뒤로가기
              </button>
              <div>
                <h1 className="text-3xl font-bold text-gray-900">
                  {device.name} 모니터링
                </h1>
                <p className="text-sm text-gray-600">
                  사용자: {device.user} | 위치: {device.location}
                </p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(device.status)}`}>
                <span className="mr-1">{getStatusIcon(device.status)}</span>
                {device.status === 'online' ? '온라인' : '오프라인'}
              </span>
            </div>
          </div>
        </div>
      </header>

      {/* 탭 네비게이션 */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <nav className="flex space-x-8">
            {[
              { id: 'overview', name: '개요', icon: '📊' },
              { id: 'status', name: '상태', icon: '🔍' },
              { id: 'control', name: '제어', icon: '🎮' },
              { id: 'logs', name: '로그', icon: '📝' }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <span className="mr-2">{tab.icon}</span>
                {tab.name}
              </button>
            ))}
          </nav>
        </div>
      </div>

      {/* 메인 콘텐츠 */}
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        {activeTab === 'overview' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* 기본 정보 */}
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">기본 정보</h3>
              <dl className="grid grid-cols-1 gap-x-4 gap-y-6 sm:grid-cols-2">
                <div>
                  <dt className="text-sm font-medium text-gray-500">기기명</dt>
                  <dd className="mt-1 text-sm text-gray-900">{device.name}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">사용자</dt>
                  <dd className="mt-1 text-sm text-gray-900">{device.user}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">위치</dt>
                  <dd className="mt-1 text-sm text-gray-900">{device.location}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">최근 접속</dt>
                  <dd className="mt-1 text-sm text-gray-900">{device.lastAccess}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">소프트웨어 버전</dt>
                  <dd className="mt-1 text-sm text-gray-900">{device.softwareVersion}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">하드웨어 버전</dt>
                  <dd className="mt-1 text-sm text-gray-900">{device.hardwareVersion}</dd>
                </div>
              </dl>
            </div>

            {/* 실시간 상태 */}
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">실시간 상태</h3>
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-gray-500">배터리</span>
                  <span className={`text-sm font-medium ${getStatusColor(device.battery > 20 ? 'online' : 'offline')}`}>
                    {device.battery}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className={`h-2 rounded-full ${device.battery > 60 ? 'bg-green-600' : device.battery > 20 ? 'bg-yellow-600' : 'bg-red-600'}`}
                    style={{ width: `${device.battery}%` }}
                  ></div>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-gray-500">온도</span>
                  <span className="text-sm font-medium text-gray-900">{device.temperature}°C</span>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-gray-500">습도</span>
                  <span className="text-sm font-medium text-gray-900">{device.humidity}%</span>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-gray-500">WiFi 신호</span>
                  <span className="text-sm font-medium text-gray-900">{device.wifiSignal} dBm</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'status' && (
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">시스템 상태</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="border rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-500">WiFi</span>
                  <span className={`text-sm font-medium ${getStatusColor(device.wifiSignal > -60 ? 'online' : 'offline')}`}>
                    {getStatusIcon(device.wifiSignal > -60 ? 'online' : 'offline')}
                  </span>
                </div>
                <p className="text-xs text-gray-500 mt-1">신호 강도: {device.wifiSignal} dBm</p>
              </div>
              
              <div className="border rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-500">Bluetooth</span>
                  <span className={`text-sm font-medium ${getStatusColor(device.bluetoothStatus)}`}>
                    {getStatusIcon(device.bluetoothStatus)}
                  </span>
                </div>
                <p className="text-xs text-gray-500 mt-1">상태: {device.bluetoothStatus}</p>
              </div>
              
              <div className="border rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-500">STM32</span>
                  <span className={`text-sm font-medium ${getStatusColor(device.stm32Status)}`}>
                    {getStatusIcon(device.stm32Status)}
                  </span>
                </div>
                <p className="text-xs text-gray-500 mt-1">상태: {device.stm32Status}</p>
              </div>
              
              <div className="border rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-500">API</span>
                  <span className={`text-sm font-medium ${getStatusColor(device.apiStatus)}`}>
                    {getStatusIcon(device.apiStatus)}
                  </span>
                </div>
                <p className="text-xs text-gray-500 mt-1">상태: {device.apiStatus}</p>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'control' && (
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">원격 제어</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                🔄 재시작
              </button>
              <button className="bg-yellow-600 hover:bg-yellow-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                ⏸️ 일시정지
              </button>
              <button className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                ▶️ 시작
              </button>
              <button className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                🔧 점검모드
              </button>
              <button className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                🛑 긴급정지
              </button>
              <button className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                📊 상태확인
              </button>
            </div>
          </div>
        )}

        {activeTab === 'logs' && (
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">시스템 로그</h3>
            <div className="bg-gray-900 text-green-400 p-4 rounded-lg h-64 overflow-y-auto font-mono text-sm">
              <div>[2024-01-15 14:30:25] 시스템 시작됨</div>
              <div>[2024-01-15 14:30:26] WiFi 연결 확인</div>
              <div>[2024-01-15 14:30:27] Bluetooth 연결 확인</div>
              <div>[2024-01-15 14:30:28] STM32 통신 확인</div>
              <div>[2024-01-15 14:30:29] API 서버 연결 확인</div>
              <div>[2024-01-15 14:30:30] 모든 시스템 정상 작동</div>
              <div>[2024-01-15 14:35:15] 사용자 로그인: {device.user}</div>
              <div>[2024-01-15 14:40:22] 영어 학습 세션 시작</div>
              <div>[2024-01-15 14:45:30] 카메라 피드 활성화</div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default DeviceMonitor; 