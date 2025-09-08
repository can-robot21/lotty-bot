import React from 'react';

const DeviceStats = ({ stats }) => {
  const statCards = [
    {
      title: '전체 기기',
      value: stats.total,
      color: 'bg-blue-500',
      icon: '🤖'
    },
    {
      title: '온라인',
      value: stats.online,
      color: 'bg-green-500',
      icon: '🟢'
    },
    {
      title: '오프라인',
      value: stats.offline,
      color: 'bg-red-500',
      icon: '🔴'
    },
    {
      title: '경고',
      value: stats.warning,
      color: 'bg-yellow-500',
      icon: '⚠️'
    },
    {
      title: '점검중',
      value: stats.maintenance,
      color: 'bg-purple-500',
      icon: '🔧'
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
      {statCards.map((stat, index) => (
        <div key={index} className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <span className="text-2xl">{stat.icon}</span>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    {stat.title}
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {stat.value}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
          <div className={`${stat.color} px-5 py-3`}>
            <div className="text-sm">
              <span className="text-white">
                {stat.title} 기기 수
              </span>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default DeviceStats; 