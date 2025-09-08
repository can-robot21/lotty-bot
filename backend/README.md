# 🤖 Twinkle Bot Backend API

4W(Four Wheels) + 태블릿PC 구성의 로봇 모니터링 및 제어를 위한 백엔드 API 시스템입니다.

## 📋 목차

- [🚀 프로젝트 개요](#-프로젝트-개요)
- [🏗️ 시스템 아키텍처](#️-시스템-아키텍처)
- [⚙️ 설치 및 설정](#️-설치-및-설정)
- [🔐 관리자 계정](#-관리자-계정)
- [🔧 API 엔드포인트](#-api-엔드포인트)
- [📡 WebSocket 이벤트](#-websocket-이벤트)
- [🎮 프론트엔드 연동](#-프론트엔드-연동)
- [🔌 STM32 통신](#-stm32-통신)
- [📊 모니터링 대시보드](#-모니터링-대시보드)
- [🧪 테스트](#-테스트)
- [📚 사용 예시](#-사용-예시)

## 🚀 프로젝트 개요

### 주요 기능

- ✅ **로봇 등록번호 기반 모니터링**: 각 로봇을 고유 ID로 관리
- ✅ **실시간 상태 모니터링**: 배터리, 온도, 습도, WiFi 신호 등
- ✅ **원격 제어**: 이동, 회전, 정지 명령 전송
- ✅ **STM32 통신**: 시리얼/블루투스를 통한 하드웨어 제어
- ✅ **카메라 스트리밍**: RTSP 스트림 URL 제공
- ✅ **사물 인식**: AI 객체 탐지 결과 수집
- ✅ **WebSocket 실시간 통신**: 양방향 실시간 데이터 전송
- ✅ **웹 대시보드**: 실시간 모니터링 및 제어 UI

### 기술 스택

**백엔드:**
- 🐍 Python 3.8+
- 🌶️ Flask (웹 프레임워크)
- 🔌 Flask-SocketIO (WebSocket 통신)
- 📡 PySerial (STM32 통신)
- 📊 Pydantic (데이터 검증)

**프론트엔드 (React 연동):**
- ⚛️ React.js
- 🔌 Socket.IO Client
- 📈 Chart.js (데이터 시각화)
- 🎨 CSS3 (스타일링)

## 🏗️ 시스템 아키텍처

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React.js      │    │   Flask API     │    │   STM32F103     │
│   Frontend      │◄──►│   Backend       │◄──►│   MCU           │
│                 │    │                 │    │                 │
│ - Dashboard     │    │ - REST API      │    │ - Motor Control │
│ - Controls      │    │ - WebSocket     │    │ - Sensors       │
│ - Monitoring    │    │ - Serial Comm   │    │ - Servo         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         └──────────────►│   Database      │◄─────────────┘
                        │   (Future)      │
                        │                 │
                        │ - Robot Data    │
                        │ - Command Log   │
                        │ - User Info     │
                        └─────────────────┘
```

### 통신 프로토콜

1. **React ↔ Flask**: HTTP REST API + WebSocket
2. **Flask ↔ STM32**: Serial/Bluetooth 통신
3. **실시간 업데이트**: WebSocket을 통한 양방향 통신

## ⚙️ 설치 및 설정

### 1. 환경 요구사항

```bash
Python 3.8+
pip 또는 uv (패키지 관리)
STM32F103RCT6 (하드웨어)
```

### 2. 의존성 설치

```bash
# pip 사용시
pip install -r requirements.txt

# uv 사용시 (권장)
uv pip install -r requirements.txt
```

### 3. 환경 변수 설정

```bash
# .env 파일 생성
cp env.example .env

# 환경 변수 편집
nano .env
```

### 4. 서버 실행

```bash
# 개발 모드
python app.py

# 또는 uv 사용
uv run app.py

# 프로덕션 모드
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 app:app
```

## 🔐 관리자 계정

### 기본 관리자 계정
시스템이 처음 실행될 때 자동으로 생성되는 기본 관리자 계정입니다.

```
🔑 관리자 계정 정보
├── 사용자명: admin
├── 비밀번호: admin123
├── 이메일: admin@twinklebot.com
└── 권한: administrator
```

⚠️ **보안 주의사항**: 실제 운영 환경에서는 반드시 비밀번호를 변경하세요!

### 로그인 방법

#### 1. API를 통한 로그인
```bash
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

**응답:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
      "username": "admin",
      "email": "admin@twinklebot.com",
      "role": "administrator"
    }
  }
}
```

#### 2. React 앱에서 로그인
```javascript
const login = async (username, password) => {
  const response = await fetch('http://localhost:5000/api/v1/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ username, password }),
  });
  
  const data = await response.json();
  if (data.success) {
    localStorage.setItem('token', data.data.token);
    return data.data.user;
  }
  throw new Error(data.error);
};
```

### 인증이 필요한 API 사용

토큰을 받은 후 다른 API 호출 시 헤더에 포함:

```bash
curl -X GET http://localhost:5000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 비밀번호 변경

```bash
curl -X POST http://localhost:5000/api/v1/auth/change-password \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "admin123",
    "new_password": "new_secure_password"
  }'
```

## 🔧 API 엔드포인트

### 🔐 인증 API

| Method | Endpoint | 설명 | 인증 필요 |
|--------|----------|------|-----------|
| `POST` | `/api/v1/auth/login` | 로그인 | ❌ |
| `GET` | `/api/v1/auth/me` | 현재 사용자 정보 | ✅ |
| `POST` | `/api/v1/auth/change-password` | 비밀번호 변경 | ✅ |
| `GET` | `/api/v1/auth/users` | 사용자 목록 (관리자만) | ✅ |

### 🤖 로봇 관리

| Method | Endpoint | 설명 |
|--------|----------|------|
| `GET` | `/api/v1/robots` | 모든 로봇 목록 조회 |
| `GET` | `/api/v1/robots/{robot_id}` | 특정 로봇 정보 조회 |
| `POST` | `/api/v1/robots/{robot_id}/status` | 로봇 상태 업데이트 |

#### 로봇 목록 조회 예시

```bash
curl -X GET http://localhost:5000/api/v1/robots
```

**응답:**
```json
{
  "success": true,
  "data": [
    {
      "robot_id": "001",
      "name": "Twinkle Bot #001",
      "status": "online",
      "battery": 87,
      "temperature": 24.5,
      "humidity": 45,
      "wifi_signal": -45,
      "bluetooth_status": "connected",
      "stm32_status": "normal",
      "location": "서울시 강남구",
      "last_access": "2024-01-15T10:30:00",
      "software_version": "v2.1.0",
      "hardware_version": "v1.5.2"
    }
  ],
  "count": 1
}
```

### 🎮 로봇 제어

| Method | Endpoint | 설명 |
|--------|----------|------|
| `POST` | `/api/v1/robots/{robot_id}/commands` | 로봇 명령 전송 |
| `POST` | `/api/v1/robots/{robot_id}/bluetooth/connect` | 블루투스 연결 |
| `POST` | `/api/v1/robots/{robot_id}/bluetooth/disconnect` | 블루투스 해제 |
| `POST` | `/api/v1/robots/{robot_id}/bluetooth/send` | 블루투스 명령 전송 |

#### 로봇 명령 전송 예시

```bash
curl -X POST http://localhost:5000/api/v1/robots/001/commands \
  -H "Content-Type: application/json" \
  -d '{
    "command": "move_forward",
    "parameters": {
      "speed": 50,
      "distance": 100
    }
  }'
```

### 📹 카메라 & 센서

| Method | Endpoint | 설명 |
|--------|----------|------|
| `GET` | `/api/v1/robots/{robot_id}/camera/stream_url` | 카메라 스트림 URL |
| `POST` | `/api/v1/robots/{robot_id}/object-detections` | 객체 탐지 결과 |
| `POST` | `/api/v1/robots/{robot_id}/logs` | 로봇 로그 전송 |

### 💻 시스템 모니터링

| Method | Endpoint | 설명 |
|--------|----------|------|
| `GET` | `/api/v1/system/status` | 서버 시스템 상태 |
| `GET` | `/` | API 상태 확인 |

## 📡 WebSocket 이벤트

### 클라이언트 → 서버

| 이벤트 | 설명 | 데이터 |
|--------|------|-------|
| `connect` | 서버 연결 | - |
| `join_robot_room` | 로봇 모니터링 룸 참여 | `{robot_id: "001"}` |
| `leave_robot_room` | 로봇 모니터링 룸 나가기 | `{robot_id: "001"}` |

### 서버 → 클라이언트

| 이벤트 | 설명 | 데이터 |
|--------|------|-------|
| `connected` | 연결 성공 | `{message: "Connected"}` |
| `robot_status_update` | 로봇 상태 업데이트 | `{robot_id, status}` |
| `robot_command` | 로봇 명령 전송 | `{robot_id, command}` |
| `object_detection_update` | 객체 탐지 업데이트 | `{robot_id, detections}` |

### React에서 WebSocket 사용 예시

```javascript
import io from 'socket.io-client';

const socket = io('http://localhost:5000');

// 연결
socket.on('connect', () => {
  console.log('서버에 연결됨');
  
  // 로봇 모니터링 룸 참여
  socket.emit('join_robot_room', { robot_id: '001' });
});

// 로봇 상태 업데이트 수신
socket.on('robot_status_update', (data) => {
  console.log('로봇 상태 업데이트:', data);
  // React state 업데이트
  setRobotStatus(data.status);
});

// 객체 탐지 업데이트 수신
socket.on('object_detection_update', (data) => {
  console.log('객체 탐지:', data.detections);
  // 화면에 탐지 결과 표시
  setDetections(data.detections);
});
```

## 🎮 프론트엔드 연동

### React 컴포넌트 구조

```
src/
├── components/
│   ├── Dashboard.jsx          # 메인 대시보드
│   ├── RobotCard.jsx         # 로봇 상태 카드
│   ├── ControlPanel.jsx      # 제어 패널
│   ├── VideoStream.jsx       # 비디오 스트림
│   └── Charts.jsx            # 데이터 차트
├── hooks/
│   ├── useSocket.js          # WebSocket 훅
│   ├── useRobots.js          # 로봇 데이터 훅
│   └── useCommands.js        # 명령 전송 훅
├── services/
│   ├── api.js                # API 호출 함수
│   └── websocket.js          # WebSocket 관리
└── utils/
    ├── constants.js          # 상수 정의
    └── helpers.js            # 유틸리티 함수
```

### API 호출 예시 (React)

```javascript
// services/api.js
const API_BASE = 'http://localhost:5000/api/v1';

export const robotApi = {
  // 로봇 목록 조회
  getRobots: async () => {
    const response = await fetch(`${API_BASE}/robots`);
    return response.json();
  },
  
  // 로봇 명령 전송
  sendCommand: async (robotId, command, parameters = {}) => {
    const response = await fetch(`${API_BASE}/robots/${robotId}/commands`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ command, parameters }),
    });
    return response.json();
  },
  
  // 로봇 상태 업데이트
  updateStatus: async (robotId, status) => {
    const response = await fetch(`${API_BASE}/robots/${robotId}/status`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(status),
    });
    return response.json();
  }
};
```

### React 훅 사용 예시

```javascript
// hooks/useRobots.js
import { useState, useEffect } from 'react';
import { robotApi } from '../services/api';

export const useRobots = () => {
  const [robots, setRobots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const loadRobots = async () => {
      try {
        setLoading(true);
        const data = await robotApi.getRobots();
        if (data.success) {
          setRobots(data.data);
        } else {
          setError(data.error);
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadRobots();
    
    // 주기적 업데이트
    const interval = setInterval(loadRobots, 10000);
    return () => clearInterval(interval);
  }, []);

  return { robots, loading, error, setRobots };
};
```

## 🔌 STM32 통신

### 지원 명령어

| 명령어 | 설명 | 매개변수 |
|--------|------|----------|
| `MOVE_FWD` | 전진 | `SPD`: 속도, `DIST`: 거리(옵션) |
| `MOVE_BWD` | 후진 | `SPD`: 속도, `DIST`: 거리(옵션) |
| `TURN_L` | 좌회전 | `ANGLE`: 각도, `SPD`: 속도 |
| `TURN_R` | 우회전 | `ANGLE`: 각도, `SPD`: 속도 |
| `STOP` | 정지 | - |
| `EMG_STOP` | 긴급정지 | - |
| `SET_SRV` | 서보 각도 설정 | `ANGLE`: 각도 |
| `GET_STS` | 상태 요청 | - |

### 통신 프로토콜

**명령 형식:**
```
COMMAND:PARAM1=VALUE1:PARAM2=VALUE2\n
```

**응답 형식:**
```
STATUS:battery:temperature:left_speed:right_speed:servo_angle:distance:moving:error\n
SENSOR:type:value\n
ACK:command\n
ERROR:code:message\n
```

### STM32 연결 예시

```python
from stm32_communication import STM32Communication

# STM32 통신 객체 생성
stm32 = STM32Communication()

# 상태 콜백 설정
def status_callback(status):
    print(f"배터리: {status.battery_level}%")
    print(f"온도: {status.temperature}°C")

stm32.set_status_callback(status_callback)

# 연결
if stm32.connect():
    # 전진 명령
    stm32.move_forward(speed=50, distance=100)
    
    # 서보 각도 설정
    stm32.set_servo_angle(90)
    
    # 상태 요청
    stm32.request_status()
    
    # 연결 해제
    stm32.disconnect()
```

## 📊 모니터링 대시보드

### 웹 대시보드 기능

- 🔄 **실시간 모니터링**: 로봇 상태 실시간 업데이트
- 📊 **데이터 시각화**: 배터리, 온도 차트
- 🎮 **원격 제어**: 웹에서 직접 로봇 제어
- 📹 **비디오 스트림**: 로봇 카메라 실시간 영상
- 🚨 **알림 시스템**: 배터리 부족, 오류 상황 알림

### 접속 방법

1. **백엔드 서버 실행 후**
2. **브라우저에서 접속**: `http://localhost:5000/templates/dashboard.html`
3. **React 앱에서 연동**: Socket.IO 클라이언트 사용

### 대시보드 컴포넌트

- **로봇 상태 카드**: 각 로봇의 실시간 상태 표시
- **제어 패널**: 방향키, 정지 버튼
- **차트**: 배터리, 온도 추이 그래프
- **연결 상태**: WebSocket 연결 상태 표시

## 🧪 테스트

### API 테스트 실행

```bash
# 전체 API 테스트
python test_api.py

# 특정 테스트 실행
python -c "
from test_api import test_get_robots
test_get_robots()
"
```

### 테스트 항목

- ✅ 서버 연결 테스트
- ✅ 로봇 목록 조회
- ✅ 로봇 상태 업데이트
- ✅ 명령 전송
- ✅ 카메라 스트림
- ✅ 객체 탐지
- ✅ 시스템 상태

### cURL로 API 테스트

```bash
# 로봇 목록 조회
curl http://localhost:5000/api/v1/robots

# 로봇 명령 전송
curl -X POST http://localhost:5000/api/v1/robots/001/commands \
  -H "Content-Type: application/json" \
  -d '{"command": "move_forward", "parameters": {"speed": 50}}'

# 로봇 상태 업데이트
curl -X POST http://localhost:5000/api/v1/robots/001/status \
  -H "Content-Type: application/json" \
  -d '{"battery": 75, "temperature": 25.0}'
```

## 📚 사용 예시

### 1. 기본 로봇 제어

```python
import requests

BASE_URL = "http://localhost:5000/api/v1"

# 로봇 목록 조회
response = requests.get(f"{BASE_URL}/robots")
robots = response.json()

# 첫 번째 로봇에 전진 명령
robot_id = robots['data'][0]['robot_id']
command_data = {
    "command": "move_forward",
    "parameters": {"speed": 50, "distance": 100}
}

response = requests.post(
    f"{BASE_URL}/robots/{robot_id}/commands",
    json=command_data
)
```

### 2. React에서 실시간 모니터링

```jsx
import React, { useState, useEffect } from 'react';
import io from 'socket.io-client';

const RobotMonitor = () => {
  const [robots, setRobots] = useState([]);
  const [socket, setSocket] = useState(null);

  useEffect(() => {
    // WebSocket 연결
    const newSocket = io('http://localhost:5000');
    setSocket(newSocket);

    // 로봇 상태 업데이트 수신
    newSocket.on('robot_status_update', (data) => {
      setRobots(prev => 
        prev.map(robot => 
          robot.robot_id === data.robot_id 
            ? { ...robot, ...data.status }
            : robot
        )
      );
    });

    return () => newSocket.close();
  }, []);

  const sendCommand = (robotId, command) => {
    fetch(`http://localhost:5000/api/v1/robots/${robotId}/commands`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ command, parameters: {} })
    });
  };

  return (
    <div>
      {robots.map(robot => (
        <div key={robot.robot_id}>
          <h3>{robot.name}</h3>
          <p>배터리: {robot.battery}%</p>
          <p>상태: {robot.status}</p>
          <button onClick={() => sendCommand(robot.robot_id, 'move_forward')}>
            전진
          </button>
        </div>
      ))}
    </div>
  );
};
```

### 3. STM32 하드웨어 연동

```python
from stm32_communication import STM32Communication, STM32Status
import time

# STM32 통신 설정
stm32 = STM32Communication(port='COM3', baudrate=115200)

def on_status_update(status: STM32Status):
    """STM32 상태 업데이트 콜백"""
    print(f"배터리: {status.battery_level}%")
    print(f"온도: {status.temperature}°C")
    print(f"거리센서: {status.distance_sensor}cm")
    
    # API 서버로 상태 전송
    import requests
    requests.post(
        'http://localhost:5000/api/v1/robots/001/status',
        json={
            'battery': status.battery_level,
            'temperature': status.temperature,
            'stm32_status': 'normal' if status.error_code == 0 else 'error'
        }
    )

# 콜백 등록 및 연결
stm32.set_status_callback(on_status_update)

if stm32.connect():
    try:
        # 주기적 상태 요청
        while True:
            stm32.request_status()
            time.sleep(5)
    finally:
        stm32.disconnect()
```

## 🔧 환경 설정

### 개발 환경

```bash
# 가상환경 생성 (uv 사용)
uv venv
source .venv/bin/activate  # Linux/Mac
# 또는
.venv\Scripts\activate     # Windows

# 의존성 설치
uv pip install -r requirements.txt

# 개발 서버 실행
uv run app.py
```

### 프로덕션 환경

```bash
# Gunicorn 설치
pip install gunicorn

# 프로덕션 서버 실행
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 app:app

# 또는 Docker 사용
docker build -t twinkle-bot-backend .
docker run -p 5000:5000 twinkle-bot-backend
```

### 환경 변수 (.env)

```bash
# Flask 설정
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# 서버 설정
HOST=0.0.0.0
PORT=5000
DEBUG=True

# 로봇 설정
ROBOT_HEARTBEAT_INTERVAL=30
ROBOT_TIMEOUT=300
MAX_ROBOTS=100

# CORS 설정
CORS_ORIGINS=http://localhost:3000,http://localhost:8080
```

## 🚀 배포

### Docker를 이용한 배포

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--worker-class", "eventlet", "-w", "1", "--bind", "0.0.0.0:5000", "app:app"]
```

### Nginx 프록시 설정

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /socket.io/ {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 📝 라이센스

MIT License

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 지원

문제가 발생하거나 질문이 있으시면 이슈를 등록해 주세요.

- **이슈 트래커**: [GitHub Issues](https://github.com/your-repo/issues)
- **문서**: [API 문서](http://localhost:5000/api/docs)
- **대시보드**: [웹 대시보드](http://localhost:5000/templates/dashboard.html)

---

**Made with ❤️ for 4W Robot Monitoring System**
