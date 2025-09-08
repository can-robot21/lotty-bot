// AI 서비스 통합 관리자
import { requestChatGptResponse } from './chatgptClient';
import { requestGeminiResponse } from './geminiClient';
import { validateApiKey } from '../../config/ai-config';

class AIServiceManager {
    constructor() {
        this.currentProvider = 'openai'; // 기본값
        this.apiKeys = {
            openai: null,
            gemini: null
        };
        this.isProcessing = false;
        this.lastRequestTime = 0;
        this.rateLimitDelay = 4000; // 4초 대기
        
        this.loadApiKeys();
    }

    // API 키 로드 (LocalStorage에서)
    loadApiKeys() {
        try {
            const savedKeys = localStorage.getItem('ai_api_keys');
            if (savedKeys) {
                this.apiKeys = JSON.parse(savedKeys);
            }
        } catch (error) {
            console.error('API 키 로드 실패:', error);
        }
    }

    // API 키 저장
    saveApiKeys() {
        try {
            localStorage.setItem('ai_api_keys', JSON.stringify(this.apiKeys));
        } catch (error) {
            console.error('API 키 저장 실패:', error);
        }
    }

    // API 키 설정
    setApiKey(provider, apiKey) {
        // API 키 유효성 검증
        const validation = validateApiKey(apiKey, provider);
        if (!validation.valid) {
            throw new Error(validation.error);
        }

        this.apiKeys[provider] = apiKey;
        this.saveApiKeys();
        
        console.log(`${provider} API 키가 설정되었습니다.`);
    }

    // API 키 제거
    removeApiKey(provider) {
        this.apiKeys[provider] = null;
        this.saveApiKeys();
        console.log(`${provider} API 키가 제거되었습니다.`);
    }

    // 사용 가능한 AI 제공자 확인
    getAvailableProviders() {
        const providers = [];
        
        if (this.apiKeys.openai) {
            providers.push({
                id: 'openai',
                name: 'OpenAI ChatGPT',
                models: ['gpt-4o-mini', 'gpt-4o', 'gpt-4-turbo', 'gpt-3.5-turbo'],
                defaultModel: 'gpt-4o-mini'
            });
        }
        
        if (this.apiKeys.gemini) {
            providers.push({
                id: 'gemini',
                name: 'Google Gemini',
                models: ['gemini-2.0-flash', 'gemini-2.0-flash-exp', 'gemini-1.5-flash', 'gemini-1.5-pro'],
                defaultModel: 'gemini-2.0-flash'
            });
        }
        
        return providers;
    }

    // AI 응답 요청
    async requestAIResponse({
        input,
        provider = null,
        model = null,
        options = {}
    }) {
        // 레이트 리밋 체크
        const now = Date.now();
        const timeSinceLastRequest = now - this.lastRequestTime;
        
        if (timeSinceLastRequest < this.rateLimitDelay) {
            const waitTime = this.rateLimitDelay - timeSinceLastRequest;
            throw new Error(`레이트 리밋: ${Math.ceil(waitTime / 1000)}초 후 다시 시도해주세요.`);
        }

        // 사용할 AI 제공자 결정
        const targetProvider = provider || this.currentProvider;
        
        if (!this.apiKeys[targetProvider]) {
            throw new Error(`${targetProvider} API 키가 설정되지 않았습니다.`);
        }

        try {
            this.isProcessing = true;
            this.lastRequestTime = now;

            let response;
            
            if (targetProvider === 'openai') {
                response = await requestChatGptResponse({
                    apiKey: this.apiKeys.openai,
                    model: model || 'gpt-4o-mini',
                    input,
                    ...options
                });
            } else if (targetProvider === 'gemini') {
                response = await requestGeminiResponse({
                    apiKey: this.apiKeys.gemini,
                    model: model || 'gemini-2.0-flash',
                    input,
                    ...options
                });
            } else {
                throw new Error(`지원하지 않는 AI 제공자: ${targetProvider}`);
            }

            return {
                provider: targetProvider,
                model: model,
                text: response.text,
                usage: response.usage,
                timestamp: new Date().toISOString()
            };

        } catch (error) {
            console.error(`AI 서비스 오류 (${targetProvider}):`, error);
            
            // 사용자 친화적 오류 메시지 생성
            const userMessage = this.formatErrorMessage(error, targetProvider);
            throw new Error(userMessage);
            
        } finally {
            this.isProcessing = false;
        }
    }

    // 오류 메시지 포맷팅
    formatErrorMessage(error, provider) {
        const status = error.status || 0;
        
        if (status === 401) {
            return `${provider === 'openai' ? 'OpenAI' : 'Gemini'} API 키가 유효하지 않습니다. API 키를 확인해주세요.`;
        } else if (status === 403) {
            return `${provider === 'openai' ? 'OpenAI' : 'Gemini'} API 접근 권한이 없습니다. 계정 설정을 확인해주세요.`;
        } else if (status === 429) {
            return 'API 요청 한도를 초과했습니다. 잠시 후 다시 시도해주세요.';
        } else if (status >= 500) {
            return `${provider === 'openai' ? 'OpenAI' : 'Gemini'} 서버 오류가 발생했습니다. 잠시 후 다시 시도해주세요.`;
        } else {
            return error.message || '알 수 없는 오류가 발생했습니다.';
        }
    }

    // 현재 상태 확인
    getStatus() {
        return {
            isProcessing: this.isProcessing,
            currentProvider: this.currentProvider,
            availableProviders: this.getAvailableProviders(),
            hasApiKeys: Object.values(this.apiKeys).some(key => key !== null)
        };
    }

    // AI 제공자 변경
    setProvider(provider) {
        if (!this.apiKeys[provider]) {
            throw new Error(`${provider} API 키가 설정되지 않았습니다.`);
        }
        
        this.currentProvider = provider;
        console.log(`AI 제공자가 ${provider}로 변경되었습니다.`);
    }
}

// 전역 인스턴스 생성
const aiServiceManager = new AIServiceManager();

export default aiServiceManager;
