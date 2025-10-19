import React from 'react';
import { BarChart3, TrendingUp, MapPin, Users } from 'lucide-react';
import { ProjectWithLocation } from '../../types/geolocation.types';

interface MapDataInsightsProps {
  projects: ProjectWithLocation[];
  className?: string;
}

export const MapDataInsights: React.FC<MapDataInsightsProps> = ({
  projects,
  className = ''
}) => {
  // 计算统计数据
  const stats = React.useMemo(() => {
    const total = projects.length;
    const withLocation = projects.filter(p => p.geolocation?.location).length;
    
    // 按城市分组
    const cityGroups = projects.reduce((acc, project) => {
      const city = project.city || project.location || '未知';
      acc[city] = (acc[city] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
    
    // 按协作模式分组
    const collaborationModes = projects.reduce((acc, project) => {
      const mode = project.geolocation?.locationSettings?.type || 'hybrid';
      acc[mode] = (acc[mode] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
    
    // 按项目类型分组
    const projectTypes = projects.reduce((acc, project) => {
      const type = project.type || 'other';
      acc[type] = (acc[type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
    
    // 热门城市（前3）
    const topCities = Object.entries(cityGroups)
      .sort(([,a], [,b]) => b - a)
      .slice(0, 3);
    
    return {
      total,
      withLocation,
      locationRate: total > 0 ? Math.round((withLocation / total) * 100) : 0,
      cityGroups,
      collaborationModes,
      projectTypes,
      topCities
    };
  }, [projects]);

  const getModeLabel = (mode: string) => {
    const labels: Record<string, string> = {
      physical: '实体办公',
      remote: '远程办公', 
      hybrid: '混合模式'
    };
    return labels[mode] || mode;
  };

  const getModeIcon = (mode: string) => {
    const icons: Record<string, string> = {
      physical: '🏢',
      remote: '💻',
      hybrid: '🔄'
    };
    return icons[mode] || '🔄';
  };

  const getTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      startup: '创业项目',
      tech: '科技项目',
      environment: '环保项目',
      education: '教育项目',
      health: '健康项目',
      finance: '金融项目',
      social: '社交项目',
      culture: '文化项目',
      other: '其他项目'
    };
    return labels[type] || type;
  };

  if (stats.total === 0) {
    return (
      <div className={`bg-white rounded-lg shadow-sm border p-6 text-center ${className}`}>
        <MapPin className="w-8 h-8 text-gray-400 mx-auto mb-3" />
        <h3 className="font-medium text-gray-900 mb-2">暂无项目数据</h3>
        <p className="text-sm text-gray-500">
          发布您的第一个项目，开始构建创业生态地图
        </p>
      </div>
    );
  }

  return (
    <div className={`bg-white rounded-lg shadow-sm border ${className}`}>
      {/* 标题 */}
      <div className="p-4 border-b">
        <div className="flex items-center space-x-2">
          <BarChart3 className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold text-gray-900">创业生态概览</h3>
        </div>
      </div>

      <div className="p-4 space-y-4">
        {/* 总体统计 */}
        <div className="grid grid-cols-2 gap-4">
          <div className="text-center p-3 bg-primary-50 rounded-lg">
            <div className="text-2xl font-bold text-primary-600">{stats.total}</div>
            <div className="text-sm text-primary-700">总项目数</div>
          </div>
          <div className="text-center p-3 bg-green-50 rounded-lg">
            <div className="text-2xl font-bold text-green-600">{stats.locationRate}%</div>
            <div className="text-sm text-green-700">位置完整度</div>
          </div>
        </div>

        {/* 热门城市 */}
        {stats.topCities.length > 0 && (
          <div>
            <h4 className="font-medium text-gray-900 mb-2 flex items-center">
              <TrendingUp className="w-4 h-4 mr-1 text-orange-500" />
              热门城市
            </h4>
            <div className="space-y-2">
              {stats.topCities.map(([city, count], index) => (
                <div key={city} className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <div className={`
                      w-6 h-6 rounded-full flex items-center justify-center text-xs font-medium
                      ${index === 0 ? 'bg-yellow-100 text-yellow-800' : 
                        index === 1 ? 'bg-gray-100 text-gray-800' : 
                        'bg-orange-100 text-orange-800'}
                    `}>
                      {index + 1}
                    </div>
                    <span className="text-sm text-gray-700">{city}</span>
                  </div>
                  <span className="text-sm font-medium text-gray-900">{count}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 协作模式分布 */}
        <div>
          <h4 className="font-medium text-gray-900 mb-2 flex items-center">
            <Users className="w-4 h-4 mr-1 text-blue-500" />
            协作模式
          </h4>
          <div className="space-y-2">
            {Object.entries(stats.collaborationModes).map(([mode, count]) => (
              <div key={mode} className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <span className="text-sm">{getModeIcon(mode)}</span>
                  <span className="text-sm text-gray-700">{getModeLabel(mode)}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div 
                      className="h-full bg-blue-500 rounded-full"
                      style={{ width: `${(count / stats.total) * 100}%` }}
                    />
                  </div>
                  <span className="text-sm font-medium text-gray-900 w-6 text-right">{count}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* 项目类型分布 */}
        <div>
          <h4 className="font-medium text-gray-900 mb-2">项目类型</h4>
          <div className="grid grid-cols-2 gap-2">
            {Object.entries(stats.projectTypes)
              .sort(([,a], [,b]) => b - a)
              .slice(0, 4)
              .map(([type, count]) => (
                <div key={type} className="flex items-center justify-between text-sm">
                  <span className="text-gray-600 truncate">{getTypeLabel(type)}</span>
                  <span className="font-medium text-gray-900">{count}</span>
                </div>
              ))}
          </div>
        </div>

        {/* 数据提示 */}
        <div className="pt-3 border-t">
          <div className="text-xs text-gray-500 space-y-1">
            {stats.locationRate < 50 && (
              <div className="flex items-start space-x-1">
                <span>💡</span>
                <span>完善项目位置信息可提高曝光度</span>
              </div>
            )}
            {stats.total < 10 && (
              <div className="flex items-start space-x-1">
                <span>🚀</span>
                <span>邀请更多创业者加入，丰富生态地图</span>
              </div>
            )}
            <div className="flex items-start space-x-1">
              <span>📊</span>
              <span>数据每5分钟更新一次</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MapDataInsights;