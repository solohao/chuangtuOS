import React, { useState } from 'react';
import { Bot, TrendingUp, Users, Calendar, Target, Sparkles, Send, Paperclip, Mic } from 'lucide-react';

interface Project {
  id: string;
  name: string;
  status: 'active' | 'paused' | 'completed';
  progress: number;
  score?: number;
  grade?: string;
}

interface ProjectOverviewTabProps {
  selectedProject: Project | null;
  currentAnalysis: any;
  onStartChat?: (message?: string) => void; // 修改：支持传递消息内容
}

export const ProjectOverviewTab: React.FC<ProjectOverviewTabProps> = ({
  selectedProject,
  currentAnalysis,
  onStartChat
}) => {
  const [inputMessage, setInputMessage] = useState('');

  const handleSendMessage = () => {
    if (inputMessage.trim() && onStartChat) {
      onStartChat(inputMessage.trim());
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleQuickSuggestionClick = (suggestion: string) => {
    if (onStartChat) {
      onStartChat(suggestion);
    }
  };
  if (!selectedProject) {
    return (
      <div className="h-full flex items-center justify-center bg-gradient-to-br from-blue-50 to-purple-50">
        <div className="text-center max-w-2xl mx-auto p-6">
          <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center mx-auto mb-4">
            <Sparkles className="w-8 h-8 text-white" />
          </div>

          <h1 className="text-2xl font-bold text-gray-900 mb-3">
            欢迎使用AI创业分析助手
          </h1>

          <p className="text-base text-gray-600 mb-6">
            智能分析 · 实时评分 · 专业建议
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                  <TrendingUp className="w-4 h-4 text-blue-600" />
                </div>
                <h3 className="text-base font-semibold text-gray-900">智能分析</h3>
              </div>
              <p className="text-gray-600 text-sm">
                基于AI的多维度项目分析，包括市场潜力、技术可行性、商业模式等6大维度评估
              </p>
            </div>

            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center">
                  <Target className="w-4 h-4 text-green-600" />
                </div>
                <h3 className="text-base font-semibold text-gray-900">实时评分</h3>
              </div>
              <p className="text-gray-600 text-sm">
                实时生成项目综合评分和等级评定，提供量化的项目可行性评估结果
              </p>
            </div>

            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center">
                  <Bot className="w-4 h-4 text-purple-600" />
                </div>
                <h3 className="text-base font-semibold text-gray-900">专业建议</h3>
              </div>
              <p className="text-gray-600 text-sm">
                基于分析结果提供具体的改进建议和下一步行动计划，助力项目成功
              </p>
            </div>

            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-8 h-8 bg-orange-100 rounded-lg flex items-center justify-center">
                  <Users className="w-4 h-4 text-orange-600" />
                </div>
                <h3 className="text-base font-semibold text-gray-900">资源匹配</h3>
              </div>
              <p className="text-gray-600 text-sm">
                智能匹配相关政策支持、孵化器资源和投资机会，加速项目发展
              </p>
            </div>
          </div>

          {/* 快捷选项 - 单行显示 */}
          <div className="mb-4">
            <p className="text-sm text-gray-500 mb-3">快速开始：</p>
            <div className="flex flex-wrap gap-2">
              {[
                '分析创业可行性',
                '评估市场潜力', 
                '商业模式建议',
                '风险评估',
                '资源匹配'
              ].map((option, index) => (
                <button
                  key={index}
                  onClick={() => handleQuickSuggestionClick(option)}
                  className="px-3 py-1.5 text-sm bg-gradient-to-r from-blue-50 to-purple-50 hover:from-blue-100 hover:to-purple-100 text-gray-700 rounded-full border border-blue-200 transition-colors"
                >
                  {option}
                </button>
              ))}
            </div>
          </div>

          {/* 对话输入框 */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
            <div className="p-4">
              <div className="flex items-end gap-3">
                <div className="flex-1 relative">
                  <textarea
                    value={inputMessage}
                    onChange={(e) => setInputMessage(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="描述您的创业想法，AI团队将为您提供专业分析和实时评估..."
                    className="w-full px-4 py-3 pr-12 border border-gray-300 rounded-xl resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                    rows={1}
                    style={{ minHeight: '48px', maxHeight: '120px' }}
                  />
                  <div className="absolute right-3 bottom-3 flex items-center gap-1">
                    <button
                      className="p-1 text-gray-400 hover:text-gray-600 transition-colors"
                      title="附件"
                    >
                      <Paperclip className="w-4 h-4" />
                    </button>
                    <button
                      className="p-1 text-gray-400 hover:text-gray-600 transition-colors"
                      title="语音输入"
                    >
                      <Mic className="w-4 h-4" />
                    </button>
                  </div>
                </div>
                <button
                  onClick={handleSendMessage}
                  disabled={!inputMessage.trim()}
                  className="w-12 h-12 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white rounded-full flex items-center justify-center transition-colors"
                  title="发送消息"
                >
                  <Send className="w-5 h-5" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full overflow-y-auto bg-gray-50">
      <div className="p-6">
        {/* 项目基本信息 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
          <div className="flex items-start justify-between mb-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 mb-2">{selectedProject.name}</h1>
              <div className="flex items-center gap-4 text-sm text-gray-600">
                <div className="flex items-center gap-1">
                  <div className={`w-2 h-2 rounded-full ${selectedProject.status === 'active' ? 'bg-green-500' :
                      selectedProject.status === 'paused' ? 'bg-yellow-500' :
                        'bg-blue-500'
                    }`}></div>
                  <span>状态: {
                    selectedProject.status === 'active' ? '进行中' :
                      selectedProject.status === 'paused' ? '暂停' :
                        '已完成'
                  }</span>
                </div>
                <div className="flex items-center gap-1">
                  <Calendar className="w-4 h-4" />
                  <span>创建时间: {new Date().toLocaleDateString()}</span>
                </div>
              </div>
            </div>

            {selectedProject.score && (
              <div className="text-right">
                <div className="text-3xl font-bold text-blue-600">{selectedProject.score}</div>
                <div className="text-sm text-gray-500">{selectedProject.grade}级项目</div>
              </div>
            )}
          </div>

          {/* 进度条 */}
          <div className="mb-4">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>项目进度</span>
              <span>{selectedProject.progress}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${selectedProject.progress}%` }}
              />
            </div>
          </div>

          {/* 快速操作 */}
          <div className="flex gap-3">
            <button className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium">
              开始分析
            </button>
            <button className="flex-1 border border-gray-300 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-50 transition-colors text-sm font-medium">
              查看历史
            </button>
            <button className="flex-1 border border-gray-300 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-50 transition-colors text-sm font-medium">
              导出报告
            </button>
          </div>
        </div>

        {/* 分析概览 */}
        {currentAnalysis && (
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">最新分析概览</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600 mb-1">
                  {currentAnalysis.scoring?.total_score || '--'}
                </div>
                <div className="text-sm text-gray-600">综合评分</div>
              </div>
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <div className="text-2xl font-bold text-green-600 mb-1">
                  {currentAnalysis.scoring?.success_probability ?
                    `${Math.round(currentAnalysis.scoring.success_probability)}%` : '--'}
                </div>
                <div className="text-sm text-gray-600">成功概率</div>
              </div>
              <div className="text-center p-4 bg-orange-50 rounded-lg">
                <div className="text-2xl font-bold text-orange-600 mb-1">
                  {currentAnalysis.scoring?.risk_level || '--'}
                </div>
                <div className="text-sm text-gray-600">风险等级</div>
              </div>
            </div>
          </div>
        )}

        {/* 使用指南 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">使用指南</h2>
          <div className="space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium flex-shrink-0">
                1
              </div>
              <div>
                <h3 className="font-medium text-gray-900 mb-1">描述项目想法</h3>
                <p className="text-sm text-gray-600">在右侧AI助手中详细描述您的创业项目，包括目标用户、解决的问题、商业模式等</p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium flex-shrink-0">
                2
              </div>
              <div>
                <h3 className="font-medium text-gray-900 mb-1">查看分析进度</h3>
                <p className="text-sm text-gray-600">AI将自动分析您的项目，您可以在"分析进度"标签页实时查看分析过程</p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium flex-shrink-0">
                3
              </div>
              <div>
                <h3 className="font-medium text-gray-900 mb-1">获得评分和建议</h3>
                <p className="text-sm text-gray-600">分析完成后，查看"评分仪表板"了解项目评分，在"改进建议"中获取专业建议</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};