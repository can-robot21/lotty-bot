import React from 'react';

const ImuPanel = ({ imu }) => {
  const yaw = imu?.yaw?.toFixed?.(2) ?? '0.00';
  const pitch = imu?.pitch?.toFixed?.(2) ?? '0.00';
  const roll = imu?.roll?.toFixed?.(2) ?? '0.00';
  const ax = imu?.ax?.toFixed?.(2) ?? '0.00';
  const ay = imu?.ay?.toFixed?.(2) ?? '0.00';
  const az = imu?.az?.toFixed?.(2) ?? '0.00';

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <h3 className="text-lg font-medium text-gray-700 mb-4">IMU 상태</h3>
      <div className="grid grid-cols-2 gap-4 text-sm">
        <div className="p-3 bg-gray-50 rounded">
          <div className="text-gray-500">Yaw</div>
          <div className="text-gray-900 font-semibold">{yaw}°</div>
        </div>
        <div className="p-3 bg-gray-50 rounded">
          <div className="text-gray-500">Pitch</div>
          <div className="text-gray-900 font-semibold">{pitch}°</div>
        </div>
        <div className="p-3 bg-gray-50 rounded">
          <div className="text-gray-500">Roll</div>
          <div className="text-gray-900 font-semibold">{roll}°</div>
        </div>
        <div className="p-3 bg-gray-50 rounded">
          <div className="text-gray-500">가속도 (m/s²)</div>
          <div className="text-gray-900 font-semibold">x {ax}, y {ay}, z {az}</div>
        </div>
      </div>
    </div>
  );
};

export default ImuPanel;


