# 언어학습 앱 REST API 구현 가이드

## 개요

이 문서는 언어학습 앱에 외부에서 사용 가능한 REST API를 추가하는 방법을 설명합니다. 외부 개발자들이 AI 학습 기능을 쉽게 통합할 수 있도록 하는 API입니다.

## 구현된 기능

### 🚀 핵심 API 서비스
- **AI 채팅 API**: ChatGPT, Gemini, Ollama를 통한 대화
- **AI 테스트 API**: 학습자 수준 평가 및 테스트
- **발음 평가 API**: 오디오 파일을 통한 발음 정확도 측정
- **학습 통계 API**: 일일/주간/월간 학습 진행 상황
- **사용자 관리 API**: 프로필, 목표, 히스토리 관리
- **실시간 스트리밍**: 학습 진행 상황 실시간 모니터링
- **웹훅 지원**: 이벤트 기반 알림 시스템

### 🔧 개발 도구
- **API 테스트 페이지**: 웹 기반 API 테스트 인터페이스
- **사용 예제**: 다양한 프로그래밍 언어별 예제 코드
- **상세 문서**: API 엔드포인트별 상세 스펙
- **에러 처리**: 표준화된 에러 코드 및 메시지

## 파일 구조

```
src/services/api/
├── restApiService.js          # 핵심 REST API 서비스 클래스
├── apiExamples.js             # API 사용 예제 및 테스트 코드
└── API_DOCUMENTATION.md       # 상세 API 문서

src/components/
└── ApiTestPage.js             # API 테스트 웹 페이지
```

## 빠른 시작

### 1. API 서비스 초기화

```javascript
import RestApiService from './services/api/restApiService';

// API 서비스 인스턴스 생성
const apiService = new RestApiService('https://your-domain.com');

// API 키 설정
apiService.setApiKey('your-api-key-here');
```

### 2. 기본 AI 채팅

```javascript
// AI와의 대화 시작
const response = await apiService.sendMessage('Hello, how are you?', {
  ai: 'chatgpt',
  model: 'gpt-4o-mini',
  situation: 'casual',
  character: 'friendly',
  outputLength: '100'
});

console.log('AI 응답:', response.content);
```

### 3. AI 테스트 시작

```javascript
// AI 테스트 시작
const test = await apiService.startAITest('Travel Conversation', {
  ai: 'chatgpt',
  model: 'gpt-4o-mini',
  difficulty: 'intermediate'
});

console.log('테스트 세션:', test.sessionId);
```

### 4. 발음 평가

```javascript
// 발음 평가
const evaluation = await apiService.evaluatePronunciation(
  audioFile, 
  'Hello world',
  {
    languageCode: 'english',
    evaluationType: 'pronunciation'
  }
);

console.log('발음 점수:', evaluation.score);
```

## 주요 API 엔드포인트

### AI 채팅
- `POST /api/aiChat` - AI와의 대화
- `POST /api/aiTest/start` - AI 테스트 시작

### 학습 관리
- `GET /api/learning/progress/{userId}` - 학습 진행 상황
- `GET /api/learning/daily/{userId}` - 일일 통계
- `GET /api/learning/weekly/{userId}` - 주간 통계
- `POST /api/learning/session` - 학습 세션 생성

### 사용자 관리
- `GET /api/user/{userId}/profile` - 사용자 프로필
- `PUT /api/user/{userId}/profile` - 프로필 업데이트
- `POST /api/user/{userId}/goals` - 학습 목표 설정

### 시스템 정보
- `GET /api/models` - 사용 가능한 AI 모델
- `POST /api/ai/status` - AI 서비스 상태 확인

## 지원하는 AI 서비스

### 🤖 ChatGPT (OpenAI)
- **모델**: gpt-4o-mini, gpt-4o, gpt-4-turbo, gpt-3.5-turbo
- **기능**: 채팅, 완성, 코드 생성, 분석
- **특징**: 높은 품질의 응답, 다양한 용도 지원

### 🌟 Google Gemini
- **모델**: gemini-2.0-flash, gemini-1.5-pro
- **기능**: 멀티모달 입력, 창의적 텍스트 생성
- **특징**: 빠른 응답, 비용 효율적

### 🦙 Ollama (Llama)
- **모델**: llama3.2, llama3.1, codellama
- **기능**: 로컬 실행, 오프라인 사용
- **특징**: 개인정보 보호, 커스터마이징 가능

## 인증 및 보안

### API 키 인증
```http
Authorization: Bearer your-api-key-here
```

### 레이트 리밋
- **무료 계정**: 분당 60회 요청
- **프리미엄 계정**: 분당 300회 요청
- **엔터프라이즈 계정**: 분당 1000회 요청

### 보안 기능
- HTTPS 필수
- API 키 기반 인증
- 요청 로깅 및 모니터링
- IP 기반 접근 제한 (선택사항)

## 에러 처리

### 표준 에러 응답
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "에러 메시지",
    "details": { ... }
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 주요 에러 코드
- `INVALID_API_KEY` (401) - 유효하지 않은 API 키
- `RATE_LIMIT_EXCEEDED` (429) - 요청 한도 초과
- `INVALID_REQUEST` (400) - 잘못된 요청
- `RESOURCE_NOT_FOUND` (404) - 리소스를 찾을 수 없음
- `INTERNAL_ERROR` (500) - 서버 내부 오류

## 웹훅 시스템

### 지원 이벤트
- `learning_completed` - 학습 세션 완료
- `goal_achieved` - 학습 목표 달성
- `streak_updated` - 연속 학습 업데이트
- `score_improved` - 점수 향상

### 웹훅 등록
```javascript
const webhook = await apiService.registerWebhook('user123', 'https://your-app.com/webhook', [
  'learning_completed',
  'goal_achieved'
]);
```

## 실시간 스트리밍

### Server-Sent Events (SSE)
```javascript
const eventSource = await apiService.streamLearningStats('user123', (data) => {
  console.log('실시간 업데이트:', data);
  
  switch (data.event) {
    case 'learning_completed':
      console.log('학습 완료:', data.details);
      break;
    case 'goal_achieved':
      console.log('목표 달성:', data.details);
      break;
  }
});
```

## 사용 예제

### JavaScript (Node.js)
```javascript
const RestApiService = require('./restApiService');

const api = new RestApiService('https://your-domain.com');
api.setApiKey('your-api-key');

// AI 채팅
const response = await api.sendMessage('Hello', {
  ai: 'chatgpt',
  model: 'gpt-4o-mini'
});

console.log(response.data.content);
```

### Python
```python
import requests

base_url = 'https://your-domain.com'
api_key = 'your-api-key'

headers = {
    'Authorization': f'Bearer {api_key}',
    'Content-Type': 'application/json'
}

response = requests.post(
    f'{base_url}/api/aiChat',
    headers=headers,
    json={
        'menu': 'chat',
        'messages': [{'role': 'user', 'content': 'Hello'}],
        'ai': 'chatgpt'
    }
)

print(response.json()['data']['content'])
```

### cURL
```bash
curl -X POST https://your-domain.com/api/aiChat \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "menu": "chat",
    "messages": [{"role": "user", "content": "Hello"}],
    "ai": "chatgpt"
  }'
```

## API 테스트

### 웹 테스트 페이지
`/api-test` 경로에서 웹 기반 API 테스트 인터페이스를 사용할 수 있습니다.

### 기능
- 개별 API 엔드포인트 테스트
- 일괄 테스트 실행
- 커스텀 요청 테스트
- 실시간 결과 확인
- 결과 내보내기 (JSON)

## 성능 최적화

### 클라이언트 측 최적화
- 요청 캐싱
- 배치 처리
- 연결 풀링
- 지수 백오프 재시도

### 서버 측 최적화
- 응답 압축
- CDN 활용
- 데이터베이스 인덱싱
- 비동기 처리

## 모니터링 및 로깅

### API 사용량 추적
- 요청 수, 응답 시간, 에러율
- 사용자별 사용량 통계
- API 엔드포인트별 성능 지표

### 로그 시스템
- 구조화된 JSON 로그
- 에러 추적 및 알림
- 성능 병목 지점 식별

## 배포 및 운영

### 환경 설정
```bash
# 환경 변수 설정
export API_BASE_URL=https://your-domain.com
export API_SECRET_KEY=your-secret-key
export DATABASE_URL=your-database-url
export REDIS_URL=your-redis-url
```

### Docker 배포
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
EXPOSE 3000
CMD ["npm", "start"]
```

### Kubernetes 배포
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: language-learning-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: language-learning-api
  template:
    metadata:
      labels:
        app: language-learning-api
    spec:
      containers:
      - name: api
        image: your-registry/language-learning-api:latest
        ports:
        - containerPort: 3000
        env:
        - name: API_SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: secret-key
```

## 확장 계획

### 단기 계획 (1-3개월)
- [ ] GraphQL API 지원 추가
- [ ] WebSocket 실시간 통신
- [ ] API 버전 관리 시스템
- [ ] 사용자 권한 관리

### 중기 계획 (3-6개월)
- [ ] 마이크로서비스 아키텍처 전환
- [ ] API 게이트웨이 도입
- [ ] 고급 분석 및 리포팅
- [ ] 다국어 지원 확장

### 장기 계획 (6개월 이상)
- [ ] AI 모델 성능 최적화
- [ ] 머신러닝 기반 개인화
- [ ] 블록체인 기반 인증
- [ ] 엣지 컴퓨팅 지원

## 문제 해결

### 일반적인 문제들

#### 1. API 키 인증 실패
```bash
# API 키 확인
curl -H "Authorization: Bearer your-api-key" \
     https://your-domain.com/api/ai/status
```

#### 2. 레이트 리밋 초과
```javascript
// 재시도 로직 구현
const retryWithBackoff = async (fn, maxRetries = 3) => {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await fn();
    } catch (error) {
      if (error.message.includes('429') && i < maxRetries - 1) {
        await new Promise(resolve => setTimeout(resolve, Math.pow(2, i) * 1000));
        continue;
      }
      throw error;
    }
  }
};
```

#### 3. 네트워크 타임아웃
```javascript
// 타임아웃 설정
const response = await fetch(url, {
  method: 'POST',
  headers: headers,
  body: JSON.stringify(data),
  signal: AbortSignal.timeout(30000) // 30초 타임아웃
});
```

## 지원 및 문의

### 개발자 리소스
- **API 문서**: `/api/docs`
- **테스트 페이지**: `/api-test`
- **GitHub**: https://github.com/your-org/language-learning-api
- **이슈 트래커**: GitHub Issues

### 연락처
- **기술 지원**: tech-support@your-domain.com
- **API 지원**: api-support@your-domain.com
- **비즈니스 문의**: business@your-domain.com

### 커뮤니티
- **Discord**: https://discord.gg/your-community
- **Slack**: https://your-community.slack.com
- **포럼**: https://community.your-domain.com

## 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

## 기여하기

프로젝트에 기여하고 싶으시다면 다음 단계를 따르세요:

1. 이 저장소를 포크합니다
2. 새로운 기능 브랜치를 생성합니다 (`git checkout -b feature/amazing-feature`)
3. 변경사항을 커밋합니다 (`git commit -m 'Add amazing feature'`)
4. 브랜치에 푸시합니다 (`git push origin feature/amazing-feature`)
5. Pull Request를 생성합니다

## 변경 이력

| 버전 | 날짜 | 변경사항 |
|------|------|----------|
| 1.0.0 | 2024-01-01 | 초기 REST API 구현 |
| 1.1.0 | 2024-01-15 | 웹훅 시스템 추가 |
| 1.2.0 | 2024-02-01 | 실시간 스트리밍 추가 |
| 1.3.0 | 2024-02-15 | API 테스트 페이지 추가 |

---

**참고**: 이 문서는 지속적으로 업데이트됩니다. 최신 정보는 [GitHub 저장소](https://github.com/your-org/language-learning-api)를 확인하세요.
