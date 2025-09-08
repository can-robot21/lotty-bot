# Google Gemini API Integration for English Learning

## 개요
이 프로젝트는 Google Gemini API를 사용하여 영어 학습 채팅 기능을 제공합니다. 사용자가 입력한 메시지에 대해 AI가 영어로 응답하여 영어 학습을 돕습니다.

## 설정 방법

### 1. Google Gemini API 키 발급
1. [Google AI Studio](https://makersuite.google.com/app/apikey)에 접속
2. Google 계정으로 로그인
3. "Create API Key" 버튼 클릭
4. API 키를 복사하여 안전한 곳에 보관

### 2. 대시보드에서 API 키 설정
1. `index.html` 페이지 접속
2. "개발자 설정" 탭 클릭
3. "Google AI API Key" 필드에 발급받은 API 키 입력
4. "API 키 저장 및 대시보드 접속" 버튼 클릭

## 기능 설명

### 영어 학습 채팅
- **위치**: 대시보드 → 영어 학습 섹션
- **기능**: 
  - 영어 또는 한국어로 메시지 입력 가능
  - AI가 영어로 응답하여 영어 학습 지원
  - 한국어 입력 시 영어로 번역 후 응답
  - 교육적이고 격려적인 응답 제공
  - **답변 길이 선택**: 30자, 100자, 200자, 자유 길이 중 선택 가능

### 프롬프트 설정
AI는 다음과 같은 프롬프트로 설정되어 있습니다:
```
You are an English tutor helping a Korean student learn English. 

Please respond in English only, and keep your responses helpful, encouraging, and educational. 
If the student writes in Korean, translate it to English first, then provide a helpful response.

[길이 제약 조건]

Student's message: "[사용자 메시지]"

Please provide a natural, conversational response in English that helps with English learning.
```

**길이 제약 조건**:
- 30자: "Keep your response very brief, around 30 characters maximum."
- 100자: "Keep your response concise, around 100 characters maximum."
- 200자: "Keep your response moderate length, around 200 characters maximum."
- 자유: "You can provide a detailed response as needed."

## API 호출 구조

### 엔드포인트
```
https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent
```

### 요청 형식
```json
{
  "contents": [
    {
      "parts": [
        {
          "text": "프롬프트 내용"
        }
      ]
    }
  ]
}
```

### 응답 형식
```json
{
  "candidates": [
    {
      "content": {
        "parts": [
          {
            "text": "AI 응답 내용"
          }
        ]
      }
    }
  ]
}
```

## 오류 처리

### 일반적인 오류 코드
- **400**: 잘못된 요청 (API 키 확인 필요)
- **403**: 권한 없음 (API 키가 유효하지 않거나 할당량 초과)
- **429**: 요청 한도 초과

### 오류 메시지
- API 키가 설정되지 않은 경우: 대체 응답과 함께 API 키 설정 안내
- API 오류 발생 시: 구체적인 오류 메시지와 해결 방법 제시

## 보안 고려사항

### API 키 관리
- API 키는 로컬 스토리지에 저장 (개발 환경용)
- 실제 운영 환경에서는 서버 측에서 안전하게 관리해야 함
- API 키는 클라이언트 측에서 노출되지 않도록 주의

### 사용량 제한
- Google Gemini API는 월별 사용량 제한이 있음
- 무료 티어와 유료 티어의 제한이 다름
- 사용량 모니터링 필요

## 개발자 정보

### 파일 구조
- `new2.js`: 영어 학습 기능 및 Gemini API 통합
- `new.js`: API 키 관리 및 인증
- `dashboard.html`: 영어 학습 UI

### 주요 함수
- `fetchGeminiResponse()`: Gemini API 호출
- `createEnglishLearningPrompt()`: 영어 학습용 프롬프트 생성 (답변 길이 포함)
- `appendMessage()`: 채팅 메시지 표시
- `sendMessage()`: 메시지 전송 및 AI 응답 처리 (답변 길이 선택 처리)

## 테스트 방법

1. API 키 설정 후 영어 학습 섹션 접속
2. 답변 길이 선택 (30자, 100자, 200자, 자유)
3. 간단한 영어 메시지 입력 (예: "Hello")
4. AI 응답 길이 확인
5. 한국어 메시지 입력 (예: "안녕하세요")
6. 영어 번역 및 응답 길이 확인

## 문제 해결

### API 키가 작동하지 않는 경우
1. API 키가 올바르게 복사되었는지 확인
2. Google AI Studio에서 API 키 상태 확인
3. 할당량 사용량 확인
4. 네트워크 연결 상태 확인

### 응답이 느린 경우
1. 네트워크 연결 상태 확인
2. Gemini API 서버 상태 확인
3. 요청 크기 최적화 고려

## 향후 개선 사항

- [ ] 대화 히스토리 저장
- [ ] 학습 진행 상황 추적
- [ ] 다양한 학습 모드 추가
- [ ] 음성 입력 기능
- [ ] 문법 교정 기능
- [ ] 단어장 기능 