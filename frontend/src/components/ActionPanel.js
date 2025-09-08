import React from 'react';

const ActionPanel = ({
  selectedAction,
  actionParams,
  isExecuting,
  onSelect,
  onChangeParams,
  onExecute,
  extraBelow
}) => {
  return (
    <div className="bg-white shadow rounded-lg p-6">
      <h3 className="text-lg font-medium text-gray-700 mb-4">액션 선택</h3>

      <div className="space-y-4">
        <select
          value={selectedAction}
          onChange={(e) => onSelect(e.target.value)}
          className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
        >
          <option value="">액션을 선택하세요</option>
          <option value="patrol">🚶 순찰 모드 - 정해진 경로를 따라 순찰</option>
          <option value="dance">💃 춤추기 - 음악에 맞춰 춤 동작 수행</option>
          <option value="greeting">👋 인사하기 - 사람을 인식하고 인사 동작</option>
          <option value="cleaning">🧹 청소 모드 - 바닥 청소 및 정리</option>
          <option value="custom">⚙️ 커스텀 액션 - 사용자 정의 동작</option>
        </select>
      </div>

      {selectedAction && (
        <div className="space-y-4 p-4 bg-gray-50 rounded-lg mt-4">
          <h4 className="font-medium text-gray-700">액션 설정</h4>

          {selectedAction === 'patrol' && (
            <div className="space-y-2">
              <label className="block text-sm text-gray-600">순찰 경로</label>
              <select
                value={actionParams.route || 'default'}
                onChange={(e) => onChangeParams({ ...actionParams, route: e.target.value })}
                className="w-full p-2 border rounded-md text-sm"
              >
                <option value="default">기본 경로</option>
                <option value="custom1">커스텀 경로 1</option>
                <option value="custom2">커스텀 경로 2</option>
              </select>
            </div>
          )}

          {selectedAction === 'dance' && (
            <div className="space-y-2">
              <label className="text-sm text-gray-600">춤 스타일</label>
              <select
                value={actionParams.style || 'pop'}
                onChange={(e) => onChangeParams({ ...actionParams, style: e.target.value })}
                className="w-full p-2 border rounded-md text-sm"
              >
                <option value="pop">팝</option>
                <option value="rock">락</option>
                <option value="classical">클래식</option>
              </select>
            </div>
          )}

          {selectedAction === 'custom' && (
            <div className="space-y-2">
              <label className="block text-sm text-gray-600">커스텀 명령</label>
              <input
                type="text"
                placeholder="명령어를 입력하세요"
                value={actionParams.command || ''}
                onChange={(e) => onChangeParams({ ...actionParams, command: e.target.value })}
                className="w-full p-2 border rounded-md text-sm"
              />
            </div>
          )}
        </div>
      )}

      <button
        onClick={onExecute}
        disabled={!selectedAction || isExecuting}
        className={`w-full py-3 px-4 rounded-lg font-medium transition mt-4 ${
          !selectedAction || isExecuting ? 'bg-gray-400 cursor-not-allowed' : 'bg-green-600 hover:bg-green-700 text-white'
        }`}
      >
        {isExecuting ? '실행 중...' : '액션 실행'}
      </button>

      {extraBelow}
    </div>
  );
};

export default ActionPanel;


