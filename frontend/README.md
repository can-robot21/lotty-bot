# Twinkle Bot 2 - Local Dashboard

## 프로젝트 개요
Twinkle Bot 2의 로컬 대시보드는 블루투스/USB를 통한 기기 연결, 실시간 카메라 모니터링, AI 영어학습, 그리고 카메라 이미지 분석을 통한 지도 생성 및 경로 계획을 제공하는 종합 관리 시스템입니다.

## 주요 기능

### 1. 로컬 기기 제어
- **블루투스/USB 연결**: 다양한 연결 방식을 통한 기기 연결
- **4W 메카넘 제어**: 방향 제어, 속도 조절, 제자리 회전
- **실시간 모니터링**: 연결된 기기의 상태 및 센서 데이터 실시간 확인

### 2. 카메라 시스템
- **실시간 스트리밍**: 웹캠을 통한 실시간 영상 모니터링
- **방향 제어**: 전면/후면 카메라 전환 (후면은 개발 예정)
- **이미지 분석**: AI 기반 이미지 분석을 통한 지도 생성

### 3. AI 영어학습
- **다양한 AI 엔진**: ChatGPT, Gemini 지원
- **상황별 학습**: 레스토랑, 쇼핑, 여행, 비즈니스, 일상 상황별 대화
- **캐릭터 기반 학습**: 로봇, 고양이, 강아지, 곰돌이 캐릭터 선택

### 4. 지도 및 경로 관리
- **2D 격자 지도**: Canvas 기반 실시간 지도 렌더링
- **경로 계획**: 사용자 정의 경로 생성 및 관리
- **위치 추적**: 실시간 위치 업데이트 및 기록

## 카메라 이미지 분석 시스템

### 분석 대상
- **지도 데이터**: 방 구조, 장애물, 통행 가능 경로
- **사물 인식**: 가구, 장비, 장애물의 위치 및 크기
- **인물 감지**: 사람의 위치, 움직임, 행동 패턴
- **공간 특성**: 방의 크기, 형태, 용도 분류

### 분석 결과 활용
- **자동 지도 생성**: 카메라 데이터를 기반으로 한 실시간 지도 업데이트
- **경로 최적화**: 장애물을 피한 최적 경로 자동 계산
- **공간 분석**: 방의 효율적인 활용 방안 제안
- **보안 모니터링**: 비정상적인 움직임 감지 및 알림

## 데이터베이스 구조

### 로컬 DB (SQLite 3.44+)

#### 1. 지도 데이터 테이블
```sql
-- 지도 기본 정보
CREATE TABLE maps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    width INTEGER NOT NULL,  -- 격자 너비
    height INTEGER NOT NULL, -- 격자 높이
    grid_size REAL NOT NULL, -- 격자 크기 (cm)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 격자 셀 데이터
CREATE TABLE grid_cells (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    map_id INTEGER NOT NULL,
    x INTEGER NOT NULL,
    y INTEGER NOT NULL,
    cell_type TEXT NOT NULL, -- 'free', 'obstacle', 'wall', 'door', 'window'
    confidence REAL DEFAULT 1.0, -- AI 분석 신뢰도
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (map_id) REFERENCES maps(id),
    UNIQUE(map_id, x, y)
);

-- 장애물 정보
CREATE TABLE obstacles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    map_id INTEGER NOT NULL,
    x INTEGER NOT NULL,
    y INTEGER NOT NULL,
    width INTEGER NOT NULL,
    height INTEGER NOT NULL,
    type TEXT NOT NULL, -- 'furniture', 'equipment', 'temporary'
    description TEXT,
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (map_id) REFERENCES maps(id)
);

-- 경로 정보
CREATE TABLE paths (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    map_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    path_type TEXT NOT NULL, -- 'patrol', 'cleaning', 'custom'
    waypoints TEXT NOT NULL, -- JSON 형태의 경로점들
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (map_id) REFERENCES maps(id)
);
```

#### 2. 카메라 분석 데이터 테이블
```sql
-- 카메라 세션
CREATE TABLE camera_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_name TEXT NOT NULL,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    camera_direction TEXT NOT NULL, -- 'front', 'back'
    analysis_status TEXT DEFAULT 'active' -- 'active', 'completed', 'error'
);

-- 이미지 분석 결과
CREATE TABLE image_analysis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    image_data BLOB, -- 압축된 이미지 데이터
    analysis_result TEXT NOT NULL, -- JSON 형태의 분석 결과
    confidence_score REAL DEFAULT 0.0,
    detected_objects TEXT, -- JSON 형태의 감지된 객체들
    FOREIGN KEY (session_id) REFERENCES camera_sessions(id)
);

-- 감지된 객체
CREATE TABLE detected_objects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    object_type TEXT NOT NULL, -- 'person', 'furniture', 'equipment'
    x INTEGER NOT NULL,
    y INTEGER NOT NULL,
    width INTEGER NOT NULL,
    height INTEGER NOT NULL,
    confidence REAL DEFAULT 0.0,
    properties TEXT, -- JSON 형태의 추가 속성
    FOREIGN KEY (analysis_id) REFERENCES image_analysis(id)
);
```

#### 3. 기기 제어 데이터 테이블
```sql
-- 기기 연결 기록
CREATE TABLE device_connections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id TEXT NOT NULL,
    connection_type TEXT NOT NULL, -- 'bluetooth', 'usb'
    connection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    disconnection_time TIMESTAMP,
    status TEXT DEFAULT 'connected' -- 'connected', 'disconnected', 'error'
);

-- 명령 실행 기록
CREATE TABLE command_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id TEXT NOT NULL,
    command TEXT NOT NULL,
    parameters TEXT, -- JSON 형태의 파라미터
    execution_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'executed' -- 'executed', 'failed', 'timeout'
);
```

## REST API 설계

### 1. 지도 관리 API
```
GET    /api/maps              - 지도 목록 조회
POST   /api/maps              - 새 지도 생성
GET    /api/maps/:id          - 특정 지도 조회
PUT    /api/maps/:id          - 지도 정보 수정
DELETE /api/maps/:id          - 지도 삭제

GET    /api/maps/:id/grid     - 격자 데이터 조회
PUT    /api/maps/:id/grid     - 격자 데이터 업데이트

GET    /api/maps/:id/obstacles - 장애물 목록 조회
POST   /api/maps/:id/obstacles - 장애물 추가
PUT    /api/maps/:id/obstacles/:obstacle_id - 장애물 수정
DELETE /api/maps/:id/obstacles/:obstacle_id - 장애물 삭제
```

### 2. 경로 관리 API
```
GET    /api/maps/:id/paths    - 경로 목록 조회
POST   /api/maps/:id/paths    - 새 경로 생성
GET    /api/paths/:id         - 특정 경로 조회
PUT    /api/paths/:id         - 경로 수정
DELETE /api/paths/:id         - 경로 삭제

POST   /api/paths/:id/optimize - 경로 최적화 실행
POST   /api/paths/:id/execute  - 경로 실행
```

### 3. 카메라 분석 API
```
GET    /api/camera/sessions   - 카메라 세션 목록
POST   /api/camera/sessions   - 새 세션 시작
PUT    /api/camera/sessions/:id/end - 세션 종료

GET    /api/camera/sessions/:id/analysis - 분석 결과 조회
POST   /api/camera/analyze    - 실시간 이미지 분석
GET    /api/camera/objects    - 감지된 객체 목록
```

### 4. 기기 제어 API
```
GET    /api/devices           - 연결된 기기 목록
POST   /api/devices/connect   - 기기 연결
DELETE /api/devices/:id/disconnect - 기기 연결 해제

POST   /api/devices/:id/command - 명령 실행
GET    /api/devices/:id/status - 기기 상태 조회
```

## 개발 계획

### Phase 1: 로컬 시스템 구축 (현재)
- [x] 기본 UI/UX 구현
- [x] 블루투스/USB 연결
- [x] 카메라 스트리밍
- [x] 기기 제어 인터페이스
- [x] AI 영어학습 (ChatGPT/Gemini)
- [x] 레이트 리밋 처리 및 에러 핸들링
- [x] 토큰 사용량 추적
- [ ] SQLite 로컬 DB 연동
- [ ] 카메라 이미지 분석 툴
- [ ] Canvas 기반 지도 렌더링

### Phase 2: 클라우드 연동 (개발 예정)
- [ ] REST API 서버 구축
- [ ] 클라우드 DB 연동
- [ ] 실시간 동기화
- [ ] 다중 사용자 지원

### Phase 3: 안드로이드 앱 전환 (개발 예정)
- [ ] React Native 앱 개발
- [ ] SQLite 스키마 마이그레이션
- [ ] 블루투스 통신 최적화
- [ ] 터치 인터페이스 최적화

## AI API 레이트 리밋 처리

### 개선된 에러 처리 및 재시도 로직
- **클라이언트 측 레이트 리밋**: 4초 간격으로 요청 제한
- **지수 백오프 재시도**: 429 오류 시 최대 5회 자동 재시도
- **서버 제안 대기시간**: Retry-After 헤더 자동 적용
- **연속 실패 페널티**: 연속 429 오류 시 추가 대기시간 적용

### 지원하는 AI 서비스
- **OpenAI ChatGPT**: gpt-4o-mini, gpt-4o, gpt-4-turbo, gpt-3.5-turbo
- **Google Gemini**: Gemini 2.0 Flash
- **자동 모델 선택**: 권한 가능한 모델 자동 감지
- **Organization/Project 헤더**: OpenAI 계정 설정 지원

### 에러 메시지 및 사용자 가이드
- **상세한 오류 설명**: 401, 403, 429, 5xx 오류별 구체적 안내
- **해결 방법 제시**: 각 오류 상황별 해결 가이드 제공
- **실시간 상태 표시**: AI 연결 상태 및 처리 진행률 표시
- **토큰 사용량 추적**: 입력/출력 토큰 누적 사용량 모니터링

## 기술 스택

### Frontend
- **React 18**: 최신 React 기능 활용
- **Tailwind CSS**: 반응형 UI 디자인
- **Canvas API**: 2D 지도 렌더링
- **WebRTC**: 실시간 카메라 스트리밍

### Backend (로컬)
- **SQLite 3.44+**: 로컬 데이터 저장
- **IndexedDB**: 브라우저 환경 대용량 데이터
- **Web Workers**: 이미지 분석 백그라운드 처리

### Backend (클라우드 - 개발 예정)
- **Node.js/Express**: REST API 서버
- **PostgreSQL**: 클라우드 데이터베이스
- **Redis**: 실시간 데이터 캐싱
- **WebSocket**: 실시간 통신

## 설치 및 실행

### 필수 요구사항
- Node.js 18.0+
- Chrome/Edge/Opera (블루투스 API 지원)
- 웹캠 또는 카메라 장치

### 설치
```bash
npm install
```

### 실행
```bash
npm start
```

### 빌드
```bash
npm run build
```

## 라이선스
MIT License

## 기여
프로젝트에 기여하고 싶으시다면 Pull Request를 보내주세요.

## 🚀 star612 프로젝트 설정

### 환경 변수 설정

프로젝트 루트에 `.env` 파일을 생성하고 다음 내용을 추가하세요:

```env
# OpenAI API 설정
REACT_APP_OPENAI_API_KEY=sk-your-openai-api-key-here
REACT_APP_OPENAI_ORGANIZATION=org-your-organization-id-here
REACT_APP_OPENAI_PROJECT=proj-your-project-id-here

# Google Gemini API 설정
REACT_APP_GEMINI_API_KEY=AIza-your-gemini-api-key-here

# 프로젝트 설정
REACT_APP_PROJECT_NAME=star612
REACT_APP_PROJECT_VERSION=1.0.0
REACT_APP_ENVIRONMENT=development

# API 레이트 리밋 설정
REACT_APP_MIN_AI_INTERVAL_MS=4000
REACT_APP_MAX_RETRIES=5
REACT_APP_BACKOFF_MULTIPLIER=2
```

### API 키 발급 및 설정

#### OpenAI API 키
1. [OpenAI Platform](https://platform.openai.com/account/api-keys) 접속
2. "Create new secret key" 클릭
3. 키 이름 입력 (예: "star612-project")
4. 생성된 키를 복사하여 `.env` 파일에 입력
5. **중요**: OpenAI API 키는 반드시 `sk-`로 시작해야 함

#### Google Gemini API 키
1. [Google AI Studio](https://makersuite.google.com/app/apikey) 접속
2. "Create API Key" 클릭
3. 생성된 키를 복사하여 `.env` 파일에 입력
4. **중요**: Gemini API 키는 `AIza`로 시작해야 함

### 현재 401 오류 해결 방법

**오류**: `"Incorrect API key provided: AIzaSyBL...Vzn0"`

**원인**: Google API 키를 OpenAI ChatGPT에 사용하려고 시도

**해결 방법**:
1. 올바른 OpenAI API 키 발급 (`sk-`로 시작)
2. `.env` 파일에 올바른 키 입력
3. 애플리케이션 재시작
4. 설정에서 API 키 재입력

## ✅ star612 프로젝트 설정 완료

### 구현된 기능

#### 1. AI 서비스 통합
- **OpenAI ChatGPT**: `gpt-4o-mini`, `gpt-4o`, `gpt-4-turbo`, `gpt-3.5-turbo` 모델 지원
- **Google Gemini**: `gemini-2.0-flash`, `gemini-2.0-flash-exp`, `gemini-1.5-flash`, `gemini-1.5-pro` 모델 지원
- **자동 AI 타입 감지**: API 키 형식에 따른 자동 서비스 선택

#### 2. 고급 설정 관리
- **Organization/Project 헤더**: OpenAI 계정별 설정 지원
- **모델별 설정**: AI 서비스별 최적 모델 자동 선택
- **설정 저장/로드**: LocalStorage를 통한 설정 지속성

#### 3. 강화된 오류 처리
- **API 키 유효성 검증**: 서비스별 키 형식 자동 검증
- **레이트 리밋 관리**: 클라이언트 측 요청 간격 제한 (4초)
- **지능형 재시도**: 지수 백오프 및 연속 실패 패널티
- **사용자 친화적 오류 메시지**: 한국어 가이드 및 해결 방법 제시

#### 4. 프로젝트별 설정
- **star612 전용 설정**: `src/config/ai-config.js`
- **환경 변수 지원**: `.env` 파일을 통한 설정 관리
- **개발/운영 환경 분리**: 환경별 설정 자동 로드

### 사용 방법

1. **API 키 설정**
   - OpenAI: `sk-`로 시작하는 키 입력
   - Gemini: `AIza`로 시작하는 키 입력

2. **모델 선택**
   - ChatGPT: 설정에서 원하는 모델 선택
   - Gemini: 설정에서 원하는 모델 선택

3. **고급 설정** (OpenAI만)
   - Organization ID: `org-...` 형식
   - Project ID: `proj_...` 형식

4. **설정 저장**
   - "API 키 저장(로컬)": 메모리에 임시 저장
   - "AI 확정": AI 서비스 연결 확인
   - "브라우저 저장": LocalStorage에 영구 저장

### 다음 단계

- [ ] 서버 프록시 구현 (API 키 보안 강화)
- [ ] 고급 모니터링 및 로깅
- [ ] 성능 최적화 및 캐싱
- [ ] 다국어 지원 확장
