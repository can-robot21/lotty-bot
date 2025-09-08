import React, { useEffect, useState } from 'react';
import GridMapCanvas from './GridMapCanvas';
import ImuPanel from './ImuPanel';
import { LocalDb } from './db/localDb';

const MapPanel = ({
  analysisGrid,
  imu,
  onSaveMap,
  onLoadMap,
  onStartMapping,
  onExecuteDrive
}) => {
  const [maps, setMaps] = useState([]);
  const [selectedMapId, setSelectedMapId] = useState('');

  useEffect(() => {
    (async () => {
      try {
        const list = await LocalDb.listMaps();
        setMaps(list || []);
      } catch (e) {
        // ignore
      }
    })();
  }, []);

  const selectedMap = maps.find((m) => String(m.id) === String(selectedMapId));

  return (
    <div className="space-y-6">
      <div className="bg-white shadow rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-700 mb-4">지도 관리</h3>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">저장된 지도</label>
            <select
              value={selectedMapId}
              onChange={(e) => setSelectedMapId(e.target.value)}
              className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">지도를 선택하세요</option>
              {maps.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name || `map-${m.id}`} ({m.width}x{m.height})
                </option>
              ))}
            </select>
            <div className="flex gap-2 mt-3">
              <button
                className="px-3 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded text-sm"
                onClick={() => {
                  if (selectedMap) onLoadMap && onLoadMap(selectedMap);
                }}
                disabled={!selectedMap}
              >
                지도 호출
              </button>
              <button
                className="px-3 py-2 bg-green-600 hover:bg-green-700 text-white rounded text-sm"
                onClick={onStartMapping}
              >
                지도 작성
              </button>
              <button
                className="px-3 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded text-sm"
                onClick={onExecuteDrive}
              >
                주행
              </button>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">현재 분석 지도 저장</label>
            <button
              className="px-3 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded text-sm"
              onClick={onSaveMap}
              disabled={!analysisGrid || !analysisGrid.length}
            >
              지도 저장
            </button>
            <p className="text-xs text-gray-500 mt-2">
              카메라 분석으로 생성된 2D 격자 지도를 저장합니다.
            </p>
          </div>
        </div>
      </div>

      <div className="bg-white shadow rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-700 mb-4">2D 지도</h3>
        <GridMapCanvas grid={analysisGrid} />
      </div>

      <ImuPanel imu={imu} />
    </div>
  );
};

export default MapPanel;


