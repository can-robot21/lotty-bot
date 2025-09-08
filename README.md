# Twinkle Bot 2.0 - 4W Robot Management System

4W 주행키트 + 안드로이드 타블렛PC(앱)로 구성된 로봇의 모니터링 및 원격제어를 위한 통합 관리 시스템입니다.

## 🏗️ 프로젝트 구조

```
twinkle_bot2/
├── frontend/                 # ReactJS 프론트엔드
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── tailwind.config.js
├── backend/                  # Python Flask 백엔드
│   ├── app.py               # 메인 Flask 앱
│   ├── stm32_communication.py # STM32 통신 모듈
│   ├── pyproject.toml
│   └── env.example
├── android_app/              # 안드로이드 타블렛PC 앱
│   ├── app/
│   │   ├── src/main/
│   │   │   ├── java/com/twinklebot/
│   │   │   │   ├── activities/
│   │   │   │   ├── services/
│   │   │   │   └── utils/
│   │   │   ├── res/
│   │   │   └── AndroidManifest.xml
│   │   ├── build.gradle
│   │   └── proguard-rules.pro
│   ├── build.gradle
│   ├── settings.gradle
│   ├── README.md
│   └── DEVELOPMENT_GUIDE.md
├── twinkle_app/              # 웹 기반 대시보드
│   ├── index.html           # 로그인/설정 페이지
│   ├── dashboard.html       # 메인 대시보드
│   ├── auth.js              # 인증 로직
│   ├── android_bridge.js    # 안드로이드 통신 브리지
│   ├── new.js ~ new4.js     # 대시보드 기능 모듈
│   └── README_GEMINI_INTEGRATION.md
└── README.md
```

## 🚀 빠른 시작

### 1. 웹 대시보드 실행

```bash
# twinkle_app 디렉토리의 파일들을 웹 서버에서 호스팅
# 또는 간단한 HTTP 서버 실행
cd twinkle_app
python -m http.server 8080
```

- **URL**: http://localhost:8080
- **로그인**: star612.net@gmail.com / star6120@@

### 2. 백엔드 실행 (Flask + UV)

```bash
cd backend
uv venv
uv pip install -e .
uv run python app.py
```

- **URL**: http://localhost:5000
- **API 문서**: http://localhost:5000/api/v1

### 3. 안드로이드 앱 개발

```bash
cd android_app
# Android Studio에서 프로젝트 열기
# 또는 명령줄 빌드
./gradlew assembleDebug
```

- **개발 환경**: Android Studio Arctic Fox 이상
- **최소 SDK**: API 21 (Android 5.0+)
- **타겟 SDK**: API 33 (Android 13)

## 📋 API 목록

### 로봇 모니터링 API

#### 1. 로봇 목록 조회
```http
GET /api/v1/robots
```

**응답 예시:**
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
      "api_status": "connected",
      "location": "서울시 강남구",
      "last_access": "2024-01-15T14:30:25",
      "software_version": "v2.1.0",
      "hardware_version": "v1.5.2"
    }
  ],
  "count": 1
}
```

### 블루투스 통신 API

#### 1. 블루투스 연결
```http
POST /api/v1/robots/{robot_id}/bluetooth/connect
Content-Type: application/json

{
  "device_address": "00:11:22:33:44:55",
  "device_name": "STM32F103RCT6"
}
```

#### 2. 블루투스 연결 해제
```http
POST /api/v1/robots/{robot_id}/bluetooth/disconnect
```

#### 3. 블루투스 명령 전송
```http
POST /api/v1/robots/{robot_id}/bluetooth/send
Content-Type: application/json

{
  "command": "MOVE_FWD",
  "parameters": {
    "SPD": 50,
    "DIST": 100
  }
}
```

#### 4. 로봇 로그 추가
```http
POST /api/v1/robots/{robot_id}/logs
Content-Type: application/json

{
  "level": "INFO",
  "message": "블루투스 연결 성공"
}
```

#### 2. 특정 로봇 정보 조회
```http
GET /api/v1/robots/{robot_id}
```

#### 3. 로봇 상태 업데이트
```http
POST /api/v1/robots/{robot_id}/status
Content-Type: application/json

{
  "battery": 85,
  "temperature": 25.2,
  "status": "online"
}
```

#### 4. 카메라 스트림 URL 조회
```http
GET /api/v1/robots/{robot_id}/camera/stream_url
```

**응답 예시:**
```json
{
  "success": true,
  "data": {
    "robot_id": "001",
    "stream_url": "rtsp://robot-001.local:8554/stream",
    "stream_type": "rtsp"
  }
}
```

#### 5. 사물 인식 결과 업데이트
```http
POST /api/v1/robots/{robot_id}/object-detections
Content-Type: application/json

{
  "detections": [
    {
      "object": "person",
      "confidence": 0.95,
      "bbox": [100, 100, 200, 300]
    }
  ]
}
```

### 로봇 제어 API

#### 1. 로봇 명령 전송
```http
POST /api/v1/robots/{robot_id}/commands
Content-Type: application/json

{
  "command": "move_forward",
  "parameters": {
    "distance": 100,
    "speed": 0.5
  }
}
```

**지원 명령어:**
- `move_forward`: 전진
- `move_backward`: 후진
- `turn_left`: 좌회전
- `turn_right`: 우회전
- `stop`: 정지
- `restart`: 재시작
- `emergency_stop`: 긴급정지
- `take_photo`: 사진 촬영
- `start_recording`: 녹화 시작
- `stop_recording`: 녹화 중지

### 시스템 모니터링 API

#### 1. 시스템 상태 조회
```http
GET /api/v1/system/status
```

**응답 예시:**
```json
{
  "success": true,
  "data": {
    "cpu_percent": 25.5,
    "memory_percent": 45.2,
    "disk_percent": 30.1,
    "timestamp": "2024-01-15T14:30:25"
  }
}
```

## 🔌 WebSocket 이벤트

### 연결 이벤트
```javascript
// 클라이언트 연결
socket.on('connect', () => {
  console.log('Connected to server');
});

// 로봇 모니터링 룸 참가
socket.emit('join_robot_room', { robot_id: '001' });
```

### 실시간 업데이트 이벤트

#### 1. 로봇 상태 업데이트
```javascript
socket.on('robot_status_update', (data) => {
  console.log('Robot status updated:', data);
  // data: { robot_id, status: { battery, temperature, ... } }
});
```

#### 2. 로봇 명령 수신
```javascript
socket.on('robot_command', (data) => {
  console.log('Command received:', data);
  // data: { robot_id, command: { command, parameters, timestamp } }
});
```

#### 3. 사물 인식 업데이트
```javascript
socket.on('object_detection_update', (data) => {
  console.log('Object detection:', data);
  // data: { robot_id, detections, timestamp }
});
```

## 📱 안드로이드 앱 통신

### WebView ↔ Android Bridge
```javascript
// 웹뷰에서 안드로이드로 명령 전송
connectBluetooth('00:11:22:33:44:55', 'STM32F103RCT6')
  .then(result => console.log('Connected:', result))
  .catch(error => console.error('Error:', error));

// 로봇 제어 명령
moveForward(50, 100)
  .then(() => console.log('Move forward completed'))
  .catch(error => console.error('Error:', error));
```

### STM32 통신 프로토콜
```
# 명령 형식
CMD:PARAM1:PARAM2:...

# 예시
MOVE_FWD:SPD=50:DIST=100
TURN_L:ANGLE=90:SPD=30
STOP
GET_STS

# 응답 형식
STATUS:BAT:TEMP:LEFT_SPD:RIGHT_SPD:SERVO:DIST:MOVING:ERROR
```

## 🛠️ 개발 환경 설정

### 백엔드 (Python + Flask + UV)

#### 1. UV 환경 설정
```bash
cd backend
uv venv
uv pip install -e .
```

#### 2. 개발 서버 실행
```bash
uv run python app.py
```

#### 3. 프로덕션 서버 실행
```bash
uv run gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 웹 대시보드

#### 1. 웹 서버 실행
```bash
cd twinkle_app
python -m http.server 8080
```

#### 2. 브라우저에서 접속
```
http://localhost:8080
```

### 안드로이드 앱 (Android Studio)

#### 1. 프로젝트 열기
```bash
cd android_app
# Android Studio에서 프로젝트 열기
```

#### 2. 의존성 설치
Gradle이 자동으로 의존성을 다운로드합니다.

#### 3. 디버그 빌드
```bash
./gradlew assembleDebug
```

#### 4. 실제 디바이스에서 테스트
- STM32F103RCT6 보드 연결
- 블루투스 페어링
- 앱 설치 및 실행

## 📊 모니터링 기능

### 1. 실시간 상태 모니터링
- **배터리 상태**: 실시간 배터리 잔량 및 충전 상태
- **온도/습도**: 환경 센서 데이터
- **네트워크 상태**: WiFi 신호 강도, 연결 상태
- **하드웨어 상태**: STM32, Bluetooth 연결 상태

### 2. 카메라 모니터링
- **실시간 스트리밍**: RTSP 프로토콜을 통한 실시간 영상
- **사물 인식**: AI 기반 객체 감지 및 분류
- **녹화 기능**: 이벤트 기반 자동 녹화

### 3. 로그 모니터링
- **시스템 로그**: 서버 및 로봇 시스템 로그
- **에러 추적**: 실시간 에러 발생 및 알림
- **성능 모니터링**: CPU, 메모리, 디스크 사용량

## 🎮 원격제어 기능

### 1. 기본 주행 제어
- **전진/후진**: 거리 및 속도 지정 가능
- **좌회전/우회전**: 각도 지정 가능
- **정지**: 즉시 정지 및 안전 모드

### 2. 고급 제어
- **경로 설정**: GPS 좌표 기반 경로 설정
- **자율 주행**: 장애물 회피 및 자동 경로 생성
- **포메이션**: 다중 로봇 협동 제어

### 3. 카메라 제어
- **촬영**: 즉시 사진 촬영
- **녹화**: 시작/중지 제어
- **PTZ**: 팬/틸트/줌 제어

### 4. 시스템 제어
- **재시작**: 소프트웨어 재시작
- **업데이트**: 펌웨어/소프트웨어 업데이트
- **긴급정지**: 모든 동작 즉시 중단

## 🔒 보안 기능

### 1. 인증 및 권한
- **JWT 토큰**: 안전한 API 인증
- **역할 기반 접근**: 관리자/사용자 권한 분리
- **API 키**: 서비스 간 통신 인증

### 2. 데이터 보안
- **HTTPS**: 모든 통신 암호화
- **데이터 암호화**: 민감한 데이터 암호화 저장
- **접근 로그**: 모든 API 접근 기록

## 🚀 배포 가이드

### 1. Docker 배포
```bash
# 백엔드 빌드
docker build -t twinkle-bot-backend ./backend

# 프론트엔드 빌드
docker build -t twinkle-bot-frontend ./frontend

# 실행
docker-compose up -d
```

### 2. 클라우드 배포
- **AWS**: EC2 + RDS + S3
- **Azure**: App Service + Cosmos DB
- **GCP**: Compute Engine + Cloud SQL

## 📝 개발 로드맵

### Phase 1: 기본 기능 (완료)
- [x] 로봇 상태 모니터링
- [x] 기본 원격제어
- [x] 실시간 통신

### Phase 2: 고급 기능 (진행중)
- [ ] AI 기반 사물 인식
- [ ] 자율 주행 알고리즘
- [ ] 다중 로봇 협동

### Phase 3: 확장 기능 (계획)
- [ ] 모바일 앱 개발
- [ ] 클라우드 연동
- [ ] 대시보드 고도화

## 🤝 기여하기

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

## 📞 문의

- **이메일**: star612.net@gmail.com
- **프로젝트**: [GitHub Repository](https://github.com/your-username/twinkle-bot2)

---

**Twinkle Bot 2.0** - 4W Robot Management System 