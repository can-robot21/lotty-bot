import React from 'react';

const AILearningTab = ({
  selectedAI,
  setSelectedAI,
  selectedSituation,
  setSelectedSituation,
  userInput,
  setUserInput,
  chatHistory,
  outputLength,
  setOutputLength,
  selectedCharacter,
  setSelectedCharacter,
  selectedAIAction,
  setSelectedAIAction,
  isExecutingAI,
  apiKey,
  setApiKey,
  savedApiKey,
  setSavedApiKey,
  aiBusy,
  selectedModel,
  setSelectedModel,
  geminiModel,
  setGeminiModel,
  organization,
  setOrganization,
  project,
  setProject,
  currentConnectedAI,
  tokenUsage,
  voices,
  selectedVoiceUri,
  setSelectedVoiceUri,
  ttsEnabled,
  setTtsEnabled,
  ttsRate,
  setTtsRate,
  isListening,
  handleSendMessage,
  handleApiKeySave,
  handleApiKeyLoad,
  handleApiKeyDelete,
  resetTokenUsage,
  speak,
  startListening,
  stopListening
}) => {
  return (
    <div className="space-y-6">
      {/* AI 설정 패널 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-2xl font-bold mb-4">🤖 AI 영어학습 설정</h2>
        
        {/* AI 선택 */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          <div>
            <h3 className="text-lg font-medium text-gray-700 mb-3">AI 서비스 선택</h3>
            <div className="space-y-3">
              <label className="flex items-center">
                <input
                  type="radio"
                  name="selectedAI"
                  value="chatgpt"
                  checked={selectedAI === 'chatgpt'}
                  onChange={(e) => setSelectedAI(e.target.value)}
                  className="mr-3"
                />
                <span className="text-sm">🤖 ChatGPT (OpenAI)</span>
              </label>
              <label className="flex items-center">
                <input
                  type="radio"
                  name="selectedAI"
                  value="gemini"
                  checked={selectedAI === 'gemini'}
                  onChange={(e) => setSelectedAI(e.target.value)}
                  className="mr-3"
                />
                <span className="text-sm">🌟 Google Gemini</span>
              </label>
            </div>
          </div>

          {/* API 키 입력 */}
          <div>
            <h3 className="text-lg font-medium text-gray-700 mb-3">API 키 설정</h3>
            <div className="space-y-3">
              <input
                type="password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                placeholder={`${selectedAI === 'chatgpt' ? 'OpenAI' : 'Google'} API 키를 입력하세요`}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
              <div className="flex space-x-2">
                <button
                  onClick={handleApiKeySave}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-3 py-2 rounded text-sm font-medium transition"
                >
                  AI 확정
                </button>
                <button
                  onClick={handleApiKeyLoad}
                  className="bg-green-600 hover:bg-green-700 text-white px-3 py-2 rounded text-sm font-medium transition"
                >
                  브라우저에서 불러오기
                </button>
                <button
                  onClick={handleApiKeyDelete}
                  className="bg-red-600 hover:bg-red-700 text-white px-3 py-2 rounded text-sm font-medium transition"
                >
                  삭제
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* AI별 세부 설정 */}
        {selectedAI === 'chatgpt' && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                모델 선택
              </label>
              <select
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="gpt-4o-mini">gpt-4o-mini</option>
                <option value="gpt-4o">gpt-4o</option>
                <option value="gpt-4-turbo">gpt-4-turbo</option>
                <option value="gpt-3.5-turbo">gpt-3.5-turbo</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Organization ID (선택사항)
              </label>
              <input
                type="text"
                value={organization}
                onChange={(e) => setOrganization(e.target.value)}
                placeholder="org-..."
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Project ID (선택사항)
              </label>
              <input
                type="text"
                value={project}
                onChange={(e) => setProject(e.target.value)}
                placeholder="proj-..."
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:border-blue-500"
              />
            </div>
          </div>
        )}

        {selectedAI === 'gemini' && (
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Gemini 모델 선택
            </label>
            <select
              value={geminiModel}
              onChange={(e) => setGeminiModel(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="gemini-2.0-flash">gemini-2.0-flash</option>
              <option value="gemini-2.0-flash-exp">gemini-2.0-flash-exp</option>
              <option value="gemini-1.5-flash">gemini-1.5-flash</option>
              <option value="gemini-1.5-pro">gemini-1.5-pro</option>
            </select>
          </div>
        )}

        {/* AI 연결 상태 및 토큰 사용량 */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* AI 연결 상태 */}
          <div className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg">
            <h4 className="text-sm font-medium text-blue-800 mb-3 flex items-center">
              <span className="mr-2">🔗</span>
              현재 AI 연결 상태
              {aiBusy && (
                <span className="ml-2 inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                  <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-blue-600 mr-1"></div>
                  처리 중
                </span>
              )}
            </h4>
            <div className="text-xs text-blue-700 space-y-2">
              <div className="flex items-center justify-between">
                <span>선택된 AI:</span>
                <span className={`font-medium px-2 py-1 rounded ${
                  selectedAI === 'chatgpt' ? 'bg-blue-100 text-blue-800' : 
                  selectedAI === 'gemini' ? 'bg-purple-100 text-purple-800' : 
                  'bg-gray-100 text-gray-600'
                }`}>
                  {selectedAI === 'chatgpt' ? '🤖 ChatGPT' : 
                   selectedAI === 'gemini' ? '🌟 Gemini' : '없음'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span>연결 상태:</span>
                <span className={`font-medium px-2 py-1 rounded-full text-xs ${
                  currentConnectedAI ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {currentConnectedAI ? '✅ 연결됨' : '❌ 연결 안됨'}
                </span>
              </div>
              {currentConnectedAI === 'chatgpt' && (
                <div className="flex items-center justify-between">
                  <span>선택된 모델:</span>
                  <span className="font-medium bg-blue-100 text-blue-800 px-2 py-1 rounded text-xs">
                    {selectedModel}
                  </span>
                </div>
              )}
              {currentConnectedAI === 'gemini' && (
                <div className="flex items-center justify-between">
                  <span>모델:</span>
                  <span className="font-medium bg-purple-100 text-purple-800 px-2 py-1 rounded text-xs">
                    {geminiModel}
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* 토큰 사용량 */}
          <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
            <h4 className="text-sm font-medium text-green-800 mb-2">📊 토큰 사용량</h4>
            <div className="text-xs text-green-700 space-y-1">
              <p>• 총 토큰: <span className="font-medium">{tokenUsage.total.toLocaleString()}</span></p>
              <p>• 입력 토큰: <span className="font-medium">{tokenUsage.input.toLocaleString()}</span></p>
              <p>• 출력 토큰: <span className="font-medium">{tokenUsage.output.toLocaleString()}</span></p>
              <p>• 마지막 초기화: <span className="font-medium">{tokenUsage.lastReset}</span></p>
            </div>
            <button
              onClick={resetTokenUsage}
              className="mt-2 px-2 py-1 text-xs bg-green-600 hover:bg-green-700 text-white rounded transition"
            >
              토큰 사용량 초기화
            </button>
          </div>
        </div>
      </div>

      {/* 학습 설정 패널 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-700 mb-4">학습 설정</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              상황 선택
            </label>
            <select
              value={selectedSituation}
              onChange={(e) => setSelectedSituation(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">상황을 선택하세요</option>
              <option value="casual">일상 대화</option>
              <option value="business">비즈니스</option>
              <option value="travel">여행</option>
              <option value="shopping">쇼핑</option>
              <option value="restaurant">레스토랑</option>
              <option value="hospital">병원</option>
              <option value="school">학교</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              출력 길이
            </label>
            <select
              value={outputLength}
              onChange={(e) => setOutputLength(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="50">짧게 (50자)</option>
              <option value="100">보통 (100자)</option>
              <option value="200">길게 (200자)</option>
              <option value="500">매우 길게 (500자)</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              캐릭터 선택
            </label>
            <select
              value={selectedCharacter}
              onChange={(e) => setSelectedCharacter(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">캐릭터를 선택하세요</option>
              <option value="friendly">친근한</option>
              <option value="professional">전문적인</option>
              <option value="casual">편안한</option>
              <option value="formal">공식적인</option>
            </select>
          </div>
        </div>
      </div>

      {/* 음성 설정 패널 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-700 mb-4">🎤 음성 설정</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* TTS 설정 */}
          <div>
            <h4 className="text-md font-medium text-gray-700 mb-3">음성 출력 (TTS)</h4>
            <div className="space-y-3">
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={ttsEnabled}
                  onChange={(e) => setTtsEnabled(e.target.checked)}
                  className="mr-2"
                />
                <span className="text-sm">음성 출력 활성화</span>
              </label>
              
              {ttsEnabled && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      음성 선택
                    </label>
                    <select
                      value={selectedVoiceUri}
                      onChange={(e) => setSelectedVoiceUri(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    >
                      <option value="">기본 음성</option>
                      {voices.map((voice) => (
                        <option key={voice.voiceURI} value={voice.voiceURI}>
                          {voice.name} ({voice.lang})
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      속도 조절
                    </label>
                    <input
                      type="range"
                      min="0.5"
                      max="2"
                      step="0.1"
                      value={ttsRate}
                      onChange={(e) => setTtsRate(parseFloat(e.target.value))}
                      className="w-full"
                    />
                    <span className="text-sm text-gray-500">{ttsRate}x</span>
                  </div>
                </>
              )}
            </div>
          </div>

          {/* STT 설정 */}
          <div>
            <h4 className="text-md font-medium text-gray-700 mb-3">음성 입력 (STT)</h4>
            <div className="space-y-3">
              <div className="flex space-x-2">
                <button
                  onClick={startListening}
                  disabled={isListening}
                  className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-4 py-2 rounded-md text-sm font-medium transition flex items-center space-x-2"
                >
                  <span>🎤</span>
                  <span>{isListening ? '듣는 중...' : '음성 입력 시작'}</span>
                </button>
                {isListening && (
                  <button
                    onClick={stopListening}
                    className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md text-sm font-medium transition"
                  >
                    정지
                  </button>
                )}
              </div>
              
              <div className="text-xs text-gray-600">
                <p>• 마이크 권한이 필요합니다</p>
                <p>• Chrome, Edge 등 최신 브라우저를 사용하세요</p>
                <p>• 한국어 인식이 가능합니다</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 대화창 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-700 mb-4">💬 영어 학습 대화</h3>
        
        {/* AI 연결 상태 표시 */}
        <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <span className="text-blue-600">🔗</span>
              <span className="text-sm font-medium text-blue-800">
                현재 연결된 AI: {currentConnectedAI ? 
                  (currentConnectedAI === 'chatgpt' ? '🤖 ChatGPT' : '🌟 Gemini') : 
                  '없음'}
              </span>
            </div>
            {aiBusy && (
              <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-blue-600 mr-1"></div>
                AI 응답 중...
              </span>
            )}
          </div>
        </div>

        {/* 채팅 히스토리 */}
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 h-96 overflow-y-auto mb-4">
          {chatHistory.map((message, index) => (
            <div
              key={index}
              className={`mb-3 ${
                message.type === 'user' ? 'text-right' : 'text-left'
              }`}
            >
              <div
                className={`inline-block max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                  message.type === 'user'
                    ? 'bg-blue-500 text-white'
                    : message.type === 'ai'
                    ? 'bg-gray-200 text-gray-800'
                    : 'bg-yellow-100 text-yellow-800'
                }`}
              >
                <div className="text-sm">{message.text}</div>
                <div className="text-xs opacity-75 mt-1">{message.timestamp}</div>
              </div>
            </div>
          ))}
        </div>

        {/* 메시지 입력 */}
        <div className="flex space-x-2">
          <input
            type="text"
            value={userInput}
            onChange={(e) => setUserInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
            placeholder="영어로 메시지를 입력하세요..."
            disabled={aiBusy || !currentConnectedAI}
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
          />
          <button
            onClick={handleSendMessage}
            disabled={aiBusy || !currentConnectedAI || !userInput.trim()}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-6 py-2 rounded-md text-sm font-medium transition disabled:cursor-not-allowed"
          >
            {aiBusy ? '전송 중...' : '전송'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default AILearningTab;
