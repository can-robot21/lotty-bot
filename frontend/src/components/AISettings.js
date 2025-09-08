import React, { useState, useEffect } from 'react';
import aiServiceManager from '../services/ai/aiServiceManager';
import { validateApiKey } from '../config/ai-config';

const AISettings = () => {
    const [openaiKey, setOpenaiKey] = useState('');
    const [geminiKey, setGeminiKey] = useState('');
    const [currentProvider, setCurrentProvider] = useState('openai');
    const [status, setStatus] = useState({});
    const [message, setMessage] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    useEffect(() => {
        loadSettings();
        updateStatus();
    }, []);

    const loadSettings = () => {
        const status = aiServiceManager.getStatus();
        setStatus(status);
        setCurrentProvider(status.currentProvider);
    };

    const updateStatus = () => {
        const status = aiServiceManager.getStatus();
        setStatus(status);
    };

    const handleSaveOpenAIKey = async () => {
        if (!openaiKey.trim()) {
            setMessage('OpenAI API 키를 입력해주세요.');
            return;
        }

        try {
            setIsLoading(true);
            aiServiceManager.setApiKey('openai', openaiKey.trim());
            setOpenaiKey('');
            setMessage('OpenAI API 키가 성공적으로 저장되었습니다.');
            updateStatus();
        } catch (error) {
            setMessage(`오류: ${error.message}`);
        } finally {
            setIsLoading(false);
        }
    };

    const handleSaveGeminiKey = async () => {
        if (!geminiKey.trim()) {
            setMessage('Gemini API 키를 입력해주세요.');
            return;
        }

        try {
            setIsLoading(true);
            aiServiceManager.setApiKey('gemini', geminiKey.trim());
            setGeminiKey('');
            setMessage('Gemini API 키가 성공적으로 저장되었습니다.');
            updateStatus();
        } catch (error) {
            setMessage(`오류: ${error.message}`);
        } finally {
            setIsLoading(false);
        }
    };

    const handleRemoveKey = (provider) => {
        try {
            aiServiceManager.removeApiKey(provider);
            setMessage(`${provider === 'openai' ? 'OpenAI' : 'Gemini'} API 키가 제거되었습니다.`);
            updateStatus();
        } catch (error) {
            setMessage(`오류: ${error.message}`);
        }
    };

    const handleProviderChange = (provider) => {
        try {
            aiServiceManager.setProvider(provider);
            setCurrentProvider(provider);
            setMessage(`AI 제공자가 ${provider === 'openai' ? 'OpenAI' : 'Gemini'}로 변경되었습니다.`);
            updateStatus();
        } catch (error) {
            setMessage(`오류: ${error.message}`);
        }
    };

    const testConnection = async (provider) => {
        try {
            setIsLoading(true);
            const response = await aiServiceManager.requestAIResponse({
                input: '안녕하세요. 간단한 인사말을 해주세요.',
                provider: provider
            });
            setMessage(`${provider === 'openai' ? 'OpenAI' : 'Gemini'} 연결 테스트 성공: ${response.text}`);
        } catch (error) {
            setMessage(`${provider === 'openai' ? 'OpenAI' : 'Gemini'} 연결 테스트 실패: ${error.message}`);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="max-w-4xl mx-auto p-6 space-y-6">
            <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-gray-800 mb-6">AI 서비스 설정</h2>
                
                {/* 상태 표시 */}
                <div className="mb-6 p-4 bg-gray-50 rounded-lg">
                    <h3 className="text-lg font-semibold text-gray-700 mb-3">현재 상태</h3>
                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <span className="font-medium">OpenAI:</span>
                            <span className={`ml-2 px-2 py-1 rounded text-sm ${
                                status.apiKeys?.openai ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                            }`}>
                                {status.apiKeys?.openai ? '연결됨' : '연결 안됨'}
                            </span>
                        </div>
                        <div>
                            <span className="font-medium">Gemini:</span>
                            <span className={`ml-2 px-2 py-1 rounded text-sm ${
                                status.apiKeys?.gemini ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                            }`}>
                                {status.apiKeys?.gemini ? '연결됨' : '연결 안됨'}
                            </span>
                        </div>
                        <div>
                            <span className="font-medium">현재 제공자:</span>
                            <span className="ml-2 px-2 py-1 bg-blue-100 text-blue-800 rounded text-sm">
                                {currentProvider === 'openai' ? 'OpenAI ChatGPT' : 'Google Gemini'}
                            </span>
                        </div>
                        <div>
                            <span className="font-medium">처리 상태:</span>
                            <span className={`ml-2 px-2 py-1 rounded text-sm ${
                                status.isProcessing ? 'bg-yellow-100 text-yellow-800' : 'bg-green-100 text-green-800'
                            }`}>
                                {status.isProcessing ? '처리 중' : '대기 중'}
                            </span>
                        </div>
                    </div>
                </div>

                {/* OpenAI 설정 */}
                <div className="mb-6 p-4 border border-gray-200 rounded-lg">
                    <h3 className="text-lg font-semibold text-gray-700 mb-3">OpenAI ChatGPT 설정</h3>
                    <div className="space-y-3">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                API 키 (sk-로 시작)
                            </label>
                            <input
                                type="password"
                                value={openaiKey}
                                onChange={(e) => setOpenaiKey(e.target.value)}
                                placeholder="sk-1234567890abcdef..."
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>
                        <div className="flex space-x-2">
                            <button
                                onClick={handleSaveOpenAIKey}
                                disabled={isLoading || !openaiKey.trim()}
                                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
                            >
                                {isLoading ? '저장 중...' : 'API 키 저장'}
                            </button>
                            {status.apiKeys?.openai && (
                                <>
                                    <button
                                        onClick={() => testConnection('openai')}
                                        disabled={isLoading}
                                        className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
                                    >
                                        연결 테스트
                                    </button>
                                    <button
                                        onClick={() => handleRemoveKey('openai')}
                                        className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
                                    >
                                        키 제거
                                    </button>
                                </>
                            )}
                        </div>
                    </div>
                </div>

                {/* Gemini 설정 */}
                <div className="mb-6 p-4 border border-gray-200 rounded-lg">
                    <h3 className="text-lg font-semibold text-gray-700 mb-3">Google Gemini 설정</h3>
                    <div className="space-y-3">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                API 키 (AIza로 시작)
                            </label>
                            <input
                                type="password"
                                value={geminiKey}
                                onChange={(e) => setGeminiKey(e.target.value)}
                                placeholder="AIzaSy1234567890abcdef..."
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>
                        <div className="flex space-x-2">
                            <button
                                onClick={handleSaveGeminiKey}
                                disabled={isLoading || !geminiKey.trim()}
                                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
                            >
                                {isLoading ? '저장 중...' : 'API 키 저장'}
                            </button>
                            {status.apiKeys?.gemini && (
                                <>
                                    <button
                                        onClick={() => testConnection('gemini')}
                                        disabled={isLoading}
                                        className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
                                    >
                                        연결 테스트
                                    </button>
                                    <button
                                        onClick={() => handleRemoveKey('gemini')}
                                        className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
                                    >
                                        키 제거
                                    </button>
                                </>
                            )}
                        </div>
                    </div>
                </div>

                {/* AI 제공자 선택 */}
                {status.availableProviders && status.availableProviders.length > 0 && (
                    <div className="mb-6 p-4 border border-gray-200 rounded-lg">
                        <h3 className="text-lg font-semibold text-gray-700 mb-3">AI 제공자 선택</h3>
                        <div className="space-y-2">
                            {status.availableProviders.map(provider => (
                                <label key={provider.id} className="flex items-center space-x-3">
                                    <input
                                        type="radio"
                                        name="provider"
                                        value={provider.id}
                                        checked={currentProvider === provider.id}
                                        onChange={() => handleProviderChange(provider.id)}
                                        className="text-blue-600 focus:ring-blue-500"
                                    />
                                    <span className="text-sm font-medium text-gray-700">
                                        {provider.name} ({provider.defaultModel})
                                    </span>
                                </label>
                            ))}
                        </div>
                    </div>
                )}

                {/* 메시지 표시 */}
                {message && (
                    <div className={`p-4 rounded-lg ${
                        message.includes('성공') || message.includes('테스트 성공') 
                            ? 'bg-green-100 text-green-800' 
                            : message.includes('오류') 
                                ? 'bg-red-100 text-red-800' 
                                : 'bg-blue-100 text-blue-800'
                    }`}>
                        {message}
                    </div>
                )}

                {/* 도움말 */}
                <div className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                    <h4 className="text-sm font-semibold text-yellow-800 mb-2">💡 API 키 발급 방법</h4>
                    <div className="text-sm text-yellow-700 space-y-1">
                        <p><strong>OpenAI:</strong> <a href="https://platform.openai.com/api-keys" target="_blank" rel="noopener noreferrer" className="underline">OpenAI Platform</a>에서 API 키 발급</p>
                        <p><strong>Gemini:</strong> <a href="https://makersuite.google.com/app/apikey" target="_blank" rel="noopener noreferrer" className="underline">Google AI Studio</a>에서 API 키 발급</p>
                        <p className="mt-2 text-xs">⚠️ API 키는 안전하게 보관하고, 공개되지 않도록 주의하세요.</p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default AISettings;
