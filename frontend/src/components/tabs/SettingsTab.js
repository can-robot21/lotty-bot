import React from 'react';

const SettingsTab = ({
  logWindowRef,
  addLog,
  resetTokenUsage,
  tokenUsage,
  selectedAI,
  currentConnectedAI,
  aiBusy,
  selectedModel,
  geminiModel,
  savedApiKey
}) => {
  return (
    <div className="space-y-6">
      {/* 일반 설정 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-2xl font-bold mb-4">⚙️ 일반 설정</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* 알림 설정 */}
          <div className="flex items-center justify-between p-4 border rounded-lg">
            <div>
              <h3 className="font-medium">자동 저장</h3>
              <p className="text-sm text-gray-600">분석 결과를 자동으로 저장합니다</p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" className="sr-only peer" defaultChecked />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
            </label>
          </div>
          
          <div className="flex items-center justify-between p-4 border rounded-lg">
            <div>
              <h3 className="font-medium">알림 설정</h3>
              <p className="text-sm text-gray-600">기기 상태 변경 시 알림을 받습니다</p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" className="sr-only peer" defaultChecked />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
            </label>
          </div>
        </div>
      </div>

      {/* AI API 키 브라우저 저장/로드 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h3 className="text-lg font-medium mb-4">AI API 키 관리</h3>
        <div className="flex gap-2">
          <button
            onClick={() => {
              try {
                const savedConfig = localStorage.getItem('twinkle_ai_config');
                if (savedConfig) {
                  const config = JSON.parse(savedConfig);
                  addLog('LocalStorage에서 API 키와 설정을 불러왔습니다.');
                } else {
                  alert('저장된 설정이 없습니다.');
                }
              } catch (e) {
                alert('불러오기 실패');
              }
            }}
            className="px-3 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded text-sm"
          >
            브라우저에서 불러오기
          </button>
          <button
            onClick={() => {
              try {
                localStorage.removeItem('twinkle_ai_config');
                addLog('브라우저에 저장된 API 키와 설정을 삭제했습니다.');
              } catch (e) {
                alert('삭제 실패');
              }
            }}
            className="px-3 py-2 bg-red-500 hover:bg-red-600 text-white rounded text-sm"
          >
            브라우저 저장 삭제
          </button>
        </div>
        
        {/* AI 연결 상태 확인 */}
        <div className="mt-3 p-3 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg shadow-sm">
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
            {currentConnectedAI && (
              <div className="flex items-center justify-between">
                <span>API 키:</span>
                <span className="font-medium bg-gray-100 text-gray-700 px-2 py-1 rounded text-xs font-mono">
                  {savedApiKey ? `${savedApiKey.substring(0, 8)}...` : '없음'}
                </span>
              </div>
            )}
          </div>
          
          {/* 레이트 리밋 정보 */}
          <div className="mt-3 pt-3 border-t border-blue-200">
            <div className="text-xs text-blue-600 space-y-1">
              <p>• 클라이언트 측 레이트 리밋: 4초 간격</p>
              <p>• 자동 재시도: 최대 5회 (지수 백오프)</p>
              <p>• 서버 제안 대기시간 자동 적용</p>
            </div>
          </div>
        </div>
        
        {/* 토큰 사용량 관리 */}
        <div className="mt-3 p-3 bg-green-50 border border-green-200 rounded-md">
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
        
        {/* 서버 프록시 안내 */}
        <div className="mt-3 p-3 bg-yellow-50 border border-yellow-200 rounded-md">
          <h4 className="text-sm font-medium text-yellow-800 mb-2">🚀 운영 환경 권장사항</h4>
          <p className="text-xs text-yellow-700 mb-2">
            운영 환경에서는 서버 프록시를 통해 API 키를 보호하고 레이트 리밋을 관리하는 것을 권장합니다.
          </p>
          <div className="text-xs text-yellow-600 space-y-1">
            <p>• Next.js: /api/chatgpt 라우트로 프록시 구성</p>
            <p>• Express: /api/ai 엔드포인트로 프록시 구성</p>
            <p>• 서버에서 API 키 저장 및 레이트 리밋 관리</p>
          </div>
        </div>
      </div>

      {/* 시스템 로그 */}
      <div className="bg-white shadow rounded-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="font-bold text-lg">시스템 로그</h3>
          <button 
            onClick={() => {
              if (logWindowRef.current) {
                logWindowRef.current.innerHTML = '';
              }
            }}
            className="bg-red-500 hover:bg-red-600 text-white font-semibold py-1 px-3 rounded text-sm transition"
          >
            로그 초기화
          </button>
        </div>
        <div 
          ref={logWindowRef}
          className="bg-black text-green-400 p-4 rounded-lg h-64 overflow-y-auto font-mono text-sm"
        >
          <div className="log-entry">[시스템] 로컬 대시보드가 시작되었습니다</div>
        </div>
      </div>
    </div>
  );
};

export default SettingsTab;
