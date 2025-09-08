// star612 프로젝트 AI 설정 파일
export const AI_CONFIG = {
  // OpenAI 설정
  openai: {
    organization: 'org-star612', // OpenAI Organization ID (선택사항)
    project: 'proj-star612',    // OpenAI Project ID (선택사항)
    defaultModel: 'gpt-4o-mini', // 기본 모델
    models: [
      'gpt-4o-mini',
      'gpt-4o',
      'gpt-4-turbo',
      'gpt-3.5-turbo'
    ],
    maxTokens: 1000,
    temperature: 0.7
  },
  
  // Google Gemini 설정
  gemini: {
    defaultModel: 'gemini-2.0-flash',
    models: [
      'gemini-2.0-flash',
      'gemini-2.0-flash-exp',
      'gemini-1.5-flash',
      'gemini-1.5-pro'
    ],
    maxOutputTokens: 1000,
    temperature: 0.7
  },
  
  // 프로젝트 공통 설정
  project: {
    name: 'star612',
    version: '1.0.0',
    environment: process.env.NODE_ENV || 'development',
    rateLimit: {
      minIntervalMs: 4000, // 최소 요청 간격 (4초)
      maxRetries: 5,       // 최대 재시도 횟수
      backoffMultiplier: 2 // 지수 백오프 배수
    }
  }
};

// 환경 변수에서 설정 로드
export const getEnvConfig = () => {
  return {
    openai: {
      apiKey: process.env.REACT_APP_OPENAI_API_KEY,
      organization: process.env.REACT_APP_OPENAI_ORGANIZATION || AI_CONFIG.openai.organization,
      project: process.env.REACT_APP_OPENAI_PROJECT || AI_CONFIG.openai.project
    },
    gemini: {
      apiKey: process.env.REACT_APP_GEMINI_API_KEY
    }
  };
};

// API 키 유효성 검증
export const validateApiKey = (apiKey, aiType) => {
  if (!apiKey || apiKey.trim() === '') {
    return { valid: false, error: 'API 키를 입력해주세요.' };
  }
  
  if (aiType === 'openai') {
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

export default AI_CONFIG;
