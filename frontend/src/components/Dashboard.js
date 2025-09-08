import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import DeviceList from './DeviceList';
import DeviceStats from './DeviceStats';

const Dashboard = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    total: 0,
    online: 0,
    offline: 0,
    warning: 0,
    maintenance: 0
  });

  // 더미 기기 데이터를 useCallback으로 메모이제이션
  const getDummyDevices = useCallback(() => [
    {
      id: 1,
      name: '로티 #001',
      user: '김철수',
      status: 'online',
      lastAccess: '2024-01-15 14:30:25',
      softwareVersion: 'v2.1.0',
      hardwareVersion: 'v1.5.2',
      battery: 87,
      location: '서울시 강남구'
    },
    {
      id: 2,
      name: '로티 #002',
      user: '이영희',
      status: 'offline',
      lastAccess: '2024-01-15 12:15:10',
      softwareVersion: 'v2.0.8',
      hardwareVersion: 'v1.5.1',
      battery: 23,
      location: '부산시 해운대구'
    },
    {
      id: 3,
      name: '로티 #003',
      user: '박민수',
      status: 'warning',
      lastAccess: '2024-01-15 13:45:30',
      softwareVersion: 'v2.1.0',
      hardwareVersion: 'v1.5.2',
      battery: 45,
      location: '대구시 수성구'
    },
    {
      id: 4,
      name: '로티 #004',
      user: '정수진',
      status: 'maintenance',
      lastAccess: '2024-01-15 10:20:15',
      softwareVersion: 'v2.0.8',
      hardwareVersion: 'v1.5.1',
      battery: 12,
      location: '인천시 연수구'
    },
    {
      id: 5,
      name: '로티 #005',
      user: '최동현',
      status: 'online',
      lastAccess: '2024-01-15 14:25:40',
      softwareVersion: 'v2.1.0',
      hardwareVersion: 'v1.5.2',
      battery: 92,
      location: '광주시 서구'
    }
  ], []);

  useEffect(() => {
    // 실제 API 호출 대신 더미 데이터 사용
    const dummyDevices = getDummyDevices();
    setTimeout(() => {
      setDevices(dummyDevices);
      
      // 통계 계산
      const newStats = {
        total: dummyDevices.length,
        online: dummyDevices.filter(d => d.status === 'online').length,
        offline: dummyDevices.filter(d => d.status === 'offline').length,
        warning: dummyDevices.filter(d => d.status === 'warning').length,
        maintenance: dummyDevices.filter(d => d.status === 'maintenance').length
      };
      
      setStats(newStats);
      setLoading(false);
    }, 1000);
  }, [getDummyDevices]);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleDeviceClick = (deviceId) => {
    navigate(`/monitor/${deviceId}`);
  };

  const handleRefresh = () => {
    setLoading(true);
    // 실제로는 API 호출
    setTimeout(() => {
      setLoading(false);
    }, 1000);
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* 헤더 */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
               로티 기기 관리
              </h1>
              <p className="text-sm text-gray-600">
                관리자: [관리자]
              </p>
            </div>
            <div className="flex items-center space-x-4">
              {/* 4W 키트 컨트롤러 테스트 */}
              <Link
                to="/4w-kit"
                className="bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white px-4 py-2 rounded-md text-sm font-medium transition"
              >
                🚗 4W 키트 콘트롤러
              </Link>

              <button
                onClick={() => navigate('/local-dashboard')}
                className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-md text-sm font-medium transition"
              >
                🎮 로컬 대시보드
              </button>

              {/* AI 설정 */}
              <Link
                to="/ai-settings"
                className="bg-gradient-to-r from-green-500 to-blue-500 hover:from-green-600 hover:to-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium transition"
              >
                🤖 AI 설정
              </Link>

              {/* AI 채팅 */}
              <Link
                to="/ai-chat"
                className="bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-600 hover:to-purple-600 text-white px-4 py-2 rounded-md text-sm font-medium transition"
              >
                💬 AI 채팅
              </Link>
              <button
                onClick={handleRefresh}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium"
              >
                새로고침
              </button>
              <button
                onClick={handleLogout}
                className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md text-sm font-medium"
              >
                로그아웃
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* 메인 콘텐츠 */}
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        {/* 통계 카드 */}
        <DeviceStats stats={stats} />
        
        {/* 기기 목록 */}
        <div className="mt-8">
          <DeviceList 
            devices={devices} 
            onDeviceClick={handleDeviceClick}
          />
        </div>
      </main>
    </div>
  );
};

export default Dashboard; 