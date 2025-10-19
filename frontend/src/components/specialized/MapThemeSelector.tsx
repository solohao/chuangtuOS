import React, { useState } from 'react';
import { Palette, Check } from 'lucide-react';
import { STARTUP_MAP_THEMES } from '../../config/map.config';

interface MapThemeSelectorProps {
  currentTheme: string;
  onThemeChange: (theme: string) => void;
  className?: string;
}

export const MapThemeSelector: React.FC<MapThemeSelectorProps> = ({
  currentTheme,
  onThemeChange,
  className = ''
}) => {
  const [isOpen, setIsOpen] = useState(false);

  const themes = Object.entries(STARTUP_MAP_THEMES);

  return (
    <div className={`relative ${className}`}>
      {/* 主题切换按钮 */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2 px-3 py-2 bg-white rounded-lg shadow-md border hover:shadow-lg transition-shadow"
        title="切换地图主题"
      >
        <Palette className="w-4 h-4 text-gray-600" />
        <span className="text-sm text-gray-700">主题</span>
      </button>

      {/* 主题选择面板 */}
      {isOpen && (
        <>
          {/* 遮罩层 */}
          <div 
            className="fixed inset-0 z-40"
            onClick={() => setIsOpen(false)}
          />
          
          {/* 主题面板 */}
          <div className="absolute top-full mt-2 right-0 bg-white rounded-lg shadow-xl border z-50 min-w-[240px]">
            <div className="p-3 border-b">
              <h3 className="font-medium text-gray-900">选择地图主题</h3>
              <p className="text-xs text-gray-500 mt-1">
                专为创业项目优化的地图样式
              </p>
            </div>
            
            <div className="p-2">
              {themes.map(([key, theme]) => {
                const isRecommended = key === 'startup_minimal';
                
                return (
                  <button
                    key={key}
                    onClick={() => {
                      onThemeChange(key);
                      setIsOpen(false);
                    }}
                    className={`
                      w-full flex items-center justify-between p-3 rounded-lg transition-colors
                      ${currentTheme === key 
                        ? 'bg-primary-50 text-primary-700 border border-primary-200' 
                        : 'hover:bg-gray-50 text-gray-700'
                      }
                    `}
                  >
                    <div className="text-left flex-1">
                      <div className="flex items-center space-x-2">
                        <span className="font-medium text-sm">{theme.name}</span>
                        {isRecommended && (
                          <span className="px-1.5 py-0.5 bg-green-100 text-green-700 text-xs rounded-full">
                            推荐
                          </span>
                        )}
                      </div>
                      <div className="text-xs text-gray-500 mt-0.5">
                        {theme.description}
                      </div>
                    </div>
                    
                    {currentTheme === key && (
                      <Check className="w-4 h-4 text-primary-600 ml-2" />
                    )}
                  </button>
                );
              })}
            </div>
            
            {/* 特色说明 */}
            <div className="p-3 border-t bg-gray-50">
              <div className="text-xs text-gray-600 space-y-1">
                <div className="font-medium">🎨 主题特色:</div>
                <div>• <strong>创业专用</strong>：隐藏复杂街道，突出项目位置</div>
                <div>• <strong>商务风格</strong>：保留重要地标，适合商务展示</div>
                <div>• <strong>科技深色</strong>：现代感设计，适合科技项目</div>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default MapThemeSelector;