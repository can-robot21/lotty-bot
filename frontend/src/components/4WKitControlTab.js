// src/components/4WKitControlTab.js
// 4W 키트 제어 전용 탭 컴포넌트
// 로컬 제어, 지도/경로 표시, 로그창, 연결 상태 점검 포함

import React, { useState, useEffect, useRef } from 'react';
import CameraPanel from './CameraPanel';
import GridMapCanvas from './GridMapCanvas';
import ImuPanel from './ImuPanel';

const FourWKitControlTab = () => {
  // 기본 상태
  const [activeTab, setActiveTab] = useState('control');
  const [connected, setConnected] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [deviceName, setDeviceName] = useState('');
  const [batteryLevel, setBatteryLevel] = useState(100);
  const [connectionQuality, setConnectionQuality] = useState(0);
  const [availableDevices, setAvailableDevices] = useState([]);
  const [isRealData, setIsRealData] = useState(false);
  const [bluetoothSupported, setBluetoothSupported] = useState(false);
  const [usbSupported, setUsbSupported] = useState(false);
  const [connectionType, setConnectionType] = useState('bluetooth');
  
  // 4W 키트 제어 상태
  const [currentSpeed, setCurrentSpeed] = useState(2.0);
  const [motorStatus, setMotorStatus] = useState({
    frontLeft: { speed: 0, direction: 'stop' },
    frontRight: { speed: 0, direction: 'stop' },
    rearLeft: { speed: 0, direction: 'stop' },
    rearRight: { speed: 0, direction: 'stop' }
  });
  
  // 카메라 상태
  const [cameraActive, setCameraActive] = useState(false);
  const [analysisEnabled, setAnalysisEnabled] = useState(true);
  const [trackingEnabled, setTrackingEnabled] = useState(false);
  const [trackingMode, setTrackingMode] = useState('person');
  
  // 분석 데이터
  const [analysisGrid, setAnalysisGrid] = useState([]);
  const [analysisObjects, setAnalysisObjects] = useState([]);
  
  // IMU 데이터
  const [imu, setImu] = useState({
    yaw: 0, pitch: 0, roll: 0,
    acceleration: { x: 0, y: 0, z: 0 },
    gyroscope: { x: 0, y: 0, z: 0 }
  });
  
  // 로그 시스템
  const [logs, setLogs] = useState([]);
  const [logLevel, setLogLevel] = useState('all');
  const logEndRef = useRef(null);
  
  // 샘플 경로
  const samplePath = [
    { x: 0, y: 0, type: 'start' },
    { x: 2, y: 0, type: 'waypoint' },
    { x: 4, y: 2, type: 'waypoint' },
    { x: 6, y: 4, type: 'waypoint' },
    { x: 8, y: 6, type: 'end' }
  ];

  // 초기화
  useEffect(() => {
    // 블루투스 지원 확인
    setBluetoothSupported('bluetooth' in navigator);
    
    // USB 지원 확인
    setUsbSupported('usb' in navigator);
    
    if (bluetoothSupported) {
      addLog('success', '블루투스 API 지원됨');
    } else {
      addLog('warning', '블루투스 API 미지원');
    }
    
    if (usbSupported) {
      addLog('success', 'USB API 지원됨');
    } else {
      addLog('warning', 'USB API 미지원');
    }
    
    addLog('info', '4W 키트 컨트롤 탭 초기화됨');
    
    // 더미 데이터로 시작
    generateSampleData();
    startImuSimulation();
  }, [bluetoothSupported, usbSupported]);

  // 로그 자동 스크롤
  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  // 샘플 데이터 생성
  const generateSampleData = () => {
    const grid = Array(15).fill(null).map(() => 
      Array(15).fill(null).map(() => Math.random() > 0.85 ? 'obstacle' : 'empty')
    );
    setAnalysisGrid(grid);
    
    const objects = [
      { id: 1, type: 'person', x: 3, y: 3, confidence: 0.95 },
      { id: 2, type: 'obstacle', x: 6, y: 2, confidence: 0.87 }
    ];
    setAnalysisObjects(objects);
  };

  // IMU 시뮬레이션
  const startImuSimulation = () => {
    setInterval(() => {
      setImu(prev => ({
        yaw: (prev.yaw + 0.5) % 360,
        pitch: Math.max(-90, Math.min(90, prev.pitch + (Math.random() - 0.5) * 0.5)),
        roll: Math.max(-90, Math.min(90, prev.roll + (Math.random() - 0.5) * 0.5)),
        acceleration: {
          x: prev.acceleration.x + (Math.random() - 0.5) * 0.1,
          y: prev.acceleration.y + (Math.random() - 0.5) * 0.1,
          z: prev.acceleration.z + (Math.random() - 0.5) * 0.1
        },
        gyroscope: {
          x: prev.gyroscope.x + (Math.random() - 0.5) * 0.1,
          y: prev.gyroscope.y + (Math.random() - 0.5) * 0.1,
          z: prev.gyroscope.z + (Math.random() - 0.5) * 0.1
        }
      }));
    }, 100);
  };

  // 로그 추가
  const addLog = (level, message, data = null) => {
    const timestamp = new Date().toLocaleTimeString();
    const logEntry = { 
      id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`, 
      timestamp, 
      level, 
      message, 
      data 
    };
    setLogs(prev => [...prev, logEntry]);
    
    // 콘솔 출력
    const colors = {
      error: '🔴', warning: '🟡', success: '🟢', info: '🔵'
    };
    console.log(`${colors[level]} [${timestamp}] ${message}`, data || '');
  };

  // 실제 기기 연결 테스트 함수들
  const handleScanBluetooth = async () => {
    if (!navigator.bluetooth) {
      addLog('error', '이 브라우저는 블루투스 API를 지원하지 않습니다');
      return;
    }

    setScanning(true);
    setConnectionType('bluetooth');
    addLog('info', 'HC-06 블루투스 기기 검색 중...');
    
    try {
      const device = await navigator.bluetooth.requestDevice({
        acceptAllDevices: false,
        filters: [
          { namePrefix: 'HC-06' },
          { namePrefix: '4W' },
          { namePrefix: 'STM32' },
          { namePrefix: 'CH340' }
        ],
        optionalServices: ['generic_access', 'generic_attribute', 'device_information']
      });

      addLog('success', `블루투스 기기 발견: ${device.name}`, { 
        id: device.id, 
        name: device.name,
        uuids: device.uuids 
      });

      // 발견된 기기 저장
      setDeviceName(device.name);
      setAvailableDevices(prev => [...prev, {
        id: device.id,
        name: device.name,
        device: device,
        type: 'bluetooth'
      }]);

    } catch (error) {
      if (error.name === 'NotFoundError') {
        addLog('warning', '사용자가 기기 선택을 취소했습니다');
      } else {
        addLog('error', `블루투스 검색 오류: ${error.message}`, error);
      }
    } finally {
      setScanning(false);
    }
  };

  // USB 기기 검색
  const handleScanUSB = async () => {
    if (!navigator.usb) {
      addLog('error', '이 브라우저는 USB API를 지원하지 않습니다');
      return;
    }

    setScanning(true);
    setConnectionType('usb');
    addLog('info', 'USB 기기 검색 중...');
    
    try {
      const devices = await navigator.usb.getDevices();
      
      // STM32F103RCT6 CH340 관련 USB 기기 필터링
      const stm32Devices = devices.filter(device => 
        device.vendorId === 0x1a86 || // CH340 vendor ID
        device.vendorId === 0x0483 || // STM32 vendor ID
        device.productId === 0x7523 || // CH340 product ID
        device.productName?.includes('STM32') ||
        device.productName?.includes('CH340') ||
        device.productName?.includes('4W')
      );

      if (stm32Devices.length > 0) {
        stm32Devices.forEach(device => {
          addLog('success', `USB 기기 발견: ${device.productName || 'Unknown'}`, {
            vendorId: device.vendorId,
            productId: device.productId,
            productName: device.productName
          });

          setAvailableDevices(prev => [...prev, {
            id: device.deviceId,
            name: device.productName || `USB-${device.vendorId}:${device.productId}`,
            device: device,
            type: 'usb'
          }]);
        });
      } else {
        addLog('warning', 'STM32F103RCT6 CH340 관련 USB 기기를 찾을 수 없습니다');
      }

    } catch (error) {
      addLog('error', `USB 검색 오류: ${error.message}`, error);
    } finally {
      setScanning(false);
    }
  };

  // 통합 검색 함수
  const handleScan = () => {
    if (connectionType === 'bluetooth') {
      handleScanBluetooth();
    } else {
      handleScanUSB();
    }
  };

  // 기기 연결 (블루투스/USB)
  const handleConnect = async () => {
    if (!deviceName || !availableDevices.length) {
      addLog('warning', '먼저 기기를 검색해주세요');
      return;
    }

    setScanning(true);
    addLog('info', `${deviceName}에 ${connectionType.toUpperCase()} 연결 시도 중...`);
    
    try {
      const selectedDevice = availableDevices.find(d => d.name === deviceName);
      if (!selectedDevice) {
        throw new Error('선택된 기기를 찾을 수 없습니다');
      }

      if (selectedDevice.type === 'bluetooth') {
        // 블루투스 연결
        const server = await selectedDevice.device.gatt.connect();
        addLog('success', 'GATT 서버에 연결됨', server);
      } else if (selectedDevice.type === 'usb') {
        // USB 연결
        await selectedDevice.device.open();
        addLog('success', 'USB 기기에 연결됨', selectedDevice.device);
      }
      
      // 연결 성공
      setConnected(true);
      setConnectionQuality(95);
      setBatteryLevel(85);
      
      // 실제 데이터 수신 시작
      startRealDataCollection();
      
      addLog('success', `${deviceName}에 ${connectionType.toUpperCase()} 연결되었습니다`, { 
        device: deviceName, 
        type: connectionType
      });
      
    } catch (error) {
      addLog('error', `${connectionType.toUpperCase()} 연결 실패: ${error.message}`, error);
    } finally {
      setScanning(false);
    }
  };

  // 연결 해제
  const handleDisconnect = () => {
    // USB 기기 연결 해제
    const selectedDevice = availableDevices.find(d => d.name === deviceName);
    if (selectedDevice && selectedDevice.type === 'usb') {
      try {
        selectedDevice.device.close();
        addLog('info', 'USB 기기 연결이 해제되었습니다');
      } catch (error) {
        addLog('warning', 'USB 기기 연결 해제 중 오류 발생', error);
      }
    }

    setConnected(false);
    setDeviceName('');
    setConnectionQuality(0);
    setIsRealData(false);
    setAvailableDevices([]);
    setMotorStatus({
      frontLeft: { speed: 0, direction: 'stop' },
      frontLeft: { speed: 0, direction: 'stop' },
      rearLeft: { speed: 0, direction: 'stop' },
      rearRight: { speed: 0, direction: 'stop' }
    });
    
    // 더미 데이터 모드로 복귀
    generateSampleData();
    startImuSimulation();
    
    addLog('info', '4W 키트 연결이 해제되었습니다 - 더미 데이터 모드로 복귀');
  };

  // 실제 데이터 수집 시작
  const startRealDataCollection = () => {
    setIsRealData(true);
    addLog('success', '실제 데이터 수집 모드로 전환됨');
    
    // 실제 블루투스 데이터 수신 시작
    startBluetoothDataReception();
  };

  // 블루투스 데이터 수신
  const startBluetoothDataReception = () => {
    if (!connected || !availableDevices.length) return;
    
    addLog('info', '블루투스 데이터 수신 시작');
    
    // 실제 데이터 수신 시뮬레이션 (실제 구현 시 여기에 블루투스 통신 코드 추가)
    const realDataInterval = setInterval(() => {
      if (!connected) {
        clearInterval(realDataInterval);
        return;
      }
      
      // 실제 데이터로 IMU 업데이트 (예시)
      setImu(prev => ({
        yaw: prev.yaw + 0.5, // 실제 센서 데이터로 교체
        pitch: prev.pitch + 0.1,
        roll: prev.roll + 0.1,
        acceleration: {
          x: prev.acceleration.x + 0.01,
          y: prev.acceleration.y + 0.01,
          z: prev.acceleration.z + 0.01
        },
        gyroscope: {
          x: prev.gyroscope.x + 0.1,
          y: prev.gyroscope.y + 0.1,
          z: prev.gyroscope.z + 0.1
        }
      }));
    }, 100);
  };

  // 모터 제어
  const handleMotorControl = (direction) => {
    if (!connected) {
      addLog('warning', '연결된 기기가 없습니다');
      return;
    }

    addLog('info', `모터 제어: ${direction}`);
    
    // 실제 STM32 기기에 명령 전송
    if (isRealData) {
      sendCommandToSTM32(direction, currentSpeed);
    }
    
    let newStatus = { ...motorStatus };
    const speed = currentSpeed;
    
    switch (direction) {
      case 'forward':
        newStatus = {
          frontLeft: { speed, direction: 'forward' },
          frontRight: { speed, direction: 'forward' },
          rearLeft: { speed, direction: 'forward' },
          rearRight: { speed, direction: 'forward' }
        };
        break;
      case 'backward':
        newStatus = {
          frontLeft: { speed, direction: 'backward' },
          frontRight: { speed, direction: 'backward' },
          rearLeft: { speed, direction: 'backward' },
          rearRight: { speed, direction: 'backward' }
        };
        break;
      case 'left':
        newStatus = {
          frontLeft: { speed: speed * 0.5, direction: 'backward' },
          frontRight: { speed, direction: 'forward' },
          rearLeft: { speed: speed * 0.5, direction: 'backward' },
          rearRight: { speed, direction: 'forward' }
        };
        break;
      case 'right':
        newStatus = {
          frontLeft: { speed, direction: 'forward' },
          frontRight: { speed: speed * 0.5, direction: 'backward' },
          rearLeft: { speed, direction: 'forward' },
          rearRight: { speed: speed * 0.5, direction: 'backward' }
        };
        break;
      case 'rotateLeft':
        newStatus = {
          frontLeft: { speed, direction: 'backward' },
          frontRight: { speed, direction: 'forward' },
          rearLeft: { speed, direction: 'backward' },
          rearRight: { speed, direction: 'forward' }
        };
        break;
      case 'rotateRight':
        newStatus = {
          frontLeft: { speed, direction: 'forward' },
          frontRight: { speed, direction: 'backward' },
          rearLeft: { speed, direction: 'forward' },
          rearRight: { speed, direction: 'backward' }
        };
        break;
      case 'stop':
        newStatus = {
          frontLeft: { speed: 0, direction: 'stop' },
          frontRight: { speed: 0, direction: 'stop' },
          rearLeft: { speed: 0, direction: 'stop' },
          rearRight: { speed: 0, direction: 'stop' }
        };
        break;
    }
    
    setMotorStatus(newStatus);
    addLog('success', `모터 상태 업데이트: ${direction}`, newStatus);
  };

  // STM32 기기에 명령 전송
  const sendCommandToSTM32 = (direction, speed) => {
    if (!connected || !availableDevices.length) return;
    
    try {
      // STM32 명령어 형식 (예시)
      const commands = {
        'forward': `F${speed.toString().padStart(2, '0')}`,
        'backward': `B${speed.toString().padStart(2, '0')}`,
        'left': `L${speed.toString().padStart(2, '0')}`,
        'right': `R${speed.toString().padStart(2, '0')}`,
        'rotateLeft': `RL${speed.toString().padStart(2, '0')}`,
        'rotateRight': `RR${speed.toString().padStart(2, '0')}`,
        'stop': 'S00'
      };
      
      const command = commands[direction];
      if (command) {
        addLog('info', `STM32 명령 전송: ${command}`);
        // 실제 블루투스 통신 구현 시 여기에 코드 추가
        // 예: sendBluetoothData(command);
      }
    } catch (error) {
      addLog('error', `명령 전송 실패: ${error.message}`, error);
    }
  };

  // 속도 변경
  const handleSpeedChange = (e) => {
    const newSpeed = parseFloat(e.target.value);
    setCurrentSpeed(newSpeed);
    addLog('info', `속도 변경: ${newSpeed}`);
  };

  // 카메라 제어
  const handleCameraToggle = () => {
    setCameraActive(!cameraActive);
    addLog('info', `카메라 ${!cameraActive ? '시작' : '정지'}`);
  };

  // 로그 필터링
  const filteredLogs = logs.filter(log => 
    logLevel === 'all' || log.level === logLevel
  );

  // 로그 초기화
  const clearLogs = () => {
    setLogs([]);
    addLog('info', '로그가 초기화되었습니다');
  };

  // 실제 기기 연결 테스트 (더미 데이터로 시뮬레이션)
  const simulateConnection = () => {
    setConnected(true);
    setIsRealData(true);
    setDeviceName('HC-06-TEST');
    setConnectionQuality(95);
    setBatteryLevel(85);
    addLog('success', '테스트 연결 성공 (더미 데이터)');
    addLog('info', '실제 기기 연결을 시뮬레이션합니다');
    addLog('info', '모터 제어 및 센서 데이터가 테스트 모드로 작동합니다');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* 헤더 */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-gray-900">
              🚗 4W 주행 키트 컨트롤러
            </h1>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <span className={`w-3 h-3 rounded-full ${
                  connected ? 'bg-green-500' : 'bg-red-500'
                }`}></span>
                <span className="text-sm text-gray-600">
                  {connected ? '연결됨' : '연결 안됨'}
                </span>
              </div>
              {connected && (
                <>
                  <div className="text-sm text-gray-600">
                    배터리: {batteryLevel.toFixed(0)}%
                  </div>
                  <div className="text-sm text-gray-600">
                    품질: {connectionQuality.toFixed(0)}%
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-6">
        {/* 탭 메뉴 */}
        <div className="flex space-x-1 bg-gray-100 p-1 rounded-lg mb-6">
          <button
            onClick={() => setActiveTab('control')}
            className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition ${
              activeTab === 'control'
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            🎮 로컬 제어
          </button>
          <button
            onClick={() => setActiveTab('map')}
            className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition ${
              activeTab === 'map'
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            🗺️ 주행/지도
          </button>
        </div>

        {/* 메인 콘텐츠 */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* 왼쪽: 메인 콘텐츠 (2/3) */}
          <div className="lg:col-span-2 space-y-6">
            {activeTab === 'control' ? (
              /* 로컬 제어 탭 */
              <div className="space-y-6">
                {/* 연결 상태 */}
                <div className="bg-white shadow rounded-lg p-6">
                  <h2 className="text-xl font-semibold text-gray-900 mb-4">
                    🔗 4W 키트 연결
                  </h2>
                  
                  <div className="space-y-4">
                    {/* 연결 타입 선택 */}
                    <div className="p-3 border border-gray-200 rounded-md bg-gray-50">
                      <h4 className="text-sm font-medium text-gray-800 mb-2">연결 타입 선택</h4>
                      <div className="flex space-x-3">
                        <label className="flex items-center space-x-2">
                          <input
                            type="radio"
                            name="connectionType"
                            value="bluetooth"
                            checked={connectionType === 'bluetooth'}
                            onChange={(e) => setConnectionType(e.target.value)}
                            className="text-blue-600"
                          />
                          <span className="text-sm text-gray-700">블루투스</span>
                        </label>
                        <label className="flex items-center space-x-2">
                          <input
                            type="radio"
                            name="connectionType"
                            value="usb"
                            checked={connectionType === 'usb'}
                            onChange={(e) => setConnectionType(e.target.value)}
                            className="text-blue-600"
                          />
                          <span className="text-sm text-gray-700">USB</span>
                        </label>
                      </div>
                    </div>

                    {/* 블루투스 지원 상태 */}
                    <div className={`p-3 border rounded-md ${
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
                    </div>

                    {/* USB 지원 상태 */}
                    <div className={`p-3 border rounded-md ${
                      usbSupported ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'
                    }`}>
                      <div className="flex items-center space-x-2">
                        <span className={usbSupported ? 'text-green-600' : 'text-red-600'}>
                          {usbSupported ? '✅' : '⚠️'}
                        </span>
                        <span className={`text-sm font-medium ${
                          usbSupported ? 'text-green-800' : 'text-red-800'
                        }`}>
                          {usbSupported ? 'USB API 지원됨' : 'USB API 미지원'}
                        </span>
                      </div>
                    </div>

                    {/* 데이터 모드 표시 */}
                    <div className={`p-3 border rounded-md ${
                      isRealData ? 'bg-blue-50 border-blue-200' : 'bg-yellow-50 border-yellow-200'
                    }`}>
                      <div className="flex items-center space-x-2">
                        <span className={isRealData ? 'text-blue-600' : 'text-yellow-600'}>
                          {isRealData ? '🔗' : '🎭'}
                        </span>
                        <span className={`text-sm font-medium ${
                          isRealData ? 'text-blue-800' : 'text-yellow-800'
                        }`}>
                          {isRealData ? '실제 데이터 모드' : '더미 데이터 모드'}
                        </span>
                      </div>
                    </div>

                    {/* 연결 상태 */}
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-gray-600 mb-2">
                          {connected ? `${deviceName}에 연결됨` : '연결된 기기가 없습니다'}
                        </p>
                        {connected && (
                          <div className="text-sm text-gray-500">
                            배터리: {batteryLevel.toFixed(0)}% | 
                            연결 품질: {connectionQuality.toFixed(0)}%
                          </div>
                        )}
                      </div>
                    </div>

                    {/* 기기 검색 및 연결 버튼 */}
                    <div className="flex space-x-3">
                      {!connected ? (
                        <>
                          <button
                            onClick={handleScan}
                            disabled={scanning || (connectionType === 'bluetooth' ? !bluetoothSupported : !usbSupported)}
                            className="bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white py-2 px-4 rounded-md text-sm font-medium transition"
                          >
                            {scanning ? '🔍 검색 중...' : `🔍 ${connectionType === 'bluetooth' ? '블루투스' : 'USB'} 기기 검색`}
                          </button>
                          <button
                            onClick={handleConnect}
                            disabled={scanning || !availableDevices.length}
                            className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white py-2 px-6 rounded-md text-sm font-medium transition"
                          >
                            {scanning ? '연결 중...' : '연결'}
                          </button>
                          {/* 테스트 연결 버튼 추가 */}
                          <button
                            onClick={simulateConnection}
                            className="bg-purple-600 hover:bg-purple-700 text-white py-2 px-4 rounded-md text-sm font-medium transition"
                          >
                            🧪 테스트 연결
                          </button>
                        </>
                      ) : (
                        <button
                          onClick={handleDisconnect}
                          className="bg-red-600 hover:bg-red-700 text-white py-2 px-6 rounded-md text-sm font-medium transition"
                        >
                          연결 해제
                        </button>
                      )}
                    </div>

                    {/* 검색된 기기 목록 */}
                    {availableDevices.length > 0 && (
                      <div className="p-3 bg-blue-50 border border-blue-200 rounded-md">
                        <h4 className="text-sm font-medium text-blue-800 mb-2">
                          🔍 검색된 기기 목록
                        </h4>
                        <div className="space-y-2">
                          {availableDevices.map((device) => (
                            <div key={device.id} className="flex items-center space-x-2 text-sm">
                              <span className="text-blue-600">
                                {device.type === 'bluetooth' ? '🔵' : '🔌'}
                              </span>
                              <span className="font-medium">{device.name}</span>
                              <span className="text-gray-500">({device.type.toUpperCase()})</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* 모터 제어 */}
                {connected && (
                  <div className="bg-white shadow rounded-lg p-6">
                    <h3 className="text-lg font-medium text-gray-700 mb-4">
                      🎮 모터 제어
                    </h3>
                    
                    {/* 방향 제어 */}
                    <div className="flex flex-col items-center space-y-4 mb-6">
                      <button
                        onClick={() => handleMotorControl('forward')}
                        className="w-16 h-16 bg-blue-500 hover:bg-blue-600 text-white rounded-lg flex items-center justify-center text-2xl font-bold transition"
                      >
                        ↑
                      </button>
                      
                      <div className="flex items-center space-x-4">
                        <button
                          onClick={() => handleMotorControl('left')}
                          className="w-16 h-16 bg-blue-500 hover:bg-blue-600 text-white rounded-lg flex items-center justify-center text-2xl font-bold transition"
                        >
                          ←
                        </button>
                        
                        <button
                          onClick={() => handleMotorControl('backward')}
                          className="w-16 h-16 bg-blue-500 hover:bg-blue-600 text-white rounded-lg flex items-center justify-center text-2xl font-bold transition"
                        >
                          ↓
                        </button>
                        
                        <button
                          onClick={() => handleMotorControl('right')}
                          className="w-16 h-16 bg-blue-500 hover:bg-blue-600 text-white rounded-lg flex items-center justify-center text-2xl font-bold transition"
                        >
                          →
                        </button>
                      </div>
                      
                      <button
                        onClick={() => handleMotorControl('stop')}
                        className="w-16 h-16 bg-red-500 hover:bg-red-600 text-white rounded-lg flex items-center justify-center text-lg font-bold transition"
                      >
                        ■
                      </button>
                    </div>

                    {/* 추가 제어 */}
                    <div className="grid grid-cols-2 gap-3 mb-6">
                      <button
                        onClick={() => handleMotorControl('rotateLeft')}
                        className="py-2 px-3 bg-purple-500 hover:bg-purple-600 text-white rounded-md text-sm font-medium transition"
                      >
                        🔄 좌회전
                      </button>
                      <button
                        onClick={() => handleMotorControl('rotateRight')}
                        className="py-2 px-3 bg-purple-500 hover:bg-purple-600 text-white rounded-md text-sm font-medium transition"
                      >
                        🔄 우회전
                      </button>
                    </div>

                    {/* 속도 제어 */}
                    <div>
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

                {/* 모터 상태 */}
                {connected && (
                  <div className="bg-white shadow rounded-lg p-6">
                    <h3 className="text-lg font-medium text-gray-700 mb-4">
                      📊 모터 상태
                    </h3>
                    
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <div className="flex justify-between mb-2">
                          <span>전좌:</span>
                          <span className={`font-medium ${
                            motorStatus.frontLeft.speed > 0 ? 'text-green-600' : 'text-gray-500'
                          }`}>
                            {motorStatus.frontLeft.speed} ({motorStatus.frontLeft.direction})
                          </span>
                        </div>
                        <div className="flex justify-between mb-2">
                          <span>전우:</span>
                          <span className={`font-medium ${
                            motorStatus.frontRight.speed > 0 ? 'text-green-600' : 'text-gray-500'
                          }`}>
                            {motorStatus.frontRight.speed} ({motorStatus.frontRight.direction})
                          </span>
                        </div>
                      </div>
                      <div>
                        <div className="flex justify-between mb-2">
                          <span>후좌:</span>
                          <span className={`font-medium ${
                            motorStatus.rearLeft.speed > 0 ? 'text-green-600' : 'text-gray-500'
                          }`}>
                            {motorStatus.rearLeft.speed} ({motorStatus.rearLeft.direction})
                          </span>
                        </div>
                        <div className="flex justify-between mb-2">
                          <span>후우:</span>
                          <span className={`font-medium ${
                            motorStatus.rearRight.speed > 0 ? 'text-green-600' : 'text-gray-500'
                          }`}>
                            {motorStatus.rearRight.speed} ({motorStatus.rearRight.direction})
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {/* 카메라 제어 */}
                <div className="bg-white shadow rounded-lg p-6">
                  <h3 className="text-lg font-medium text-gray-700 mb-4">
                    📹 카메라 제어
                  </h3>
                  
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-4">
                      <button
                        onClick={handleCameraToggle}
                        className={`px-4 py-2 rounded-md text-sm font-medium transition ${
                          cameraActive
                            ? 'bg-red-500 hover:bg-red-600 text-white'
                            : 'bg-green-500 hover:bg-green-600 text-white'
                        }`}
                      >
                        {cameraActive ? '카메라 정지' : '카메라 시작'}
                      </button>
                      
                      <label className="flex items-center">
                        <input
                          type="checkbox"
                          checked={analysisEnabled}
                          onChange={(e) => setAnalysisEnabled(e.target.checked)}
                          className="mr-2"
                        />
                        <span className="text-sm">분석 모드</span>
                      </label>

                      <label className="flex items-center">
                        <input
                          type="checkbox"
                          checked={trackingEnabled}
                          onChange={(e) => setTrackingEnabled(e.target.checked)}
                          className="mr-2"
                        />
                        <span className="text-sm">추적 모드</span>
                      </label>
                    </div>
                  </div>

                  {/* 추적 옵션 */}
                  {trackingEnabled && (
                    <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
                      <h4 className="text-sm font-medium text-blue-800 mb-2">추적 설정</h4>
                      <div className="flex space-x-4">
                        <label className="flex items-center">
                          <input
                            type="radio"
                            name="trackingMode"
                            value="person"
                            checked={trackingMode === 'person'}
                            onChange={(e) => setTrackingMode(e.target.value)}
                            className="mr-2"
                          />
                          <span className="text-sm text-blue-700">인물 추적</span>
                        </label>
                        <label className="flex items-center">
                          <input
                            type="radio"
                            name="trackingMode"
                            value="object"
                            checked={trackingMode === 'object'}
                            onChange={(e) => setTrackingMode(e.target.value)}
                            className="mr-2"
                          />
                          <span className="text-sm text-blue-700">사물 추적</span>
                        </label>
                        <label className="flex items-center">
                          <input
                            type="radio"
                            name="trackingMode"
                            value="obstacle"
                            checked={trackingMode === 'obstacle'}
                            onChange={(e) => setTrackingMode(e.target.value)}
                            className="mr-2"
                          />
                          <span className="text-sm text-blue-700">장애물 추적</span>
                        </label>
                        <label className="flex items-center">
                          <input
                            type="radio"
                            name="trackingMode"
                            value="all"
                            checked={trackingMode === 'all'}
                            onChange={(e) => setTrackingMode(e.target.value)}
                            className="mr-2"
                          />
                          <span className="text-sm text-blue-700">전체 추적</span>
                        </label>
                      </div>
                    </div>
                  )}
                  
                  <CameraPanel
                    cameraStream={null}
                    cameraError={null}
                    isCameraActive={cameraActive}
                    cameraDirection="front"
                    setCameraDirection={() => {}}
                    onStartCamera={() => setCameraActive(true)}
                    onStopCamera={() => setCameraActive(false)}
                    onControl={() => {}}
                    analysisEnabled={analysisEnabled}
                    setAnalysisEnabled={setAnalysisEnabled}
                    analysisGrid={[]} // 카메라 출력 화면에는 그리드 정보를 전달하지 않음
                    analysisObjects={analysisObjects}
                    trackingEnabled={trackingEnabled}
                    trackingMode={trackingMode}
                    addLog={addLog}
                  />
                </div>
              </div>
            ) : (
              /* 주행/지도 탭 */
              <div className="space-y-6">
                {/* 2D 지도 */}
                <div className="bg-white shadow rounded-lg p-6">
                  <h3 className="text-lg font-medium text-gray-700 mb-4">2D 격자 지도</h3>
                  <div className="border border-gray-300 rounded-lg overflow-hidden">
                    <GridMapCanvas 
                      grid={analysisGrid}
                      objects={analysisObjects}
                      path={samplePath}
                      robot={{ col: 0, row: 0 }}
                    />
                  </div>
                  
                  {/* 지도 범례 */}
                  <div className="mt-4">
                    <h4 className="text-sm font-medium text-gray-700 mb-3">지도 범례</h4>
                    <div className="grid grid-cols-3 gap-4 text-sm">
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 bg-gray-200 border border-gray-400"></div>
                        <span className="text-gray-600">빈 공간</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 bg-red-500 border border-red-600"></div>
                        <span className="text-gray-600">장애물</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 bg-green-500 border border-green-600"></div>
                        <span className="text-gray-600">인물</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 bg-purple-500 border border-purple-600"></div>
                        <span className="text-gray-600">로봇</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 bg-orange-500 border border-orange-600"></div>
                        <span className="text-gray-600">경로</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* IMU 데이터 */}
                <ImuPanel imu={imu} />
              </div>
            )}
          </div>

          {/* 오른쪽: 로그창 및 제어 (1/3) */}
          <div className="space-y-6">
            {/* 로그창 */}
            <div className="bg-white shadow rounded-lg p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-medium text-gray-700">📝 로그창</h3>
                <div className="flex items-center space-x-2">
                  <select
                    value={logLevel}
                    onChange={(e) => setLogLevel(e.target.value)}
                    className="px-2 py-1 text-xs border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  >
                    <option value="all">모든 로그</option>
                    <option value="info">정보</option>
                    <option value="success">성공</option>
                    <option value="warning">경고</option>
                    <option value="error">오류</option>
                  </select>
                  <button
                    onClick={clearLogs}
                    className="px-2 py-1 text-xs bg-gray-600 hover:bg-gray-700 text-white rounded-md transition"
                  >
                    🗑️
                  </button>
                </div>
              </div>
              
              <div className="bg-gray-900 text-green-400 p-3 rounded-md h-96 overflow-y-auto font-mono text-xs">
                {filteredLogs.length === 0 ? (
                  <div className="text-gray-500 text-center py-8">
                    로그가 없습니다
                  </div>
                ) : (
                  filteredLogs.map((log) => (
                    <div key={log.id} className="mb-1">
                      <span className="text-gray-400">[{log.timestamp}]</span>
                      <span className={`ml-2 ${
                        log.level === 'error' ? 'text-red-400' :
                        log.level === 'warning' ? 'text-yellow-400' :
                        log.level === 'success' ? 'text-green-400' :
                        'text-blue-400'
                      }`}>
                        [{log.level.toUpperCase()}]
                      </span>
                      <span className="ml-2">{log.message}</span>
                      {log.data && (
                        <details className="ml-4 mt-1">
                          <summary className="cursor-pointer text-gray-500">
                            데이터 보기
                          </summary>
                          <pre className="mt-1 text-gray-400 overflow-x-auto">
                            {JSON.stringify(log.data, null, 2)}
                          </pre>
                        </details>
                      )}
                    </div>
                  ))
                )}
                <div ref={logEndRef} />
              </div>
            </div>

            {/* 빠른 제어 */}
            {connected && (
              <div className="bg-white shadow rounded-lg p-6">
                <h3 className="text-lg font-medium text-gray-700 mb-4">⚡ 빠른 제어</h3>
                <div className="space-y-2">
                  <button
                    onClick={() => handleMotorControl('forward')}
                    className="w-full py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-md text-sm font-medium transition"
                  >
                    전진
                  </button>
                  <button
                    onClick={() => handleMotorControl('stop')}
                    className="w-full py-2 bg-red-500 hover:bg-red-600 text-white rounded-md text-sm font-medium transition"
                  >
                    정지
                  </button>
                  <button
                    onClick={() => handleMotorControl('rotateLeft')}
                    className="w-full py-2 bg-purple-500 hover:bg-purple-600 text-white rounded-md text-sm font-medium transition"
                  >
                    좌회전
                  </button>
                  <button
                    onClick={() => handleMotorControl('rotateRight')}
                    className="w-full py-2 bg-purple-500 hover:bg-purple-600 text-white rounded-md text-sm font-medium transition"
                  >
                    우회전
                  </button>
                </div>
              </div>
            )}

            {/* 시스템 정보 */}
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-medium text-gray-700 mb-4">ℹ️ 시스템 정보</h3>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">연결 상태:</span>
                  <span className={`font-medium ${
                    connected ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {connected ? '연결됨' : '연결 안됨'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">카메라:</span>
                  <span className={`font-medium ${
                    cameraActive ? 'text-green-600' : 'text-gray-600'
                  }`}>
                    {cameraActive ? '활성' : '비활성'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">분석 모드:</span>
                  <span className={`font-medium ${
                    analysisEnabled ? 'text-green-600' : 'text-gray-600'
                  }`}>
                    {analysisEnabled ? '활성' : '비활성'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">데이터 모드:</span>
                  <span className={`font-medium ${
                    isRealData ? 'text-blue-600' : 'text-yellow-600'
                  }`}>
                    {isRealData ? '실제 데이터' : '더미 데이터'}
                  </span>
                </div>
                {connected && (
                  <>
                    <div className="flex justify-between">
                      <span className="text-gray-600">배터리:</span>
                      <span className={`font-medium ${
                        batteryLevel > 20 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {batteryLevel.toFixed(0)}%
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">연결 품질:</span>
                      <span className={`font-medium ${
                        connectionQuality > 70 ? 'text-green-600' : 'text-yellow-600'
                      }`}>
                        {connectionQuality.toFixed(0)}%
                      </span>
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default FourWKitControlTab;
