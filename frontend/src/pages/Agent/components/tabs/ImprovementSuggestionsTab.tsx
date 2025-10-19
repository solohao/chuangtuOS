import React, { useState, useEffect } from 'react';
import { Lightbulb, Target, TrendingUp, Users, DollarSign, Clock, CheckCircle, ArrowRight } from 'lucide-react';
import SuggestionsTemplate from '../../../../components/specialized/SuggestionsTemplate';
import { SuggestionsData } from '../../../../../shared/types/suggestions.types';

interface Project {
  id: string;
  name: string;
  score?: number;
  grade?: string;
}

interface ImprovementSuggestionsTabProps {
  currentAnalysis: any;
  selectedProject: Project | null;
  onRequestImprovement?: (historyContent: string) => void; // 新增：请求改进建议的回调
  // 新增：改进建议生成状态
  suggestionsData?: SuggestionsData | null;
  isSuggestionsGenerating?: boolean;
  suggestionsError?: string | null;
  suggestionsProgress?: number;
  onGenerateSuggestions?: () => void;
}

interface Suggestion {
  id: string;
  priority: 'high' | 'medium' | 'low';
  category: string;
  title: string;
  description: string;
  impact: string;
  effort: string;
  timeline: string;
  actionItems: string[];
}

export const ImprovementSuggestionsTab: React.FC<ImprovementSuggestionsTabProps> = ({
  currentAnalysis,
  selectedProject,
  onRequestImprovement,
  suggestionsData,
  isSuggestionsGenerating = false,
  suggestionsError,
  suggestionsProgress = 0,
  onGenerateSuggestions
}) => {
  const [selectedPriority, setSelectedPriority] = useState<'all' | 'high' | 'medium' | 'low'>('all');

  // 创建默认建议数据
  const createDefaultSuggestions = (): Suggestion[] => [
    {
      id: 'market_validation',
      priority: 'high',
      category: '市场验证',
      title: '进行市场需求验证',
      description: '通过用户调研和MVP测试验证市场需求的真实性',
      impact: '高',
      effort: '中',
      timeline: '2-4周',
      actionItems: [
        '设计用户调研问卷',
        '开发最小可行产品(MVP)',
        '收集用户反馈数据',
        '分析市场需求匹配度'
      ]
    },
    {
      id: 'team_building',
      priority: 'high',
      category: '团队建设',
      title: '完善核心团队结构',
      description: '根据项目需求补充关键岗位人才',
      impact: '高',
      effort: '高',
      timeline: '1-3个月',
      actionItems: [
        '明确关键岗位需求',
        '制定人才招募计划',
        '建立团队协作机制',
        '设计激励和股权方案'
      ]
    },
    {
      id: 'business_model',
      priority: 'medium',
      category: '商业模式',
      title: '优化商业模式设计',
      description: '完善价值主张和收入模式',
      impact: '中',
      effort: '中',
      timeline: '3-6周',
      actionItems: [
        '分析目标用户价值需求',
        '设计多元化收入来源',
        '制定定价策略',
        '验证商业模式可行性'
      ]
    },
    {
      id: 'funding_preparation',
      priority: 'medium',
      category: '融资准备',
      title: '准备融资材料',
      description: '完善商业计划书和投资材料',
      impact: '中',
      effort: '中',
      timeline: '4-8周',
      actionItems: [
        '完善商业计划书',
        '准备财务预测模型',
        '制作投资路演PPT',
        '寻找合适的投资人'
      ]
    }
  ];

  // 使用分析结果中的建议或默认建议
  const suggestions = currentAnalysis?.suggestions || createDefaultSuggestions();

  // 移除重复的模拟数据声明

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'low':
        return 'bg-green-100 text-green-800 border-green-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case 'high':
        return '🔥';
      case 'medium':
        return '⚡';
      case 'low':
        return '💡';
      default:
        return '📋';
    }
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case '团队建设':
        return <Users className="w-4 h-4" />;
      case '产品开发':
        return <Target className="w-4 h-4" />;
      case '市场验证':
        return <TrendingUp className="w-4 h-4" />;
      case '商业模式':
        return <DollarSign className="w-4 h-4" />;
      default:
        return <Lightbulb className="w-4 h-4" />;
    }
  };

  const filteredSuggestions = selectedPriority === 'all' 
    ? suggestions 
    : suggestions.filter((s: Suggestion) => s.priority === selectedPriority);

  // 如果正在生成建议，显示生成状态
  if (isSuggestionsGenerating) {
    return (
      <div className="h-full flex flex-col bg-gray-50">
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center max-w-md mx-auto p-6">
            <div className="w-16 h-16 bg-indigo-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <div className="w-8 h-8 border-2 border-indigo-200 border-t-indigo-600 rounded-full animate-spin"></div>
            </div>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">
              正在生成改进建议
            </h2>
            <p className="text-gray-600 mb-4">
              AI正在分析您的项目对话历史，生成个性化的改进建议...
            </p>
            <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
              <div 
                className="bg-indigo-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${suggestionsProgress}%` }}
              ></div>
            </div>
            <div className="text-sm text-gray-500">
              进度：{suggestionsProgress}%
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 如果有错误，显示错误信息
  if (suggestionsError) {
    return (
      <div className="h-full flex items-center justify-center bg-gray-50">
        <div className="text-center max-w-md mx-auto p-6">
          <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Lightbulb className="w-8 h-8 text-red-600" />
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-3">
            生成改进建议失败
          </h2>
          <p className="text-gray-600 mb-4">
            {suggestionsError}
          </p>
          <button
            onClick={onGenerateSuggestions}
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
          >
            重新生成
          </button>
        </div>
      </div>
    );
  }

  // 如果有结构化建议数据，使用新模板
  if (suggestionsData) {
    return (
      <div className="h-full overflow-y-auto bg-gray-50 p-6">
        <SuggestionsTemplate data={suggestionsData} />
      </div>
    );
  }

  // 如果没有建议数据但有对话内容，显示生成按钮
  if (!suggestionsData && !currentAnalysis) {
    return (
      <div className="h-full flex items-center justify-center bg-gray-50">
        <div className="text-center max-w-md mx-auto p-6">
          <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Lightbulb className="w-8 h-8 text-blue-600" />
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-3">
            暂无改进建议
          </h2>
          <p className="text-gray-600 mb-4">
            请先在项目对话中描述您的创业想法，AI将基于对话内容为您生成个性化的改进建议。
          </p>
          {onGenerateSuggestions && (
            <button
              onClick={onGenerateSuggestions}
              className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors mb-4"
            >
              生成改进建议
            </button>
          )}
          <div className="text-sm text-gray-500">
            💡 提示：改进建议将基于您的对话历史智能生成
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full overflow-y-auto bg-gray-50">
      <div className="p-6">
        {/* 头部统计 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">改进建议</h2>
            <div className="text-sm text-gray-500">
              基于评分分析生成 {suggestions.length} 条建议
            </div>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
            <div className="text-center p-4 bg-red-50 rounded-lg">
              <div className="text-2xl font-bold text-red-600 mb-1">
                {suggestions.filter((s: Suggestion) => s.priority === 'high').length}
              </div>
              <div className="text-sm text-gray-600">高优先级</div>
            </div>
            <div className="text-center p-4 bg-yellow-50 rounded-lg">
              <div className="text-2xl font-bold text-yellow-600 mb-1">
                {suggestions.filter((s: Suggestion) => s.priority === 'medium').length}
              </div>
              <div className="text-sm text-gray-600">中优先级</div>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600 mb-1">
                {suggestions.filter((s: Suggestion) => s.priority === 'low').length}
              </div>
              <div className="text-sm text-gray-600">低优先级</div>
            </div>
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <div className="text-2xl font-bold text-blue-600 mb-1">
                {Math.round(suggestions.reduce((acc: number, s: Suggestion) => {
                  const impact = s.impact === '高' ? 3 : s.impact === '中' ? 2 : 1;
                  return acc + impact;
                }, 0) / suggestions.length * 33)}%
              </div>
              <div className="text-sm text-gray-600">预期改进</div>
            </div>
          </div>
          
          {/* 优先级筛选 */}
          <div className="flex gap-2">
            {[
              { key: 'all', label: '全部' },
              { key: 'high', label: '高优先级' },
              { key: 'medium', label: '中优先级' },
              { key: 'low', label: '低优先级' }
            ].map((filter) => (
              <button
                key={filter.key}
                onClick={() => setSelectedPriority(filter.key as any)}
                className={`px-3 py-1 text-sm rounded-full transition-colors ${
                  selectedPriority === filter.key
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                {filter.label}
              </button>
            ))}
          </div>
        </div>

        {/* 建议列表 */}
        <div className="space-y-4">
          {filteredSuggestions.map((suggestion: Suggestion, index: number) => (
            <div key={suggestion.id} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-start gap-4">
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                      {getCategoryIcon(suggestion.category)}
                    </div>
                  </div>
                  
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">{suggestion.title}</h3>
                      <span className={`px-2 py-1 text-xs font-medium rounded-full border ${getPriorityColor(suggestion.priority)}`}>
                        {getPriorityIcon(suggestion.priority)} {suggestion.priority === 'high' ? '高优先级' : suggestion.priority === 'medium' ? '中优先级' : '低优先级'}
                      </span>
                    </div>
                    
                    <p className="text-gray-600 mb-3">{suggestion.description}</p>
                    
                    <div className="flex items-center gap-6 text-sm text-gray-500 mb-4">
                      <div className="flex items-center gap-1">
                        <TrendingUp className="w-4 h-4" />
                        <span>影响: {suggestion.impact}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Target className="w-4 h-4" />
                        <span>难度: {suggestion.effort}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Clock className="w-4 h-4" />
                        <span>周期: {suggestion.timeline}</span>
                      </div>
                    </div>
                  </div>
                </div>
                
                <div className="text-2xl font-bold text-gray-300">
                  {String(index + 1).padStart(2, '0')}
                </div>
              </div>
              
              {/* 行动项目 */}
              <div className="border-t border-gray-100 pt-4">
                <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-green-600" />
                  具体行动项目
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {suggestion.actionItems.map((item: string, itemIndex: number) => (
                    <div key={itemIndex} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                      <div className="w-5 h-5 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-xs font-medium flex-shrink-0 mt-0.5">
                        {itemIndex + 1}
                      </div>
                      <span className="text-sm text-gray-700">{item}</span>
                    </div>
                  ))}
                </div>
              </div>
              
              {/* 操作按钮 */}
              <div className="border-t border-gray-100 pt-4 mt-4">
                <div className="flex items-center justify-between">
                  <div className="text-sm text-gray-500">
                    预计完成时间: {suggestion.timeline}
                  </div>
                  <div className="flex gap-2">
                    <button className="px-3 py-1 text-sm border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
                      稍后处理
                    </button>
                    <button className="px-3 py-1 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-1">
                      开始执行
                      <ArrowRight className="w-3 h-3" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* 总结和下一步 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mt-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">实施建议</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-medium text-gray-900 mb-3">优先实施顺序</h4>
              <ol className="space-y-2 text-sm text-gray-600">
                <li className="flex items-start gap-2">
                  <span className="w-5 h-5 bg-red-100 text-red-600 rounded-full flex items-center justify-center text-xs font-medium flex-shrink-0">1</span>
                  <span>先解决高优先级问题，特别是团队建设</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="w-5 h-5 bg-yellow-100 text-yellow-600 rounded-full flex items-center justify-center text-xs font-medium flex-shrink-0">2</span>
                  <span>并行推进产品开发和市场验证</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="w-5 h-5 bg-green-100 text-green-600 rounded-full flex items-center justify-center text-xs font-medium flex-shrink-0">3</span>
                  <span>完善商业模式和合规准备</span>
                </li>
              </ol>
            </div>
            
            <div>
              <h4 className="font-medium text-gray-900 mb-3">关键成功因素</h4>
              <ul className="space-y-2 text-sm text-gray-600">
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-blue-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>确保充足的资金支持改进计划</span>
                </li>
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-blue-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>建立明确的时间节点和里程碑</span>
                </li>
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-blue-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>定期评估进展并调整策略</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};