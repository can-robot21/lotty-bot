import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import DeviceMonitor from './components/DeviceMonitor';
import LocalDashboard from './components/LocalDashboard';
import FourWKitControlTab from './components/4WKitControlTab';
import FourWKitController from './components/4WKitController';
import AISettings from './components/AISettings';
import AIChat from './components/AIChat';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import './App.css';

// 보호된 라우트 컴포넌트
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" replace />;
};

function App() {
  return (
    <AuthProvider>
      <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
        <div className="App">
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route 
              path="/dashboard" 
              element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/local-dashboard" 
              element={
                <ProtectedRoute>
                  <LocalDashboard />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/monitor/:deviceId" 
              element={
                <ProtectedRoute>
                  <DeviceMonitor />
                </ProtectedRoute>
              } 
            />
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            {/* 4W 키트 컨트롤러 테스트 */}
            <Route path="/4w-kit" element={<FourWKitController />} />
            
            {/* 로컬 컨트롤러 테스트 */}
            <Route path="/local-test" element={<FourWKitControlTab />} />
            
            {/* AI 설정 */}
            <Route 
              path="/ai-settings" 
              element={
                <ProtectedRoute>
                  <AISettings />
                </ProtectedRoute>
              } 
            />
            
            {/* AI 채팅 */}
            <Route 
              path="/ai-chat" 
              element={
                <ProtectedRoute>
                  <AIChat />
                </ProtectedRoute>
              } 
            />
          </Routes>
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App; 