import React from 'react';
import { MapPin, Plus, Users, Rocket } from 'lucide-react';
import { Link } from 'react-router-dom';

interface MapEmptyStateProps {
  projectCount: number;
  onAddProject?: () => void;
  className?: string;
}

export const MapEmptyState: React.FC<MapEmptyStateProps> = ({
  projectCount,
  onAddProject,
  className = ''
}) => {
  // 根据项目数量显示不同的状态
  if (projectCount === 0) {
    return (
      <div className={`absolute inset-0 flex items-center justify-center bg-white bg-opacity-90 z-20 ${className}`}>
        <div className="text-center max-w-md mx-auto p-8">
          {/* 插图 */}
          <div className="relative mb-6">
            <div className="w-24 h-24 mx-auto bg-gradient-to-br from-primary-100 to-primary-200 rounded-full flex items-center justify-center">
              <MapPin className="w-12 h-12 text-primary-600" />
            </div>
            <div className="absolute -top-2 -right-2 w-8 h-8 bg-yellow-400 rounded-full flex items-center justify-center">
              <Rocket className="w-4 h-4 text-white" />
            </div>
          </div>

          {/* 标题和描述 */}
          <h3 className="text-xl font-bold text-gray-900 mb-3">
            开启创业生态地图
          </h3>
          <p className="text-gray-600 mb-6 leading-relaxed">
            成为第一个在地图上展示项目的创业者！<br />
            让更多人发现您的创业想法，寻找志同道合的伙伴。
          </p>

          {/* 行动按钮 */}
          <div className="space-y-3">
            <Link
              to="/projects/create"
              className="inline-flex items-center justify-center w-full px-6 py-3 bg-primary-600 text-white font-medium rounded-lg hover:bg-primary-700 transition-colors"
            >
              <Plus className="w-5 h-5 mr-2" />
              发布我的项目
            </Link>
            
            <Link
              to="/projects"
              className="inline-flex items-center justify-center w-full px-6 py-3 border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-50 transition-colors"
            >
              <Users className="w-5 h-5 mr-2" />
              浏览所有项目
            </Link>
          </div>

          {/* 特色说明 */}
          <div className="mt-8 grid grid-cols-1 gap-4 text-sm">
            <div className="flex items-start space-x-3">
              <div className="w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
                <MapPin className="w-3 h-3 text-blue-600" />
              </div>
              <div className="text-left">
                <div className="font-medium text-gray-900">地理位置展示</div>
                <div className="text-gray-500">在地图上直观展示项目位置</div>
              </div>
            </div>
            
            <div className="flex items-start space-x-3">
              <div className="w-6 h-6 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                <Users className="w-3 h-3 text-green-600" />
              </div>
              <div className="text-left">
                <div className="font-medium text-gray-900">智能匹配</div>
                <div className="text-gray-500">基于位置和技能寻找合作伙伴</div>
              </div>
            </div>
            
            <div className="flex items-start space-x-3">
              <div className="w-6 h-6 bg-purple-100 rounded-full flex items-center justify-center flex-shrink-0">
                <Rocket className="w-3 h-3 text-purple-600" />
              </div>
              <div className="text-left">
                <div className="font-medium text-gray-900">生态建设</div>
                <div className="text-gray-500">构建本地创业生态网络</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 项目数量较少时的引导
  if (projectCount < 5) {
    return (
      <div className={`absolute bottom-4 left-1/2 transform -translate-x-1/2 z-20 ${className}`}>
        <div className="bg-white rounded-lg shadow-lg border p-4 max-w-sm">
          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
              <Plus className="w-4 h-4 text-primary-600" />
            </div>
            <div className="flex-1">
              <h4 className="font-medium text-gray-900 mb-1">
                丰富创业地图
              </h4>
              <p className="text-sm text-gray-600 mb-3">
                当前只有 {projectCount} 个项目，邀请更多创业者加入让地图更精彩！
              </p>
              <div className="flex space-x-2">
                <Link
                  to="/projects/create"
                  className="flex-1 px-3 py-2 bg-primary-600 text-white text-sm font-medium rounded hover:bg-primary-700 transition-colors text-center"
                >
                  发布项目
                </Link>
                <button
                  onClick={() => {
                    // 分享功能
                    if (navigator.share) {
                      navigator.share({
                        title: '创业星球 - 创业生态地图',
                        text: '发现身边的创业项目，寻找志同道合的伙伴',
                        url: window.location.href
                      });
                    } else {
                      // 复制链接到剪贴板
                      navigator.clipboard.writeText(window.location.href);
                      alert('链接已复制到剪贴板');
                    }
                  }}
                  className="flex-1 px-3 py-2 border border-gray-300 text-gray-700 text-sm font-medium rounded hover:bg-gray-50 transition-colors text-center"
                >
                  分享
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return null;
};

export default MapEmptyState;