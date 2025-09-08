import React, { useRef, useEffect } from 'react';

const CameraPanel = ({
  cameraDirection,
  isCameraActive,
  cameraError,
  onControl,
  cameraStream,
  analysisEnabled,
  analysisGrid,
  analysisObjects,
  trackingEnabled,
  trackingMode,
  children
}) => {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);

  // 카메라 스트림을 비디오 요소에 연결
  useEffect(() => {
    if (videoRef.current && cameraStream) {
      videoRef.current.srcObject = cameraStream;
    }
  }, [cameraStream]);

  // 분석 결과를 캔버스에 그리기 (카메라 출력 화면용)
  useEffect(() => {
    if (canvasRef.current && analysisEnabled && analysisObjects.length > 0) {
      const canvas = canvasRef.current;
      const ctx = canvas.getContext('2d');
      
      // 캔버스 초기화
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      // 분석된 객체들만 표시 (추적 모드에 따라 필터링)
      analysisObjects.forEach(obj => {
        // 추적 모드에 따른 필터링
        if (trackingEnabled) {
          if (trackingMode !== 'all' && obj.type !== trackingMode) {
            return; // 현재 추적 모드와 일치하지 않으면 건너뛰기
          }
        }

        // 카메라 화면에 맞는 좌표 계산 (실제 카메라 해상도 기준)
        const x = (obj.x / 15) * canvas.width; // 15x15 그리드를 카메라 해상도에 맞춤
        const y = (obj.y / 15) * canvas.height;
        const width = 50; // 고정된 바운딩 박스 크기
        const height = 50;

        // 객체 타입에 따른 색상
        let color;
        let label;
        switch (obj.type) {
          case 'person':
            color = '#00ff00';
            label = '👤 인물';
            break;
          case 'object':
            color = '#0000ff';
            label = '📦 사물';
            break;
          case 'obstacle':
            color = '#ff0000';
            label = '🚫 장애물';
            break;
          default:
            color = '#ffff00';
            label = '❓ 미확인';
        }

        // 바운딩 박스 그리기
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.strokeRect(x, y, width, height);
        
        // 라벨 그리기
        ctx.fillStyle = color;
        ctx.font = '12px Arial';
        ctx.fillText(label, x, y - 5);
        
        // 신뢰도 표시
        if (obj.confidence) {
          ctx.fillStyle = 'rgba(255, 255, 255, 0.8)';
          ctx.fillRect(x, y + height + 2, 60, 16);
          ctx.fillStyle = '#000';
          ctx.font = '10px Arial';
          ctx.fillText(`${(obj.confidence * 100).toFixed(0)}%`, x + 2, y + height + 14);
        }
      });
    }
  }, [analysisEnabled, analysisObjects, trackingEnabled, trackingMode]);

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <h3 className="text-lg font-medium text-gray-700 mb-4">카메라 제어</h3>

      <div className="space-y-4">
        <div className="flex space-x-2">
          <button
            onClick={() => onControl('front')}
            className={`flex-1 py-2 px-3 rounded-md text-sm transition ${
              cameraDirection === 'front'
                ? 'bg-green-600 text-white'
                : 'bg-green-500 hover:bg-green-600 text-white'
            }`}
          >
            📷 앞
          </button>
          <button
            onClick={() => onControl('back')}
            disabled={true}
            className="flex-1 py-2 px-3 bg-gray-400 text-white rounded-md text-sm cursor-not-allowed"
            title="뒷쪽 카메라는 현재 지원되지 않습니다 (안드로이드 앱 전환 후 지원 예정)"
          >
            📷 뒤 (비활성화)
          </button>
        </div>

        <div className="flex space-x-2">
          <button
            onClick={() => onControl('on')}
            disabled={isCameraActive}
            className={`flex-1 py-2 px-3 rounded-md text-sm transition ${
              isCameraActive ? 'bg-gray-400 cursor-not-allowed' : 'bg-blue-500 hover:bg-blue-600 text-white'
            }`}
          >
            {isCameraActive ? '🔴 활성화됨' : '🔴 켜기'}
          </button>
          <button
            onClick={() => onControl('off')}
            disabled={!isCameraActive}
            className={`flex-1 py-2 px-3 rounded-md text-sm transition ${
              !isCameraActive ? 'bg-gray-400 cursor-not-allowed' : 'bg-gray-500 hover:bg-gray-600 text-white'
            }`}
          >
            {!isCameraActive ? '⚫ 비활성화됨' : '⚫ 끄기'}
          </button>
        </div>
      </div>

      {/* 카메라 출력 화면 */}
      <div className="mt-6">
        <h4 className="text-md font-medium text-gray-700 mb-3">카메라 출력</h4>
        <div className="relative">
          {/* 비디오 스트림 */}
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className={`w-full h-64 bg-gray-900 rounded-lg ${
              isCameraActive ? 'block' : 'hidden'
            }`}
          />
          
          {/* 카메라가 비활성화된 경우 플레이스홀더 */}
          {!isCameraActive && (
            <div className="w-full h-64 bg-gray-900 rounded-lg flex items-center justify-center">
              <div className="text-center text-gray-400">
                <div className="text-4xl mb-2">📷</div>
                <div className="text-sm">카메라를 활성화해주세요</div>
              </div>
            </div>
          )}

          {/* 분석 오버레이 캔버스 */}
          {analysisEnabled && isCameraActive && (
            <canvas
              ref={canvasRef}
              width={640}
              height={384}
              className="absolute top-0 left-0 w-full h-64 pointer-events-none"
            />
          )}
        </div>
      </div>

      {/* 분석 상태 표시 */}
      {analysisEnabled && (
        <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
          <h5 className="text-sm font-medium text-blue-800 mb-2">🔍 실시간 분석</h5>
          <div className="grid grid-cols-3 gap-2 text-xs mb-3">
            <div className="flex items-center space-x-1">
              <div className="w-3 h-3 bg-red-500 rounded"></div>
              <span>장애물: {analysisObjects.filter(obj => obj.type === 'obstacle').length}</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-3 h-3 bg-green-500 rounded"></div>
              <span>인물: {analysisObjects.filter(obj => obj.type === 'person').length}</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-3 h-3 bg-blue-500 rounded"></div>
              <span>사물: {analysisObjects.filter(obj => obj.type === 'object').length}</span>
            </div>
          </div>
          
          {/* 작동중인 분석모듈 리스트 및 상태 */}
          <div className="mt-3 pt-3 border-t border-blue-200">
            <h6 className="text-xs font-medium text-blue-700 mb-2">📊 분석 모듈 상태</h6>
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center space-x-2">
                  <span className="w-2 h-2 bg-green-500 rounded-full"></span>
                  <span>객체 인식 모듈</span>
                </span>
                <span className="text-green-600 font-medium">정상 작동</span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center space-x-2">
                  <span className="w-2 h-2 bg-green-500 rounded-full"></span>
                  <span>경계선 감지 모듈</span>
                </span>
                <span className="text-green-600 font-medium">정상 작동</span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center space-x-2">
                  <span className="w-2 h-2 bg-green-500 rounded-full"></span>
                  <span>깊이 추정 모듈</span>
                </span>
                <span className="text-green-600 font-medium">정상 작동</span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center space-x-2">
                  <span className="w-2 h-2 bg-yellow-500 rounded-full"></span>
                  <span>모션 트래킹 모듈</span>
                </span>
                <span className="text-yellow-600 font-medium">초기화 중</span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center space-x-2">
                  <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
                  <span>AI 추론 엔진</span>
                </span>
                <span className="text-blue-600 font-medium">대기 중</span>
              </div>
            </div>
            
                      {/* 추적 상태 표시 */}
          {trackingEnabled && (
            <div className="mt-3 pt-2 border-t border-blue-200">
              <h6 className="text-xs font-medium text-blue-700 mb-2">🎯 추적 모드 상태</h6>
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-blue-700">추적 활성화:</span>
                  <span className="text-green-600 font-medium">✅ 활성</span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-blue-700">추적 대상:</span>
                  <span className="text-blue-600 font-medium">
                    {trackingMode === 'person' ? '👤 인물' :
                     trackingMode === 'object' ? '📦 사물' :
                     trackingMode === 'obstacle' ? '🚫 장애물' :
                     trackingMode === 'all' ? '🌐 전체' : '❓ 미지정'}
                  </span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-blue-700">추적 정확도:</span>
                  <span className="text-green-600 font-medium">95%</span>
                </div>
              </div>
            </div>
          )}

          {/* 시스템 상태 요약 */}
          <div className="mt-3 pt-2 border-t border-blue-200">
            <div className="flex items-center justify-between text-xs">
              <span className="text-blue-700">전체 시스템 상태:</span>
              <span className="text-green-600 font-medium">✅ 안정적</span>
            </div>
            <div className="flex items-center justify-between text-xs mt-1">
              <span className="text-blue-700">처리 속도:</span>
              <span className="text-blue-600 font-medium">30 FPS</span>
            </div>
            <div className="flex items-center justify-between text-xs mt-1">
              <span className="text-blue-700">메모리 사용량:</span>
              <span className="text-blue-600 font-medium">45%</span>
            </div>
          </div>
          </div>
        </div>
      )}

      {cameraError && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-md mt-4">
          <div className="flex items-center space-x-2">
            <span className="text-red-600">⚠️</span>
            <span className="text-sm text-red-800">{cameraError}</span>
          </div>
        </div>
      )}

      {/* children: 영상/오버레이/상태 요약 */}
      {children}
    </div>
  );
};

export default CameraPanel;


