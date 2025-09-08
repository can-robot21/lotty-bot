import React, { useState, useEffect, useRef } from 'react';
import aiServiceManager from '../services/ai/aiServiceManager';

const AIChat = () => {
    const [messages, setMessages] = useState([]);
    const [inputText, setInputText] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [selectedProvider, setSelectedProvider] = useState('');
    const [availableProviders, setAvailableProviders] = useState([]);
    const messagesEndRef = useRef(null);

    useEffect(() => {
        loadProviders();
        scrollToBottom();
    }, []);

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const loadProviders = () => {
        const providers = aiServiceManager.getAvailableProviders();
        setAvailableProviders(providers);
        
        if (providers.length > 0) {
            setSelectedProvider(providers[0].id);
        }
    };

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    const handleSendMessage = async () => {
        if (!inputText.trim() || !selectedProvider) return;

        const userMessage = {
            id: Date.now(),
            text: inputText,
            sender: 'user',
            timestamp: new Date().toLocaleTimeString()
        };

        setMessages(prev => [...prev, userMessage]);
        setInputText('');
        setIsLoading(true);

        try {
            const response = await aiServiceManager.requestAIResponse({
                input: inputText,
                provider: selectedProvider
            });

            const aiMessage = {
                id: Date.now() + 1,
                text: response.text,
                sender: 'ai',
                provider: response.provider,
                model: response.model,
                timestamp: new Date().toLocaleTimeString(),
                usage: response.usage
            };

            setMessages(prev => [...prev, aiMessage]);

        } catch (error) {
            const errorMessage = {
                id: Date.now() + 1,
                text: `오류: ${error.message}`,
                sender: 'error',
                timestamp: new Date().toLocaleTimeString()
            };

            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };

    const clearChat = () => {
        setMessages([]);
    };

    const getProviderDisplayName = (providerId) => {
        const provider = availableProviders.find(p => p.id === providerId);
        return provider ? provider.name : providerId;
    };

    return (
        <div className="max-w-4xl mx-auto p-6">
            <div className="bg-white rounded-lg shadow-md">
                {/* 헤더 */}
                <div className="border-b border-gray-200 p-4">
                    <div className="flex justify-between items-center">
                        <h2 className="text-xl font-bold text-gray-800">AI 채팅</h2>
                        <div className="flex items-center space-x-4">
                            {/* AI 제공자 선택 */}
                            <div className="flex items-center space-x-2">
                                <label className="text-sm font-medium text-gray-700">AI:</label>
                                <select
                                    value={selectedProvider}
                                    onChange={(e) => setSelectedProvider(e.target.value)}
                                    className="px-3 py-1 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                                >
                                    {availableProviders.map(provider => (
                                        <option key={provider.id} value={provider.id}>
                                            {provider.name}
                                        </option>
                                    ))}
                                </select>
                            </div>
                            
                            <button
                                onClick={clearChat}
                                className="px-3 py-1 bg-gray-500 text-white text-sm rounded-md hover:bg-gray-600 transition"
                            >
                                채팅 지우기
                            </button>
                        </div>
                    </div>
                    
                    {/* 상태 표시 */}
                    <div className="mt-2 text-sm text-gray-600">
                        {availableProviders.length === 0 ? (
                            <span className="text-red-600">⚠️ API 키가 설정되지 않았습니다. AI 설정에서 API 키를 입력해주세요.</span>
                        ) : (
                            <span className="text-green-600">✅ {getProviderDisplayName(selectedProvider)} 연결됨</span>
                        )}
                    </div>
                </div>

                {/* 메시지 영역 */}
                <div className="h-96 overflow-y-auto p-4 space-y-4">
                    {messages.length === 0 ? (
                        <div className="text-center text-gray-500 py-8">
                            <p>AI와 대화를 시작해보세요!</p>
                            <p className="text-sm mt-1">질문이나 요청사항을 입력하면 AI가 답변해드립니다.</p>
                        </div>
                    ) : (
                        messages.map(message => (
                            <div
                                key={message.id}
                                className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
                            >
                                <div
                                    className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                                        message.sender === 'user'
                                            ? 'bg-blue-500 text-white'
                                            : message.sender === 'error'
                                            ? 'bg-red-100 text-red-800'
                                            : 'bg-gray-100 text-gray-800'
                                    }`}
                                >
                                    <div className="text-sm">{message.text}</div>
                                    
                                    {/* AI 메시지 정보 */}
                                    {message.sender === 'ai' && (
                                        <div className="mt-2 text-xs opacity-75">
                                            <div>{message.provider} • {message.model}</div>
                                            {message.usage && (
                                                <div>
                                                    토큰: {message.usage.input_tokens} + {message.usage.output_tokens} = {message.usage.total_tokens}
                                                </div>
                                            )}
                                        </div>
                                    )}
                                    
                                    <div className="text-xs opacity-75 mt-1">
                                        {message.timestamp}
                                    </div>
                                </div>
                            </div>
                        ))
                    )}
                    
                    {/* 로딩 표시 */}
                    {isLoading && (
                        <div className="flex justify-start">
                            <div className="bg-gray-100 text-gray-800 px-4 py-2 rounded-lg">
                                <div className="flex items-center space-x-2">
                                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-gray-600"></div>
                                    <span className="text-sm">AI가 응답을 생성하고 있습니다...</span>
                                </div>
                            </div>
                        </div>
                    )}
                    
                    <div ref={messagesEndRef} />
                </div>

                {/* 입력 영역 */}
                <div className="border-t border-gray-200 p-4">
                    <div className="flex space-x-2">
                        <textarea
                            value={inputText}
                            onChange={(e) => setInputText(e.target.value)}
                            onKeyPress={handleKeyPress}
                            placeholder="메시지를 입력하세요... (Enter로 전송, Shift+Enter로 줄바꿈)"
                            className="flex-1 px-3 py-2 border border-gray-300 rounded-md resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
                            rows="2"
                            disabled={isLoading || availableProviders.length === 0}
                        />
                        <button
                            onClick={handleSendMessage}
                            disabled={isLoading || !inputText.trim() || availableProviders.length === 0}
                            className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition"
                        >
                            전송
                        </button>
                    </div>
                    
                    {availableProviders.length === 0 && (
                        <div className="mt-2 text-sm text-red-600">
                            AI 서비스를 사용하려면 먼저 API 키를 설정해주세요.
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default AIChat;
