import React from 'react';
import GridMapCanvas from '../GridMapCanvas';
import ImuPanel from '../ImuPanel';

const MapTab = ({ 
  analysisGrid,
  analysisObjects,
  imu,
  addLog,
  saveMap,
  loadMap,
  createMap,
  executeDrive
}) => {
  // 샘플 경로 데이터
  const samplePath = [
    { x: 0, y: 0, type: 'start' },
    { x: 2, y: 0, type: 'waypoint' },
    { x: 4, y: 2, type: 'waypoint' },
    { x: 6, y: 4, type: 'waypoint' },
    { x: 8, y: 6, type: 'waypoint' },
    { x: 10, y: 8, type: 'waypoint' },
    { x: 12, y: 10, type: 'waypoint' },
    { x: 14, y: 11, type: 'waypoint' },
    { x: 16, y: 11, type: 'waypoint' },
    { x: 18, y: 11, type: 'end' }
  ];

  // 샘플 지도 정보
  const mapInfo = {
    name: '샘플 실내 지도',
    size: `${analysisGrid[0]?.length || 0} × ${analysisGrid.length || 0}`,
    resolution: '10cm × 10cm',
    totalCells: (analysisGrid[0]?.length || 0) * (analysisGrid.length || 0),
    obstacles: analysisObjects.filter(obj => obj.type === 'obstacle').length,
    persons: analysisObjects.filter(obj => obj.type === 'person').length,
    objects: analysisObjects.filter(obj => obj.type === 'object').length,
    pathLength: samplePath.length,
    estimatedTime: Math.ceil(samplePath.length * 0.5) // 0.5초 per waypoint
  };
  return (
    <div className="space-y-6">
      {/* 지도 제어 패널 */}
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-2xl font-bold mb-4">🗺️ 지도 및 경로 관리</h2>
        <p className="mb-6 text-gray-600">
          카메라 분석 결과를 바탕으로 2D 격자 지도를 생성하고, 경로를 계획하여 주행을 실행할 수 있습니다.
        </p>
        
        {/* 지도 제어 버튼들 */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <button
            onClick={saveMap}
            className="bg-blue-600 hover:bg-blue-700 text-white py-3 px-4 rounded-lg font-medium transition flex items-center justify-center space-x-2"
          >
            <span>💾</span>
            <span>지도 저장</span>
          </button>
          
          <button
            onClick={loadMap}
            className="bg-green-600 hover:bg-green-700 text-white py-3 px-4 rounded-lg font-medium transition flex items-center justify-center space-x-2"
          >
            <span>📂</span>
            <span>지도 호출</span>
          </button>
          
          <button
            onClick={createMap}
            className="bg-purple-600 hover:bg-purple-700 text-white py-3 px-4 rounded-lg font-medium transition flex items-center justify-center space-x-2"
          >
            <span>✏️</span>
            <span>지도 작성</span>
          </button>
          
          <button
            onClick={executeDrive}
            className="bg-orange-600 hover:bg-orange-700 text-white py-3 px-4 rounded-lg font-medium transition flex items-center justify-center space-x-2"
          >
            <span>🚗</span>
            <span>주행</span>
          </button>
        </div>

        {/* 지도 정보 표시 */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <h3 className="text-sm font-medium text-blue-800 mb-2">🗺️ 지도 정보</h3>
            <div className="text-sm text-blue-700">
              <p>• 이름: {mapInfo.name}</p>
              <p>• 크기: {mapInfo.size}</p>
              <p>• 해상도: {mapInfo.resolution}</p>
              <p>• 총 셀: {mapInfo.totalCells.toLocaleString()}</p>
            </div>
          </div>
          
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <h3 className="text-sm font-medium text-green-800 mb-2">🎯 감지된 객체</h3>
            <div className="text-sm text-green-700">
              <p>• 총 객체: {mapInfo.obstacles + mapInfo.persons + mapInfo.objects}</p>
              <p>• 사람: {mapInfo.persons}</p>
              <p>• 장애물: {mapInfo.obstacles}</p>
              <p>• 사물: {mapInfo.objects}</p>
            </div>
          </div>
          
          <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
            <h3 className="text-sm font-medium text-purple-800 mb-2">🧭 IMU 데이터</h3>
            <div className="text-sm text-purple-700">
              <p>• Yaw: {imu.yaw.toFixed(1)}°</p>
              <p>• Pitch: {imu.pitch.toFixed(1)}°</p>
              <p>• Roll: {imu.roll.toFixed(1)}°</p>
            </div>
          </div>

          <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
            <h3 className="text-sm font-medium text-orange-800 mb-2">🛣️ 경로 정보</h3>
            <div className="text-sm text-orange-700">
              <p>• 경로 포인트: {mapInfo.pathLength}</p>
              <p>• 예상 시간: {mapInfo.estimatedTime}초</p>
              <p>• 시작점: (0, 0)</p>
              <p>• 목표점: (18, 11)</p>
            </div>
          </div>
        </div>
      </div>

      {/* 2열 레이아웃: 왼쪽에 지도, 오른쪽에 IMU 및 제어 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* 왼쪽: 2D 격자 지도 (2/3 너비) */}
        <div className="lg:col-span-2">
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-700 mb-4">2D 격자 지도</h3>
            <div className="border border-gray-300 rounded-lg overflow-hidden">
              <GridMapCanvas 
                grid={analysisGrid}
                objects={analysisObjects}
                path={samplePath}
                robot={{ col: 0, row: 0 }}
              />
            </div>
            
            {/* 지도 범례 */}
            <div className="mt-4">
              <h4 className="text-sm font-medium text-gray-700 mb-3">지도 범례</h4>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-gray-200 border border-gray-400"></div>
                  <span className="text-sm text-gray-600">빈 공간</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-red-500 border border-red-600"></div>
                  <span className="text-sm text-gray-600">장애물</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-green-500 border border-green-600"></div>
                  <span className="text-sm text-gray-600">인물</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-blue-500 border border-blue-600"></div>
                  <span className="text-sm text-gray-600">사물</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-purple-500 border border-purple-600"></div>
                  <span className="text-sm text-gray-600">로봇 위치</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-orange-500 border border-orange-600"></div>
                  <span className="text-sm text-gray-600">경로</span>
                </div>
              </div>
              
              {/* 경로 범례 */}
              <div className="mt-3 pt-3 border-t border-gray-200">
                <h5 className="text-sm font-medium text-gray-700 mb-2">경로 범례</h5>
                <div className="grid grid-cols-3 gap-4">
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                    <span className="text-sm text-gray-600">시작점</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-orange-500 rounded-full"></div>
                    <span className="text-sm text-gray-600">경유점</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-red-500 rounded-full"></div>
                    <span className="text-sm text-gray-600">목표점</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 오른쪽: IMU 패널 및 제어 (1/3 너비) */}
        <div className="space-y-6">
          <ImuPanel imu={imu} />
          
          {/* 경로 계획 패널 */}
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-700 mb-4">경로 계획</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  시작점 설정
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <input
                    type="number"
                    placeholder="X 좌표"
                    className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  />
                  <input
                    type="number"
                    placeholder="Y 좌표"
                    className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  />
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  목표점 설정
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <input
                    type="number"
                    placeholder="X 좌표"
                    className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  />
                  <input
                    type="number"
                    placeholder="Y 좌표"
                    className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  />
                </div>
              </div>
              
              <button
                onClick={() => addLog('경로 계획을 시작합니다...')}
                className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-md text-sm font-medium transition"
              >
                🗺️ 경로 계획
              </button>
            </div>
          </div>
          
          {/* 주행 상태 패널 */}
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-700 mb-4">주행 상태</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">현재 위치:</span>
                <span className="text-sm font-medium">(0, 0)</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">목표 위치:</span>
                <span className="text-sm font-medium">(0, 0)</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">남은 거리:</span>
                <span className="text-sm font-medium">0cm</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">주행 상태:</span>
                <span className="text-sm font-medium text-green-600">대기 중</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MapTab;
