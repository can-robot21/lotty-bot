# React.js 프론트엔드 연동 가이드

## 📦 필요 패키지 설치

```bash
npm install socket.io-client axios chart.js react-chartjs-2
```

## 🔧 API 서비스 설정

```javascript
// src/services/api.js
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const robotAPI = {
  // 로봇 목록 조회
  getRobots: () => api.get('/robots'),
  
  // 특정 로봇 정보 조회
  getRobot: (robotId) => api.get(`/robots/${robotId}`),
  
  // 로봇 등록
  registerRobot: (robotData) => api.post('/robots/register', robotData),
  
  // 로봇 삭제
  deleteRobot: (robotId) => api.delete(`/robots/${robotId}`),
  
  // 로봇 상태 업데이트
  updateRobotStatus: (robotId, status) => api.post(`/robots/${robotId}/status`, status),
  
  // 로봇 명령 전송
  sendCommand: (robotId, command, parameters = {}) => 
    api.post(`/robots/${robotId}/commands`, { command, parameters }),
  
  // 명령 이력 조회
  getCommandHistory: (robotId) => api.get(`/robots/${robotId}/commands/history`),
  
  // 대시보드 통계
  getDashboardStats: () => api.get('/dashboard/stats'),
  
  // 시스템 상태
  getSystemStatus: () => api.get('/system/status'),
};

export default api;
```

## 🔌 WebSocket 훅

```javascript
// src/hooks/useSocket.js
import { useEffect, useRef, useState } from 'react';
import io from 'socket.io-client';

const SOCKET_URL = process.env.REACT_APP_SOCKET_URL || 'http://localhost:5000';

export const useSocket = () => {
  const socketRef = useRef(null);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    // WebSocket 연결
    socketRef.current = io(SOCKET_URL);
    
    socketRef.current.on('connect', () => {
      console.log('서버에 연결됨');
      setConnected(true);
    });
    
    socketRef.current.on('disconnect', () => {
      console.log('서버 연결 끊김');
      setConnected(false);
    });

    return () => {
      if (socketRef.current) {
        socketRef.current.disconnect();
      }
    };
  }, []);

  const joinRobotRoom = (robotId) => {
    if (socketRef.current) {
      socketRef.current.emit('join_robot_room', { robot_id: robotId });
    }
  };

  const leaveRobotRoom = (robotId) => {
    if (socketRef.current) {
      socketRef.current.emit('leave_robot_room', { robot_id: robotId });
    }
  };

  const onRobotStatusUpdate = (callback) => {
    if (socketRef.current) {
      socketRef.current.on('robot_status_update', callback);
    }
  };

  const onRobotCommand = (callback) => {
    if (socketRef.current) {
      socketRef.current.on('robot_command', callback);
    }
  };

  const onObjectDetection = (callback) => {
    if (socketRef.current) {
      socketRef.current.on('object_detection_update', callback);
    }
  };

  return {
    socket: socketRef.current,
    connected,
    joinRobotRoom,
    leaveRobotRoom,
    onRobotStatusUpdate,
    onRobotCommand,
    onObjectDetection,
  };
};
```

## 🤖 로봇 데이터 훅

```javascript
// src/hooks/useRobots.js
import { useState, useEffect, useCallback } from 'react';
import { robotAPI } from '../services/api';
import { useSocket } from './useSocket';

export const useRobots = () => {
  const [robots, setRobots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { onRobotStatusUpdate, connected } = useSocket();

  // 로봇 목록 로드
  const loadRobots = useCallback(async () => {
    try {
      setLoading(true);
      const response = await robotAPI.getRobots();
      if (response.data.success) {
        setRobots(response.data.data);
        setError(null);
      } else {
        setError(response.data.error);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  // 로봇 명령 전송
  const sendCommand = useCallback(async (robotId, command, parameters = {}) => {
    try {
      const response = await robotAPI.sendCommand(robotId, command, parameters);
      return response.data;
    } catch (err) {
      throw new Error(err.response?.data?.error || err.message);
    }
  }, []);

  // 로봇 등록
  const registerRobot = useCallback(async (robotData) => {
    try {
      const response = await robotAPI.registerRobot(robotData);
      if (response.data.success) {
        await loadRobots(); // 목록 새로고침
        return response.data;
      } else {
        throw new Error(response.data.error);
      }
    } catch (err) {
      throw new Error(err.response?.data?.error || err.message);
    }
  }, [loadRobots]);

  // WebSocket 실시간 업데이트 수신
  useEffect(() => {
    if (connected) {
      onRobotStatusUpdate((data) => {
        setRobots(prev => 
          prev.map(robot => 
            robot.robot_id === data.robot_id 
              ? { ...robot, ...data.status }
              : robot
          )
        );
      });
    }
  }, [connected, onRobotStatusUpdate]);

  // 초기 데이터 로드
  useEffect(() => {
    loadRobots();
  }, [loadRobots]);

  return {
    robots,
    loading,
    error,
    loadRobots,
    sendCommand,
    registerRobot,
  };
};
```

## 📊 대시보드 컴포넌트

```javascript
// src/components/Dashboard.jsx
import React, { useState, useEffect } from 'react';
import { useRobots } from '../hooks/useRobots';
import { useSocket } from '../hooks/useSocket';
import RobotCard from './RobotCard';
import ControlPanel from './ControlPanel';
import StatsChart from './StatsChart';

const Dashboard = () => {
  const { robots, loading, error, sendCommand } = useRobots();
  const { connected } = useSocket();
  const [selectedRobot, setSelectedRobot] = useState(null);

  if (loading) return <div className="loading">로딩 중...</div>;
  if (error) return <div className="error">오류: {error}</div>;

  return (
    <div className="dashboard">
      {/* 연결 상태 */}
      <div className={`connection-status ${connected ? 'connected' : 'disconnected'}`}>
        {connected ? '🟢 연결됨' : '🔴 연결 끊김'}
      </div>

      {/* 헤더 */}
      <header className="dashboard-header">
        <h1>🤖 Twinkle Bot Dashboard</h1>
        <p>4W 로봇 모니터링 및 제어 시스템</p>
      </header>

      {/* 로봇 목록 */}
      <section className="robots-section">
        <h2>로봇 상태</h2>
        <div className="robots-grid">
          {robots.map(robot => (
            <RobotCard
              key={robot.robot_id}
              robot={robot}
              onSelect={() => setSelectedRobot(robot)}
              selected={selectedRobot?.robot_id === robot.robot_id}
            />
          ))}
        </div>
      </section>

      {/* 제어 패널 */}
      {selectedRobot && (
        <section className="control-section">
          <ControlPanel
            robot={selectedRobot}
            onCommand={(command, params) => 
              sendCommand(selectedRobot.robot_id, command, params)
            }
          />
        </section>
      )}

      {/* 통계 차트 */}
      <section className="stats-section">
        <StatsChart robots={robots} />
      </section>
    </div>
  );
};

export default Dashboard;
```

## 🎮 제어 패널 컴포넌트

```javascript
// src/components/ControlPanel.jsx
import React, { useState } from 'react';

const ControlPanel = ({ robot, onCommand }) => {
  const [speed, setSpeed] = useState(50);
  const [angle, setAngle] = useState(90);
  const [distance, setDistance] = useState(100);

  const handleCommand = async (command, params = {}) => {
    try {
      await onCommand(command, params);
      console.log(`명령 전송 성공: ${command}`);
    } catch (error) {
      console.error(`명령 전송 실패: ${error.message}`);
      alert(`명령 전송 실패: ${error.message}`);
    }
  };

  return (
    <div className="control-panel">
      <h3>🎮 {robot.name} 제어</h3>
      
      {/* 설정 */}
      <div className="control-settings">
        <label>
          속도: <input 
            type="range" 
            min="10" 
            max="100" 
            value={speed} 
            onChange={(e) => setSpeed(Number(e.target.value))} 
          />
          {speed}
        </label>
        
        <label>
          거리: <input 
            type="number" 
            min="10" 
            max="1000" 
            value={distance} 
            onChange={(e) => setDistance(Number(e.target.value))} 
          />
          cm
        </label>
        
        <label>
          서보 각도: <input 
            type="range" 
            min="0" 
            max="180" 
            value={angle} 
            onChange={(e) => setAngle(Number(e.target.value))} 
          />
          {angle}°
        </label>
      </div>

      {/* 제어 버튼 */}
      <div className="control-buttons">
        <button 
          className="btn btn-success"
          onClick={() => handleCommand('move_forward', { speed, distance })}
        >
          ⬆️ 전진
        </button>
        
        <button 
          className="btn btn-success"
          onClick={() => handleCommand('move_backward', { speed, distance })}
        >
          ⬇️ 후진
        </button>
        
        <button 
          className="btn btn-warning"
          onClick={() => handleCommand('turn_left', { angle: 90, speed: speed / 2 })}
        >
          ⬅️ 좌회전
        </button>
        
        <button 
          className="btn btn-warning"
          onClick={() => handleCommand('turn_right', { angle: 90, speed: speed / 2 })}
        >
          ➡️ 우회전
        </button>
        
        <button 
          className="btn btn-secondary"
          onClick={() => handleCommand('set_servo', { angle })}
        >
          🔄 서보 설정
        </button>
        
        <button 
          className="btn btn-danger"
          onClick={() => handleCommand('stop')}
        >
          ⏹️ 정지
        </button>
        
        <button 
          className="btn btn-danger"
          onClick={() => handleCommand('emergency_stop')}
        >
          🚨 긴급정지
        </button>
      </div>
    </div>
  );
};

export default ControlPanel;
```

## 🏠 App.js 설정

```javascript
// src/App.js
import React from 'react';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  return (
    <div className="App">
      <Dashboard />
    </div>
  );
}

export default App;
```

## 🎨 CSS 스타일

```css
/* src/App.css */
.dashboard {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

.connection-status {
  position: fixed;
  top: 20px;
  right: 20px;
  padding: 10px 15px;
  border-radius: 25px;
  color: white;
  font-weight: bold;
  z-index: 1000;
}

.connection-status.connected {
  background: #4CAF50;
}

.connection-status.disconnected {
  background: #f44336;
}

.dashboard-header {
  text-align: center;
  margin-bottom: 30px;
}

.robots-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.control-panel {
  background: white;
  border-radius: 15px;
  padding: 20px;
  margin-bottom: 30px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.control-buttons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 10px;
  margin-top: 15px;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: bold;
  transition: all 0.3s ease;
}

.btn-success { background: #28a745; color: white; }
.btn-warning { background: #ffc107; color: black; }
.btn-danger { background: #dc3545; color: white; }
.btn-secondary { background: #6c757d; color: white; }

.btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
}
```

## 🚀 사용 방법

1. **백엔드 서버 실행**
```bash
cd backend
python app.py
```

2. **React 앱 실행**
```bash
cd frontend
npm start
```

3. **브라우저에서 접속**: `http://localhost:3000`

이제 React.js 프론트엔드에서 백엔드 API와 WebSocket을 통해 실시간으로 로봇을 모니터링하고 제어할 수 있습니다!
