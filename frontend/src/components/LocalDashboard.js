import React, { useState, useEffect, useRef, useCallback, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { LocalDb } from './db/localDb';
import { requestChatGptResponse } from '../services/ai/chatgptClient';
import { requestGeminiResponse } from '../services/ai/geminiClient';
import { AI_CONFIG } from '../config/ai-config';
// 탭 컴포넌트들 import
import DashboardTab from './tabs/DashboardTab';
import LocalControlTab from './tabs/LocalControlTab';
import MapTab from './tabs/MapTab';
import AILearningTab from './tabs/AILearningTab';
import SettingsTab from './tabs/SettingsTab';

const LocalDashboard = () => {
  const navigate = useNavigate();
  const [connectionType, setConnectionType] = useState('bluetooth');
  const [availableDevices, setAvailableDevices] = useState([]);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [connectedDevice, setConnectedDevice] = useState(null);
  const [scanning, setScanning] = useState(false);
  const [isExecuting, setIsExecuting] = useState(false);
  const [currentSpeed, setCurrentSpeed] = useState(1);
  const [selectedAction, setSelectedAction] = useState('');
  const [actionParams, setActionParams] = useState({});
  const [bluetoothDevice, setBluetoothDevice] = useState(null);
  const [bluetoothSupported, setBluetoothSupported] = useState(false);
  const [scanStatus, setScanStatus] = useState('');
  
  // 카메라 관련 상태 추가
  const [cameraStream, setCameraStream] = useState(null);
  const [cameraError, setCameraError] = useState('');
  const [isCameraActive, setIsCameraActive] = useState(false);
  const [cameraDirection, setCameraDirection] = useState('front');
  
  // AI 영어학습 관련 상태 추가
  const [selectedAI, setSelectedAI] = useState('');
  const [selectedSituation, setSelectedSituation] = useState('');
  const [userInput, setUserInput] = useState('');
  const [chatHistory, setChatHistory] = useState([
    {
      type: 'ai',
      text: 'Hello! I\'m here to help you learn English. Let\'s start with some easy questions. What\'s your name?',
      timestamp: new Date().toLocaleTimeString()
    }
  ]);
  const [outputLength, setOutputLength] = useState('100');
  const [selectedCharacter, setSelectedCharacter] = useState('');
  const [selectedAIAction, setSelectedAIAction] = useState('');
  const [isExecutingAI] = useState(false);
  const [apiKey, setApiKey] = useState(''); // API 키 상태 추가
  const [savedApiKey, setSavedApiKey] = useState('');
  const [aiBusy, setAiBusy] = useState(false);
  const lastAiCallRef = useRef(0);
  const [selectedModel, setSelectedModel] = useState(AI_CONFIG.openai.defaultModel); // 모델 선택
  const [geminiModel, setGeminiModel] = useState(AI_CONFIG.gemini.defaultModel); // Gemini 모델 선택
  const [organization, setOrganization] = useState(AI_CONFIG.openai.organization); // Organization 헤더
  const [project, setProject] = useState(AI_CONFIG.openai.project); // Project 헤더
  
  // AI 연결 상태 및 토큰 사용량 추적
  const [currentConnectedAI, setCurrentConnectedAI] = useState('');
  const [tokenUsage, setTokenUsage] = useState({
    total: 0,
    input: 0,
    output: 0,
    lastReset: new Date().toLocaleDateString()
  });
  
  // 음성(TTS) / 마이크(STT) 상태
  const [voices, setVoices] = useState([]);
  const [selectedVoiceUri, setSelectedVoiceUri] = useState('');
  const [ttsEnabled, setTtsEnabled] = useState(true);
  const [ttsRate, setTtsRate] = useState(1);
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);
  
  // 기존 대시보드 상태 추가
  const [devices, setDevices] = useState([]);
  const [stats, setStats] = useState({
    total: 0,
    online: 0,
    offline: 0,
    warning: 0,
    maintenance: 0
  });
  const [selectedTab, setSelectedTab] = useState('dashboard');
  
  // 영상 분석/지도 상태
  const [analysisEnabled, setAnalysisEnabled] = useState(true);
  const [analysisGrid, setAnalysisGrid] = useState(() => {
    // 샘플 분석 그리드 (12x20)
    const grid = Array.from({ length: 12 }, () => Array(20).fill(0));
    
    // 샘플 장애물 배치
    grid[3][5] = 1;  // 장애물
    grid[3][6] = 1;
    grid[4][5] = 1;
    grid[4][6] = 1;
    
    grid[8][12] = 1; // 장애물
    grid[8][13] = 1;
    grid[9][12] = 1;
    grid[9][13] = 1;
    
    // 샘플 인물 배치
    grid[6][8] = 2;  // 인물
    grid[6][9] = 2;
    grid[7][8] = 2;
    grid[7][9] = 2;
    
    // 샘플 사물 배치
    grid[2][15] = 3; // 사물
    grid[2][16] = 3;
    grid[3][15] = 3;
    grid[3][16] = 3;
    
    return grid;
  });
  const [analysisObjects, setAnalysisObjects] = useState([
    // 샘플 분석 객체들
    { id: 1, type: 'obstacle', x: 5, y: 3, width: 2, height: 2, confidence: 0.95 },
    { id: 2, type: 'obstacle', x: 12, y: 8, width: 2, height: 2, confidence: 0.87 },
    { id: 3, type: 'person', x: 8, y: 6, width: 2, height: 2, confidence: 0.92 },
    { id: 4, type: 'object', x: 15, y: 2, width: 2, height: 2, confidence: 0.78 }
  ]);
  const lastAnalysisSaveRef = useRef(0);
  const [imu] = useState({ yaw: 0, pitch: 0, roll: 0, ax: 0, ay: 0, az: 0 });
  
  const logWindowRef = useRef(null);
  const hasInitializedRef = useRef(false);



  // 기존 대시보드 더미 데이터
  const getDummyDevices = useCallback(() => [
    {
      id: 1,
      name: 'Twinkle Bot #001',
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
      name: 'Twinkle Bot #002',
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
      name: 'Twinkle Bot #003',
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
      name: 'Twinkle Bot #004',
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
      name: 'Twinkle Bot #005',
      user: '최동현',
      status: 'online',
      lastAccess: '2024-01-15 14:25:40',
      softwareVersion: 'v2.1.0',
      hardwareVersion: 'v1.5.2',
      battery: 92,
      location: '광주시 서구'
    }
  ], []);

  const loadDashboardData = useCallback(() => {
    const dummyDevices = getDummyDevices();
    setTimeout(() => {
      setDevices(dummyDevices);
      
      const newStats = {
        total: dummyDevices.length,
        online: dummyDevices.filter(d => d.status === 'online').length,
        offline: dummyDevices.filter(d => d.status === 'offline').length,
        warning: dummyDevices.filter(d => d.status === 'warning').length,
        maintenance: dummyDevices.filter(d => d.status === 'maintenance').length
      };
      
      setStats(newStats);
    }, 1000);
  }, [getDummyDevices]);

  const checkBluetoothSupport = useCallback(() => {
    const supported = !!navigator.bluetooth;
    setBluetoothSupported(supported);
    
    if (!supported) {
      console.log('블루투스 API가 지원되지 않습니다. Chrome, Edge, Opera 등 최신 브라우저를 사용해주세요.');
    }
  }, []);



  // 초기 로드용 useEffect - 한 번만 실행
  useEffect(() => {
    if (hasInitializedRef.current) return;
    
    hasInitializedRef.current = true;
    checkBluetoothSupport();
    loadDashboardData();
    // 초기 기기 목록 설정 (블루투스 기본값)
    setAvailableDevices([
      { id: 'bt1', name: 'Twinkle Bot BT-001', type: 'bluetooth', address: '00:11:22:33:44:55' },
      { id: 'bt2', name: 'Twinkle Bot BT-002', type: 'bluetooth', address: '00:11:22:33:44:66' },
      { id: 'bt3', name: 'Twinkle Bot BT-003', type: 'bluetooth', address: '00:11:22:33:44:77' }
    ]);
  }, []); // 의존성 배열을 비워서 한 번만 실행

  // 음성 합성(목소리) 로딩
  useEffect(() => {
    if (!('speechSynthesis' in window)) return;
    const loadVoices = () => {
      const v = window.speechSynthesis.getVoices();
      setVoices(v);
      if (!selectedVoiceUri && v && v.length) {
        // en-US 음성을 우선적으로 선택
        const enUSVoice = v.find(voice => voice.lang.startsWith('en-US'));
        if (enUSVoice) {
          setSelectedVoiceUri(enUSVoice.voiceURI);
        } else {
          setSelectedVoiceUri(v[0].voiceURI);
        }
      }
    };
    loadVoices();
    window.speechSynthesis.onvoiceschanged = loadVoices;
    return () => {
      if (window.speechSynthesis) {
        window.speechSynthesis.onvoiceschanged = null;
      }
    };
  }, [selectedVoiceUri]);

  // LocalStorage에서 AI 설정 로드
  useEffect(() => {
    try {
      const savedConfig = localStorage.getItem('twinkle_ai_config');
      if (savedConfig) {
        const config = JSON.parse(savedConfig);
        if (config.apiKey) {
          setApiKey(config.apiKey);
          setSavedApiKey(config.apiKey);
          
          // AI 타입을 자동으로 감지하여 설정
          if (config.apiKey.startsWith('sk-')) {
            setSelectedAI('chatgpt');
            setCurrentConnectedAI('chatgpt');
            if (config.model) setSelectedModel(config.model);
            if (config.organization) setOrganization(config.organization);
            if (config.project) setProject(config.project);
          } else {
            setSelectedAI('gemini');
            setCurrentConnectedAI('gemini');
            if (config.model) setGeminiModel(config.model);
          }
          
          // 대화창에 자동 로드 메시지 표기
          setChatHistory(prev => [...prev, {
            type: 'system',
            text: `🔄 이전 AI 설정이 자동으로 로드되었습니다: ${config.apiKey.startsWith('sk-') ? 'ChatGPT' : 'Gemini'}`,
            timestamp: new Date().toLocaleTimeString()
          }]);
        }
      }
    } catch (e) {
      console.error('AI 설정 로드 실패:', e);
    }
  }, []);

  const speak = useCallback((text) => {
    if (!ttsEnabled) return;
    if (!('speechSynthesis' in window)) return;
    if (!text) return;
    const utter = new SpeechSynthesisUtterance(text);
    const voice = voices.find(v => v.voiceURI === selectedVoiceUri) || voices[0];
    if (voice) utter.voice = voice;
    utter.rate = ttsRate;
    try {
      window.speechSynthesis.speak(utter);
    } catch (e) {}
  }, [ttsEnabled, voices, selectedVoiceUri, ttsRate]);





  // 토큰 사용량 업데이트
  const updateTokenUsage = useCallback((inputTokens, outputTokens) => {
    setTokenUsage(prev => ({
      total: prev.total + inputTokens + outputTokens,
      input: prev.input + inputTokens,
      output: prev.output + outputTokens,
      lastReset: prev.lastReset
    }));
  }, []);

  // 토큰 사용량 초기화
  const resetTokenUsage = useCallback(() => {
    setTokenUsage({
      total: 0,
      input: 0,
      output: 0,
      lastReset: new Date().toLocaleDateString()
    });
  }, []);

  // connectionType 변경 시에만 기기 목록 업데이트
  useEffect(() => {
    if (connectionType) {
      if (connectionType === 'bluetooth') {
        setAvailableDevices([
          { id: 'bt1', name: 'Twinkle Bot BT-001', type: 'bluetooth', address: '00:11:22:33:44:55' },
          { id: 'bt2', name: 'Twinkle Bot BT-002', type: 'bluetooth', address: '00:11:22:33:44:66' },
          { id: 'bt3', name: 'Twinkle Bot BT-003', type: 'bluetooth', address: '00:11:22:33:44:77' }
        ]);
      } else {
        setAvailableDevices([
          { id: 'usb1', name: 'Twinkle Bot USB-001', type: 'usb', port: 'COM3' },
          { id: 'usb2', name: 'Twinkle Bot USB-002', type: 'usb', port: 'COM4' },
          { id: 'usb3', name: 'Twinkle Bot USB-003', type: 'usb', port: 'COM5' }
        ]);
      }
    }
  }, [connectionType]);

  const scanBluetoothDevices = async () => {
    if (!navigator.bluetooth) {
      addLog('블루투스 API가 지원되지 않습니다.');
      return;
    }

    setScanning(true);
    setScanStatus('블루투스 기기 검색 중...');

    try {
      const device = await navigator.bluetooth.requestDevice({
        acceptAllDevices: true,
        optionalServices: ['battery_service', 'device_information']
      });

      const newDevice = {
        id: `bt-${Date.now()}`,
        name: device.name || 'Unknown Device',
        type: 'bluetooth',
        address: device.id,
        device: device
      };

      setAvailableDevices(prev => [...prev, newDevice]);
      setScanStatus(`블루투스 기기 발견: ${device.name}`);
      addLog(`블루투스 기기 발견: ${device.name}`);
      
    } catch (error) {
      console.error('블루투스 스캔 오류:', error);
      
      if (error.name === 'NotFoundError') {
        setScanStatus('사용자가 기기 선택을 취소했습니다.');
        addLog('사용자가 기기 선택을 취소했습니다.');
      } else {
        setScanStatus(`블루투스 스캔 오류: ${error.message}`);
        addLog(`블루투스 스캔 오류: ${error.message}`);
      }
    } finally {
      setScanning(false);
    }
  };

  const scanUSBDevices = () => {
    setScanning(true);
    setScanStatus('USB 기기 검색 중...');

    setTimeout(() => {
      setScanStatus('USB 기기 검색 완료');
      addLog('USB 기기 검색 완료');
      setScanning(false);
    }, 2000);
  };

  const handleScan = () => {
    if (connectionType === 'bluetooth') {
      scanBluetoothDevices();
    } else {
      scanUSBDevices();
    }
  };

  const handleDeviceSelect = (device) => {
    setSelectedDevice(device);
  };

  const connectDevice = async () => {
    if (!selectedDevice) return;

    if (connectionType === 'bluetooth' && selectedDevice.device) {
      try {
        const gattDevice = await selectedDevice.device.gatt.connect();
        setBluetoothDevice(gattDevice);
        addLog(`블루투스 기기 ${selectedDevice.name}에 연결되었습니다.`);
      } catch (error) {
        console.error('블루투스 연결 오류:', error);
        addLog(`블루투스 연결 실패: ${error.message}`);
        return;
      }
    }

    setConnectedDevice(selectedDevice);
    addLog(`로컬 기기 ${selectedDevice.name}에 연결되었습니다`);
  };

  const disconnectDevice = async () => {
    if (bluetoothDevice) {
      try {
        await bluetoothDevice.disconnect();
        addLog('블루투스 연결이 해제되었습니다.');
      } catch (error) {
        console.error('블루투스 연결 해제 오류:', error);
      }
      setBluetoothDevice(null);
    }

    setConnectedDevice(null);
    setSelectedDevice(null);
    addLog('로컬 기기 연결이 해제되었습니다');
  };

  const sendCommand = async (command, data = {}) => {
    if (!connectedDevice) return;

    console.log(`기기 ${connectedDevice.name}에 명령 전송:`, command, data);
    
    if (bluetoothDevice && connectionType === 'bluetooth') {
      try {
        addLog(`블루투스 명령 전송: ${command}`);
      } catch (error) {
        console.error('블루투스 명령 전송 오류:', error);
        addLog(`명령 전송 실패: ${error.message}`);
        return;
      }
    }

    addLog(`${command} 명령 실행: ${JSON.stringify(data)}`);
  };

  const handleDirection = (direction) => {
    if (direction === 'rotate_right') {
      sendCommand('rotate', { direction: 'right', type: 'in_place' });
    } else if (direction === 'rotate_left') {
      sendCommand('rotate', { direction: 'left', type: 'in_place' });
    } else {
      sendCommand('move', { direction });
    }
  };

  const handleCameraControl = (action) => {
    if (action === 'front') {
      setCameraDirection('front');
      sendCommand('camera', { direction: 'front' });
    } else if (action === 'back') {
      setCameraDirection('back');
      sendCommand('camera', { direction: 'back' });
    } else if (action === 'on') {
      if (!isCameraActive) {
        startCamera();
        sendCommand('camera', { power: 'on' });
      }
    } else if (action === 'off') {
      if (isCameraActive) {
        stopCamera();
        sendCommand('camera', { power: 'off' });
      }
    }
  };

  // 카메라 시작 함수
  const startCamera = async () => {
    try {
      setCameraError('');
      
      // 기존 스트림이 있으면 먼저 정리
      if (cameraStream) {
        try {
          cameraStream.getTracks().forEach(track => track.stop());
        } catch (e) {
          console.log('기존 카메라 스트림 정리 중 오류:', e);
        }
      }
      
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          facingMode: cameraDirection === 'front' ? 'user' : 'environment',
          width: { ideal: 1280 },
          height: { ideal: 720 }
        } 
      });
      
      setCameraStream(stream);
      setIsCameraActive(true);
      setCameraError('');
      addLog('카메라가 활성화되었습니다.');
    } catch (error) {
      console.error('카메라 시작 오류:', error);
      setCameraError('카메라에 접근할 수 없습니다. 권한을 확인해주세요.');
      addLog(`카메라 시작 실패: ${error.message}`);
      setIsCameraActive(false);
    }
  };

  // 카메라 정지 함수
  const stopCamera = useCallback(() => {
    if (cameraStream) {
      try {
        cameraStream.getTracks().forEach(track => track.stop());
        setCameraStream(null);
        setIsCameraActive(false);
        setCameraError('');
        addLog('카메라가 비활성화되었습니다.');
      } catch (error) {
        console.log('카메라 정지 중 오류:', error);
        setCameraStream(null);
        setIsCameraActive(false);
        setCameraError('');
        addLog('카메라가 비활성화되었습니다.');
      }
    }
  }, [cameraStream]);



  // 컴포넌트 언마운트 시 카메라 정리
  useEffect(() => {
    return () => {
      if (cameraStream) {
        try {
          cameraStream.getTracks().forEach(track => {
            track.stop();
          });
        } catch (error) {
          console.log('카메라 정리 중 오류:', error);
        }
      }
    };
  }, []); // 빈 의존성 배열 - 컴포넌트 언마운트 시에만 실행

  // AI 선택 변경 시 모델 초기화
  useEffect(() => {
    if (selectedAI === 'chatgpt') {
      setSelectedModel(AI_CONFIG.openai.defaultModel);
    } else if (selectedAI === 'gemini') {
      setGeminiModel(AI_CONFIG.gemini.defaultModel);
    }
  }, [selectedAI]);



  const handleSpeedChange = (speed) => {
    setCurrentSpeed(speed);
    sendCommand('set_speed', { speed });
  };



  const executeAction = () => {
    if (!selectedAction || !connectedDevice) return;

    setIsExecuting(true);
    sendCommand('execute_action', { action: selectedAction, params: actionParams });

    setTimeout(() => {
      setIsExecuting(false);
    }, 5000);

    addLog(`${selectedAction} 액션 실행: ${JSON.stringify(actionParams)}`);
  };

  // 누락된 함수들 추가
  const handleActionExecute = () => {
    executeAction();
  };

  const saveMap = () => {
    const mapData = {
      grid: analysisGrid,
      objects: analysisObjects,
      timestamp: new Date().toISOString()
    };
    localStorage.setItem('savedMap', JSON.stringify(mapData));
    addLog('지도가 저장되었습니다.');
  };

  const loadMap = () => {
    const savedMap = localStorage.getItem('savedMap');
    if (savedMap) {
      try {
        const mapData = JSON.parse(savedMap);
        setAnalysisGrid(mapData.grid);
        setAnalysisObjects(mapData.objects);
        addLog('저장된 지도를 불러왔습니다.');
      } catch (error) {
        addLog('지도 로드 중 오류가 발생했습니다.');
      }
    } else {
      addLog('저장된 지도가 없습니다.');
    }
  };

  const createMap = () => {
    const newGrid = Array.from({ length: 12 }, () => Array(20).fill(0));
    setAnalysisGrid(newGrid);
    setAnalysisObjects([]);
    addLog('새 지도가 생성되었습니다.');
  };

  const executeDrive = (direction, speed) => {
    if (!connectedDevice) {
      addLog('연결된 기기가 없습니다.');
      return;
    }
    
    handleDirection(direction);
    handleSpeedChange({ target: { value: speed } });
    addLog(`${direction} 방향으로 ${speed} 속도로 주행을 시작합니다.`);
  };

  const handleApiKeySave = () => {
    if (apiKey.trim()) {
      localStorage.setItem('savedApiKey', apiKey.trim());
      setSavedApiKey(apiKey.trim());
      addLog('API 키가 저장되었습니다.');
    }
  };

  const handleApiKeyLoad = () => {
    const savedKey = localStorage.getItem('savedApiKey');
    if (savedKey) {
      setApiKey(savedKey);
      setSavedApiKey(savedKey);
      addLog('저장된 API 키를 불러왔습니다.');
    }
  };

  const handleApiKeyDelete = () => {
    localStorage.removeItem('savedApiKey');
    setApiKey('');
    setSavedApiKey('');
    addLog('API 키가 삭제되었습니다.');
  };

  const startListening = () => {
    if (!recognitionRef.current) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (SpeechRecognition) {
        recognitionRef.current = new SpeechRecognition();
        recognitionRef.current.continuous = true;
        recognitionRef.current.interimResults = true;
        recognitionRef.current.lang = 'ko-KR';

        recognitionRef.current.onresult = (event) => {
          const transcript = Array.from(event.results)
            .map(result => result.transcript)
            .join('');
          
          if (event.results[0].isFinal) {
            setUserInput(transcript);
          }
        };

        recognitionRef.current.onerror = (event) => {
          console.error('Speech recognition error:', event.error);
          setIsListening(false);
        };
      }
    }

    if (recognitionRef.current) {
      recognitionRef.current.start();
      setIsListening(true);
      addLog('음성 인식을 시작했습니다.');
    }
  };

  const stopListening = () => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
      addLog('음성 인식을 중지했습니다.');
    }
  };



  const addLog = (message) => {
    const timestamp = new Date().toLocaleString();
    const logEntry = `[${timestamp}] ${message}`;
    console.log(logEntry);
    
    if (logWindowRef.current) {
      const logElement = document.createElement('div');
      logElement.className = 'log-entry';
      logElement.textContent = logEntry;
      logWindowRef.current.appendChild(logElement);
      logWindowRef.current.scrollTop = logWindowRef.current.scrollHeight;
    }
  };



  



  const handleSendMessage = () => {
    if (!userInput.trim()) return;
    
    const newMessage = {
      type: 'user',
      text: userInput.trim(),
      timestamp: new Date().toLocaleTimeString()
    };
    
    setChatHistory(prev => [...prev, newMessage]);
    setUserInput('');
    
    // 강화된 클라이언트 측 호출 간격 제한 (레이트 리밋 방지)
    const MIN_AI_INTERVAL_MS = AI_CONFIG.project.rateLimit.minIntervalMs; // 설정에서 가져옴
    const nowTs = Date.now();
    if (nowTs - lastAiCallRef.current < MIN_AI_INTERVAL_MS) {
      const remainingTime = Math.ceil((MIN_AI_INTERVAL_MS - (nowTs - lastAiCallRef.current)) / 1000);
      setChatHistory(prev => [...prev, { 
        type: 'ai', 
        text: `요청 간격이 너무 짧습니다. ${remainingTime}초 후에 다시 시도해주세요.`, 
        timestamp: new Date().toLocaleTimeString() 
      }]);
      return;
    }
    lastAiCallRef.current = nowTs;

    // 실제 AI 호출 (ChatGPT 선택 시)
    const callAi = async () => {
      try {
        setAiBusy(true);
        let aiResponseText = '';
        if (selectedAI === 'chatgpt' && savedApiKey) {
          const prompt = buildPromptForSituation(selectedSituation, newMessage.text, outputLength);
          // 429 등 레이트 리밋 시 지수 백오프 재시도
          // 선택된 모델과 헤더 정보 전달
          const response = await requestChatGptResponse({ 
            apiKey: savedApiKey, 
            model: selectedModel,
            input: prompt, 
            organization: organization.trim() || undefined,
            project: project.trim() || undefined,
            maxRetries: 3 
          });
          
          // 토큰 사용량 추적 (응답에 usage 정보가 있는 경우)
          if (response.usage) {
            updateTokenUsage(response.usage.input_tokens || 0, response.usage.output_tokens || 0);
          } else {
            // 대략적인 토큰 수 추정 (단어 수 기반)
            const inputTokens = Math.ceil(prompt.split(' ').length * 1.3);
            const outputTokens = Math.ceil(response.text ? response.text.split(' ').length : 0 * 1.3);
            updateTokenUsage(inputTokens, outputTokens);
          }
          
          aiResponseText = response.text || response;
        } else if (selectedAI === 'gemini' && savedApiKey) {
          // Gemini API 실제 호출
          const prompt = buildPromptForSituation(selectedSituation, newMessage.text, outputLength);
          const response = await requestGeminiResponse({ 
            apiKey: savedApiKey, 
            model: geminiModel, // Gemini 모델 사용
            input: prompt, 
            maxRetries: 3 
          });
          
          // 토큰 사용량 추적
          if (response.usage) {
            updateTokenUsage(response.usage.input_tokens || 0, response.usage.output_tokens || 0);
          }
          
          aiResponseText = response.text || response;
        } else {
          // 폴백: 기존 간단 응답
          aiResponseText = fallbackAiReply(selectedSituation);
        }
        const aiResponse = {
          type: 'ai',
          text: aiResponseText,
          timestamp: new Date().toLocaleTimeString()
        };
        setChatHistory(prev => [...prev, aiResponse]);
        speak(aiResponseText);
      } catch (e) {
        // 강화된 오류 메시지 및 사용자 가이드 제공
        let errText = 'AI 응답 중 오류가 발생했습니다.';
        let userGuidance = '';
        
        if (e?.status === 401) {
          errText = '인증 실패(401): API 키, 모델, 또는 Organization/Project 설정을 확인하세요.';
          userGuidance = '💡 해결방법: API 키를 다시 입력하거나 올바른 모델을 선택해주세요.';
        } else if (e?.status === 429) {
          errText = '요청이 많아 잠시 후 다시 시도해주세요 (429 레이트 리밋).';
          userGuidance = '⏰ 잠시 기다린 후 다시 시도해주세요. 연속 요청은 자동으로 제한됩니다.';
        } else if (e?.status === 400) {
          errText = '잘못된 요청(400): 입력 내용을 확인하고 다시 시도해주세요.';
          userGuidance = '💡 해결방법: 입력 텍스트를 확인하고 다시 시도해주세요.';
        } else if (e?.status === 403) {
          errText = '권한 없음(403): API 키가 유효하지 않거나 할당량이 초과되었습니다.';
          userGuidance = '💡 해결방법: API 키를 확인하거나 새로운 키를 발급받으세요.';
        } else if (e?.status >= 500) {
          errText = `서버 오류(${e.status}): OpenAI 서버에 일시적인 문제가 있습니다.`;
          userGuidance = '⏰ 잠시 후 다시 시도해주세요. 자동으로 재시도됩니다.';
        } else if (e?.message) {
          errText = `오류: ${e.message}`;
          userGuidance = '💡 문제가 지속되면 설정을 확인해주세요.';
        }
        
        // 오류 메시지와 사용자 가이드를 함께 표시
        setChatHistory(prev => [
          ...prev, 
          { type: 'ai', text: errText, timestamp: new Date().toLocaleTimeString() },
          { type: 'ai', text: userGuidance, timestamp: new Date().toLocaleTimeString() }
        ]);
      } finally {
        setAiBusy(false);
      }
    };
    callAi();
  };

  function fallbackAiReply(situation) {
    const responses = {
      restaurant: [
        "That sounds delicious! What would you like to order?",
        "Great choice! Would you like to try our special menu?",
        "Perfect! Let me help you with the menu."
      ],
      shopping: [
        "Shopping is fun! What are you looking for today?",
        "Great! Let's find the perfect item for you.",
        "I can help you find what you need!"
      ],
      travel: [
        "Traveling is exciting! Where would you like to go?",
        "That's a wonderful destination! When are you planning to visit?",
        "I'd love to help you plan your trip!"
      ],
      business: [
        "Business meetings are important. How can I assist you?",
        "Let's make this meeting productive and successful!",
        "I'm here to help with your business needs."
      ],
      casual: [
        "That's interesting! Tell me more about it.",
        "I'd love to hear more! What happened next?",
        "That sounds great! How do you feel about it?"
      ]
    };
    const situationResponses = responses[situation] || responses.casual;
    return situationResponses[Math.floor(Math.random() * situationResponses.length)];
  }

  function buildPromptForSituation(situation, userText, length) {
    const len = String(length) === '무제한' ? 'no limit' : `${length} characters`;
    const map = {
      restaurant: 'You are a friendly waiter in a cozy restaurant. Respond in simple, natural English.',
      shopping: 'You are a helpful clerk at a store. Respond in simple, natural English.',
      travel: 'You are a travel assistant. Respond in simple, natural English.',
      business: 'You are a professional business assistant. Respond politely and clearly.',
      casual: 'You are a friendly conversation partner. Respond casually.'
    };
    const prefix = map[situation] || map.casual;
    return `${prefix}\nMax length: ${len}\nUser: ${userText}`;
  }





  // API 키 유효성 검증 함수 추가
  const validateApiKey = (apiKey, aiType) => {
    if (!apiKey || apiKey.trim() === '') {
      return { valid: false, error: 'API 키를 입력해주세요.' };
    }
    
    if (aiType === 'chatgpt') {
      // OpenAI API 키는 'sk-'로 시작해야 함
      if (!apiKey.startsWith('sk-')) {
        return { 
          valid: false, 
          error: 'OpenAI API 키는 "sk-"로 시작해야 합니다. Google API 키가 아닌 OpenAI API 키를 사용하세요.' 
        };
      }
      if (apiKey.length < 20) {
        return { valid: false, error: 'OpenAI API 키가 너무 짧습니다.' };
      }
    } else if (aiType === 'gemini') {
      // Google API 키는 'AIza'로 시작
      if (!apiKey.startsWith('AIza')) {
        return { 
          valid: false, 
          error: 'Google Gemini API 키는 "AIza"로 시작해야 합니다.' 
        };
      }
    }
    
    return { valid: true, error: null };
  };



  return (
    <div className="min-h-screen bg-gray-50">
      {/* 헤더 */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                🎮 로컬 대시보드
              </h1>
              <p className="text-sm text-gray-600">
                블루투스/USB 기기 연결 및 4W 메카넘 제어
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <button
                onClick={() => navigate('/dashboard')}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition"
              >
                ← 메인 대시보드
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* 탭 네비게이션 */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <nav className="flex space-x-8">
            {[
              { id: 'dashboard', name: '대시보드', icon: '📊' },
              { id: 'localControl', name: '로컬 제어', icon: '🎮' },
              { id: 'map', name: '지도/경로', icon: '🗺️' },
              { id: 'ai-learning', name: 'AI영어학습', icon: '🤖' },
              { id: 'settings', name: '설정', icon: '⚙️' }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setSelectedTab(tab.id)}
                className={`py-4 px-1 border-b-2 font-medium text-sm ${
                  selectedTab === tab.id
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
        <main className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
          {selectedTab === 'dashboard' && (
            <DashboardTab
              devices={devices}
              stats={stats}
              connectionType={connectionType}
              availableDevices={availableDevices}
              selectedDevice={selectedDevice}
              connectedDevice={connectedDevice}
              scanning={scanning}
              isExecuting={isExecuting}
              currentSpeed={currentSpeed}
              selectedAction={selectedAction}
              actionParams={actionParams}
              handleScan={handleScan}
              handleDeviceSelect={handleDeviceSelect}
              connectDevice={connectDevice}
              disconnectDevice={disconnectDevice}
              handleDirection={handleDirection}
              handleSpeedChange={handleSpeedChange}
              handleActionExecute={handleActionExecute}
              scanStatus={scanStatus}
            />
          )}
          {selectedTab === 'localControl' && (
            <LocalControlTab
              connectionType={connectionType}
              setConnectionType={setConnectionType}
              availableDevices={availableDevices}
              selectedDevice={selectedDevice}
              connectedDevice={connectedDevice}
              scanning={scanning}
              scanStatus={scanStatus}
              bluetoothSupported={bluetoothSupported}
              handleScan={handleScan}
              handleDeviceSelect={handleDeviceSelect}
              connectDevice={connectDevice}
              disconnectDevice={disconnectDevice}
              handleDirection={handleDirection}
              handleSpeedChange={handleSpeedChange}
              handleActionExecute={handleActionExecute}
              currentSpeed={currentSpeed}
              selectedAction={selectedAction}
              setSelectedAction={setSelectedAction}
              actionParams={actionParams}
              setActionParams={setActionParams}
              isExecuting={isExecuting}
              cameraStream={cameraStream}
              cameraError={cameraError}
              isCameraActive={isCameraActive}
              cameraDirection={cameraDirection}
              setCameraDirection={setCameraDirection}
              startCamera={startCamera}
              stopCamera={stopCamera}
              analysisEnabled={analysisEnabled}
              setAnalysisEnabled={setAnalysisEnabled}
              analysisGrid={analysisGrid}
              analysisObjects={analysisObjects}
              addLog={addLog}
            />
          )}
          {selectedTab === 'map' && (
            <MapTab
              analysisGrid={analysisGrid}
              analysisObjects={analysisObjects}
              imu={imu}
              addLog={addLog}
              saveMap={saveMap}
              loadMap={loadMap}
              createMap={createMap}
              executeDrive={executeDrive}
            />
          )}
          {selectedTab === 'ai-learning' && (
            <AILearningTab
              selectedAI={selectedAI}
              setSelectedAI={setSelectedAI}
              selectedSituation={selectedSituation}
              setSelectedSituation={setSelectedSituation}
              userInput={userInput}
              setUserInput={setUserInput}
              chatHistory={chatHistory}
              outputLength={outputLength}
              setOutputLength={setOutputLength}
              selectedCharacter={selectedCharacter}
              setSelectedCharacter={setSelectedCharacter}
              selectedAIAction={selectedAIAction}
              setSelectedAIAction={setSelectedAIAction}
              isExecutingAI={isExecutingAI}
              apiKey={apiKey}
              setApiKey={setApiKey}
              savedApiKey={savedApiKey}
              setSavedApiKey={setSavedApiKey}
              aiBusy={aiBusy}
              selectedModel={selectedModel}
              setSelectedModel={setSelectedModel}
              geminiModel={geminiModel}
              setGeminiModel={setGeminiModel}
              organization={organization}
              setOrganization={setOrganization}
              project={project}
              setProject={setProject}
              currentConnectedAI={currentConnectedAI}
              tokenUsage={tokenUsage}
              voices={voices}
              selectedVoiceUri={selectedVoiceUri}
              setSelectedVoiceUri={setSelectedVoiceUri}
              ttsEnabled={ttsEnabled}
              setTtsEnabled={setTtsEnabled}
              ttsRate={ttsRate}
              setTtsRate={setTtsRate}
              isListening={isListening}
              handleSendMessage={handleSendMessage}
              handleApiKeySave={handleApiKeySave}
              handleApiKeyLoad={handleApiKeyLoad}
              handleApiKeyDelete={handleApiKeyDelete}
              resetTokenUsage={resetTokenUsage}
              speak={speak}
              startListening={startListening}
              stopListening={stopListening}
            />
          )}
          {selectedTab === 'settings' && (
            <SettingsTab
              logWindowRef={logWindowRef}
              addLog={addLog}
              resetTokenUsage={resetTokenUsage}
              tokenUsage={tokenUsage}
              selectedAI={selectedAI}
              currentConnectedAI={currentConnectedAI}
              aiBusy={aiBusy}
              selectedModel={selectedModel}
              geminiModel={geminiModel}
              savedApiKey={savedApiKey}
            />
          )}
        </main>
    </div>
  );
};

export default LocalDashboard;
