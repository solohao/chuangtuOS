import React from 'react';
import { BarChart3, Circle, Grid3X3, Eye, EyeOff } from 'lucide-react';

interface MapDisplayControllerProps {
  currentMode: 'markers' | 'clusters' | 'heatmap';
  onModeChange: (mode: 'markers' | 'clusters' | 'heatmap') => void;
  projectDensity: 'sparse' | 'normal' | 'dense' | 'crowded';
  currentZoom: number;
  projectCount: number;
  className?: string;
}

export const MapDisplayController: React.FC<MapDisplayControllerProps> = ({
  currentMode,
  onModeChange,
  projectDensity,
  currentZoom,
  projectCount,
  className = ''
}) => {
  const displayModes = [
    {
      mode: 'markers' as const,
      icon: Circle,
      label: '标记模式',
      description: '显示单个项目标记',
      recommended: projectDensity === 'sparse' || projectDensity === 'normal'
    },
    {
      mode: 'clusters' as const,
      icon: Grid3X3,
      label: '聚合模式',
      description: '项目聚合显示',
      recommended: projectDensity === 'dense'
    },
    {
      mode: 'heatmap' as const,
      icon: BarChart3,
      label: '热力图',
      description: '显示项目密度分布',
      recommended: projectDensity === 'crowded' || currentZoom <= 8
    }
  ];

  const getDensityInfo = () => {
    const densityConfig = {
      sparse: { label: '稀疏', color: 'text-blue-600', bgColor: 'bg-blue-50' },
      normal: { label: '正常', color: 'text-green-600', bgColor: 'bg-green-50' },
      dense: { label: '密集', color: 'text-yellow-600', bgColor: 'bg-yellow-50' },
      crowded: { label: '拥挤', color: 'text-red-600', bgColor: 'bg-red-50' }
    };
    return densityConfig[projectDensity];
  };

  const densityInfo = getDensityInfo();

  return (
    <div className={`bg-white rounded-lg shadow-md border ${className}`}>
      {/* 标题和状态 */}
      <div className="p-3 border-b">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Eye className="w-4 h-4 text-gray-600" />
            <span className="font-medium text-gray-900 text-sm">显示模式</span>
          </div>
          <div className={`px-2 py-1 rounded-full text-xs font-medium ${densityInfo.color} ${densityInfo.bgColor}`}>
            {densityInfo.label}
          </div>
        </div>
        
        {/* 状态信息 */}
        <div className="mt-2 text-xs text-gray-500 space-y-1">
          <div>缩放级别: {currentZoom.toFixed(1)}</div>
          <div>项目总数: {projectCount}</div>
        </div>
      </div>

      {/* 显示模式选择 */}
      <div className="p-2 space-y-1">
        {displayModes.map((mode) => {
          const IconComponent = mode.icon;
          const isActive = currentMode === mode.mode;
          const isRecommended = mode.recommended;
          
          return (
            <button
              key={mode.mode}
              onClick={() => onModeChange(mode.mode)}
              className={`
                w-full flex items-center space-x-3 p-2 rounded-lg transition-all duration-200 text-left
                ${isActive 
                  ? 'bg-primary-50 text-primary-700 border border-primary-200' 
                  : 'hover:bg-gray-50 text-gray-700'
                }
              `}
            >
              <div className={`
                w-8 h-8 rounded-lg flex items-center justify-center
                ${isActive ? 'bg-primary-100' : 'bg-gray-100'}
              `}>
                <IconComponent className={`w-4 h-4 ${isActive ? 'text-primary-600' : 'text-gray-600'}`} />
              </div>
              
              <div className="flex-1">
                <div className="flex items-center space-x-2">
                  <span className="font-medium text-sm">{mode.label}</span>
                  {isRecommended && (
                    <span className="px-1.5 py-0.5 bg-green-100 text-green-700 text-xs rounded-full">
                      推荐
                    </span>
                  )}
                </div>
                <div className="text-xs text-gray-500 mt-0.5">
                  {mode.description}
                </div>
              </div>
              
              {isActive && (
                <div className="w-2 h-2 bg-primary-500 rounded-full"></div>
              )}
            </button>
          );
        })}
      </div>

      {/* 智能提示 */}
      <div className="p-3 border-t bg-gray-50">
        <div className="text-xs text-gray-600">
          <div className="font-medium mb-1">💡 智能建议:</div>
          {projectDensity === 'sparse' && (
            <div>当前项目较少，建议使用标记模式突出显示</div>
          )}
          {projectDensity === 'normal' && (
            <div>项目分布适中，标记模式效果最佳</div>
          )}
          {projectDensity === 'dense' && (
            <div>项目较多，建议使用聚合模式避免重叠</div>
          )}
          {projectDensity === 'crowded' && (
            <div>项目密集，热力图可更好展示分布趋势</div>
          )}
        </div>
      </div>
    </div>
  );
};

export default MapDisplayController;