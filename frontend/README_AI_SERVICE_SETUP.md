# 🤖 AI 서비스 설정 및 사용 가이드

## 📋 개요

이 프로젝트는 OpenAI ChatGPT와 Google Gemini 두 가지 AI 서비스를 통합하여 사용할 수 있는 시스템입니다.

## 🚀 빠른 시작

### 1. 환경 변수 설정

프로젝트 루트에 `.env` 파일을 생성하고 다음 내용을 추가하세요:

```bash
# OpenAI API 설정
REACT_APP_OPENAI_API_KEY=sk-your-openai-api-key-here
REACT_APP_OPENAI_ORGANIZATION=org-your-organization-id
REACT_APP_OPENAI_PROJECT=proj-your-project-id

# Google Gemini API 설정  
REACT_APP_GEMINI_API_KEY=AIza-your-gemini-api-key-here

# 환경 설정
REACT_APP_NODE_ENV=development
REACT_APP_API_BASE_URL=http://localhost:5000
```

### 2. API 키 발급

#### OpenAI API 키
1. [OpenAI Platform](https://platform.openai.com/api-keys) 접속
2. "Create new secret key" 클릭
3. 생성된 키를 복사 (sk-로 시작)
4. `.env` 파일의 `REACT_APP_OPENAI_API_KEY`에 입력

#### Google Gemini API 키
1. [Google AI Studio](https://makersuite.google.com/app/apikey) 접속
2. "Create API Key" 클릭
3. 생성된 키를 복사 (AIza로 시작)
4. `.env` 파일의 `REACT_APP_GEMINI_API_KEY`에 입력

### 3. 애플리케이션 실행

```bash
cd frontend
npm install
npm start
```

## 🎯 주요 기능

### AI 설정 관리 (`/ai-settings`)
- OpenAI 및 Gemini API 키 설정
- API 키 유효성 검증
- 연결 테스트
- AI 제공자 선택

### AI 채팅 (`/ai-chat`)
- 실시간 AI 대화
- 다중 AI 제공자 지원
- 토큰 사용량 추적
- 오류 처리 및 재시도

## 🔧 기술적 구현

### AI 서비스 매니저
```javascript
import aiServiceManager from '../services/ai/aiServiceManager';

// AI 응답 요청
const response = await aiServiceManager.requestAIResponse({
    input: '사용자 입력',
    provider: 'openai', // 또는 'gemini'
    model: 'gpt-4o-mini' // 선택사항
});
```

### API 키 유효성 검증
```javascript
import { validateApiKey } from '../config/ai-config';

const validation = validateApiKey(apiKey, 'openai');
if (!validation.valid) {
    console.error(validation.error);
}
```

## 📊 지원 모델

### OpenAI
- `gpt-4o-mini` (기본값)
- `gpt-4o`
- `gpt-4-turbo`
- `gpt-3.5-turbo`

### Google Gemini
- `gemini-2.0-flash` (기본값)
- `gemini-2.0-flash-exp`
- `gemini-1.5-flash`
- `gemini-1.5-pro`

## 🛡️ 보안 및 오류 처리

### 레이트 리밋 관리
- 클라이언트 측 요청 간격 제한 (4초)
- 서버 응답 기반 지능적 재시도
- 지수 백오프 및 연속 실패 페널티

### 오류 처리
- 401: API 키 인증 실패
- 403: 권한 부족
- 429: 레이트 리밋 초과
- 5xx: 서버 오류

## 🔍 문제 해결

### 일반적인 문제

#### 1. "API 키가 설정되지 않았습니다"
- `.env` 파일이 올바른 위치에 있는지 확인
- 환경 변수 이름이 `REACT_APP_`으로 시작하는지 확인
- 애플리케이션을 재시작했는지 확인

#### 2. "OpenAI API 키는 'sk-'로 시작해야 합니다"
- OpenAI API 키를 사용하고 있는지 확인
- Google API 키를 OpenAI에 사용하지 않았는지 확인

#### 3. "Google Gemini API 키는 'AIza'로 시작해야 합니다"
- Gemini API 키를 사용하고 있는지 확인
- OpenAI API 키를 Gemini에 사용하지 않았는지 확인

#### 4. "레이트 리밋: X초 후 다시 시도해주세요"
- API 요청 간격을 늘려주세요
- 잠시 후 다시 시도해주세요

### 디버깅

브라우저 개발자 도구의 콘솔에서 다음 정보를 확인할 수 있습니다:
- API 요청/응답 로그
- 오류 메시지
- 레이트 리밋 상태
- 토큰 사용량

## 📈 성능 최적화

### 모델 선택
- **빠른 응답**: `gpt-4o-mini`, `gemini-2.0-flash`
- **고품질 응답**: `gpt-4o`, `gemini-1.5-pro`
- **비용 효율성**: `gpt-3.5-turbo`, `gemini-1.5-flash`

### 요청 최적화
- 명확하고 구체적인 프롬프트 작성
- 불필요한 컨텍스트 제거
- 적절한 `max_tokens` 설정

## 🔗 관련 문서

- [OpenAI API 문서](https://platform.openai.com/docs)
- [Google Gemini API 문서](https://ai.google.dev/docs)
- [프로젝트 README](../README.md)
- [레이트 리밋 개선사항](README_RATE_LIMIT_IMPROVEMENTS.md)

## 📞 지원

문제가 발생하거나 추가 도움이 필요한 경우:
1. 이 문서의 문제 해결 섹션 확인
2. 브라우저 콘솔 로그 확인
3. GitHub Issues에 문제 보고

---

**⚠️ 주의사항**: API 키는 민감한 정보입니다. 절대 공개 저장소에 커밋하지 마시고, 안전하게 보관하세요.
