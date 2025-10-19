import React, { useState } from 'react';
import { 
  Lightbulb, Target, TrendingUp, Users, DollarSign, Clock, CheckCircle, 
  ArrowRight, AlertTriangle, Calendar, BookOpen, Link, User, Wrench,
  Trophy, BarChart3, MapPin, Zap, Star, Shield, ChevronDown, ChevronUp
} from 'lucide-react';
import { SuggestionsData, SuggestionItem, Milestone } from '../../../../shared/types/suggestions.types';

interface SuggestionsTemplateProps {
  data: SuggestionsData;
  className?: string;
}

export const SuggestionsTemplate: React.FC<SuggestionsTemplateProps> = ({ data, className = '' }) => {
  const [selectedPriority, setSelectedPriority] = useState<'all' | 'high' | 'medium' | 'low'>('all');
  const [selectedTimeframe, setSelectedTimeframe] = useState<'all' | 'immediate' | 'shortTerm' | 'longTerm'>('all');
  const [expandedSuggestions, setExpandedSuggestions] = useState<Set<string>>(new Set());

  const toggleSuggestionExpanded = (id: string) => {
    const newExpanded = new Set(expandedSuggestions);
    if (newExpanded.has(id)) {
      newExpanded.delete(id);
    } else {
      newExpanded.add(id);
    }
    setExpandedSuggestions(newExpanded);
  };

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

  const getImpactColor = (impact: string) => {
    switch (impact) {
      case 'high':
        return 'text-red-600';
      case 'medium':
        return 'text-yellow-600';
      case 'low':
        return 'text-green-600';
      default:
        return 'text-gray-600';
    }
  };

  const getStageColor = (stage: string) => {
    switch (stage) {
      case 'ideation':
        return 'bg-purple-100 text-purple-800';
      case 'validation':
        return 'bg-blue-100 text-blue-800';
      case 'development':
        return 'bg-yellow-100 text-yellow-800';
      case 'launch':
        return 'bg-green-100 text-green-800';
      case 'growth':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case '团队建设':
      case '团队':
        return <Users className="w-4 h-4" />;
      case '产品开发':
      case '产品':
        return <Target className="w-4 h-4" />;
      case '市场验证':
      case '市场分析':
      case '市场':
        return <TrendingUp className="w-4 h-4" />;
      case '商业模式':
      case '商业规划':
      case '商业':
        return <DollarSign className="w-4 h-4" />;
      case '资金筹集':
      case '融资':
        return <BarChart3 className="w-4 h-4" />;
      default:
        return <Lightbulb className="w-4 h-4" />;
    }
  };

  // 获取所有建议并应用筛选
  const getAllSuggestions = () => {
    let allSuggestions: (SuggestionItem & { timeframe: string })[] = [];
    
    if (selectedTimeframe === 'all' || selectedTimeframe === 'immediate') {
      allSuggestions.push(...data.suggestions.immediate.map(s => ({...s, timeframe: 'immediate'})));
    }
    if (selectedTimeframe === 'all' || selectedTimeframe === 'shortTerm') {
      allSuggestions.push(...data.suggestions.shortTerm.map(s => ({...s, timeframe: 'shortTerm'})));
    }
    if (selectedTimeframe === 'all' || selectedTimeframe === 'longTerm') {
      allSuggestions.push(...data.suggestions.longTerm.map(s => ({...s, timeframe: 'longTerm'})));
    }

    if (selectedPriority !== 'all') {
      allSuggestions = allSuggestions.filter(s => s.priority === selectedPriority);
    }

    return allSuggestions;
  };

  const filteredSuggestions = getAllSuggestions();
  const totalSuggestions = data.suggestions.immediate.length + data.suggestions.shortTerm.length + data.suggestions.longTerm.length;

  const getTimeframeName = (timeframe: string) => {
    switch (timeframe) {
      case 'immediate': return '立即行动';
      case 'shortTerm': return '短期计划';
      case 'longTerm': return '长期规划';
      default: return timeframe;
    }
  };

  return (
    <div className={`suggestions-template bg-gray-50 ${className}`}>
      {/* 头部概览 */}
      <div className="bg-gradient-to-r from-indigo-600 to-purple-700 text-white p-6 rounded-lg mb-6">
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold mb-2">创业改进建议</h1>
            <div className="flex items-center gap-4 mb-4">
              <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStageColor(data.projectAnalysis.stage.currentStage)}`}>
                {data.projectAnalysis.stage.currentStage === 'ideation' ? '想法阶段' :
                 data.projectAnalysis.stage.currentStage === 'validation' ? '验证阶段' :
                 data.projectAnalysis.stage.currentStage === 'development' ? '开发阶段' :
                 data.projectAnalysis.stage.currentStage === 'launch' ? '启动阶段' :
                 data.projectAnalysis.stage.currentStage === 'growth' ? '增长阶段' : '未知阶段'}
              </span>
              <div className="text-white/80">
                当前重点：{data.projectAnalysis.currentFocus}
              </div>
            </div>
            <div className="text-indigo-100">
              基于对话分析生成 {totalSuggestions} 条个性化建议 • 
              可信度：{data.metadata.confidenceScore}%
            </div>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold">{data.projectAnalysis.stage.stageProgress}%</div>
            <div className="text-indigo-200 text-sm">阶段进度</div>
          </div>
        </div>
      </div>

      {/* 项目现状分析 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
        <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <BarChart3 className="w-5 h-5" />
            项目现状分析
          </h3>
        </div>
        <div className="p-6">
          {/* SWOT分析网格 */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
            {/* 优势 */}
            <div className="bg-green-50 p-4 rounded-lg">
              <h4 className="font-medium text-green-800 mb-3 flex items-center gap-2">
                <Star className="w-4 h-4" />
                项目优势
              </h4>
              <ul className="space-y-2">
                {data.projectAnalysis.strengths.map((strength, idx) => (
                  <li key={idx} className="text-sm text-green-700 flex items-start gap-2">
                    <span className="text-green-500 mt-1">✓</span>
                    {strength}
                  </li>
                ))}
              </ul>
            </div>

            {/* 不足 */}
            <div className="bg-red-50 p-4 rounded-lg">
              <h4 className="font-medium text-red-800 mb-3 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4" />
                待改进项
              </h4>
              <ul className="space-y-2">
                {data.projectAnalysis.weaknesses.map((weakness, idx) => (
                  <li key={idx} className="text-sm text-red-700 flex items-start gap-2">
                    <span className="text-red-500 mt-1">•</span>
                    {weakness}
                  </li>
                ))}
              </ul>
            </div>

            {/* 机会 */}
            <div className="bg-blue-50 p-4 rounded-lg">
              <h4 className="font-medium text-blue-800 mb-3 flex items-center gap-2">
                <Target className="w-4 h-4" />
                市场机会
              </h4>
              <ul className="space-y-2">
                {data.projectAnalysis.opportunities.map((opportunity, idx) => (
                  <li key={idx} className="text-sm text-blue-700 flex items-start gap-2">
                    <span className="text-blue-500 mt-1">→</span>
                    {opportunity}
                  </li>
                ))}
              </ul>
            </div>

            {/* 威胁 */}
            <div className="bg-yellow-50 p-4 rounded-lg">
              <h4 className="font-medium text-yellow-800 mb-3 flex items-center gap-2">
                <Shield className="w-4 h-4" />
                潜在风险
              </h4>
              <ul className="space-y-2">
                {data.projectAnalysis.threats.map((threat, idx) => (
                  <li key={idx} className="text-sm text-yellow-700 flex items-start gap-2">
                    <span className="text-yellow-500 mt-1">⚠</span>
                    {threat}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* 主要挑战 */}
          <div className="bg-gray-50 p-4 rounded-lg">
            <h4 className="font-medium text-gray-800 mb-3">主要挑战</h4>
            <div className="flex flex-wrap gap-2">
              {data.projectAnalysis.mainChallenges.map((challenge, idx) => (
                <span key={idx} className="px-3 py-1 bg-gray-200 text-gray-700 rounded-full text-sm">
                  {challenge}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* 建议统计和筛选 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
        <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">改进建议概览</h3>
        </div>
        <div className="p-6">
          {/* 统计卡片 */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            <div className="text-center p-4 bg-red-50 rounded-lg">
              <div className="text-2xl font-bold text-red-600 mb-1">
                {data.suggestions.immediate.length}
              </div>
              <div className="text-sm text-gray-600">立即行动</div>
            </div>
            <div className="text-center p-4 bg-yellow-50 rounded-lg">
              <div className="text-2xl font-bold text-yellow-600 mb-1">
                {data.suggestions.shortTerm.length}
              </div>
              <div className="text-sm text-gray-600">短期计划</div>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600 mb-1">
                {data.suggestions.longTerm.length}
              </div>
              <div className="text-sm text-gray-600">长期规划</div>
            </div>
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <div className="text-2xl font-bold text-blue-600 mb-1">
                {totalSuggestions}
              </div>
              <div className="text-sm text-gray-600">总建议数</div>
            </div>
          </div>

          {/* 筛选器 */}
          <div className="flex flex-wrap gap-4">
            {/* 时间范围筛选 */}
            <div className="flex gap-2">
              <span className="text-sm text-gray-500 self-center">时间:</span>
              {[
                { key: 'all', label: '全部' },
                { key: 'immediate', label: '立即' },
                { key: 'shortTerm', label: '短期' },
                { key: 'longTerm', label: '长期' }
              ].map((filter) => (
                <button
                  key={filter.key}
                  onClick={() => setSelectedTimeframe(filter.key as any)}
                  className={`px-3 py-1 text-sm rounded-full transition-colors ${
                    selectedTimeframe === filter.key
                      ? 'bg-indigo-600 text-white'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  {filter.label}
                </button>
              ))}
            </div>

            {/* 优先级筛选 */}
            <div className="flex gap-2">
              <span className="text-sm text-gray-500 self-center">优先级:</span>
              {[
                { key: 'all', label: '全部' },
                { key: 'high', label: '高' },
                { key: 'medium', label: '中' },
                { key: 'low', label: '低' }
              ].map((filter) => (
                <button
                  key={filter.key}
                  onClick={() => setSelectedPriority(filter.key as any)}
                  className={`px-3 py-1 text-sm rounded-full transition-colors ${
                    selectedPriority === filter.key
                      ? 'bg-indigo-600 text-white'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  {filter.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* 建议列表 */}
      <div className="space-y-4 mb-6">
        {filteredSuggestions.map((suggestion, index) => (
          <div key={suggestion.id} className="bg-white rounded-lg shadow-sm border border-gray-200">
            <div className="p-6">
              {/* 建议头部 */}
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-start gap-4 flex-1">
                  <div className="flex-shrink-0">
                    <div className="w-10 h-10 bg-indigo-100 rounded-lg flex items-center justify-center">
                      {getCategoryIcon(suggestion.category)}
                    </div>
                  </div>
                  
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">{suggestion.title}</h3>
                      <span className={`px-2 py-1 text-xs font-medium rounded-full border ${getPriorityColor(suggestion.priority)}`}>
                        {suggestion.priority === 'high' ? '高优先级' : 
                         suggestion.priority === 'medium' ? '中优先级' : '低优先级'}
                      </span>
                      <span className="px-2 py-1 text-xs bg-gray-100 text-gray-600 rounded-full">
                        {getTimeframeName(suggestion.timeframe)}
                      </span>
                    </div>
                    
                    <p className="text-gray-600 mb-3">{suggestion.description}</p>
                    
                    <div className="flex items-center gap-6 text-sm text-gray-500">
                      <div className="flex items-center gap-1">
                        <TrendingUp className="w-4 h-4" />
                        <span className={getImpactColor(suggestion.impact)}>
                          影响: {suggestion.impact === 'high' ? '高' : suggestion.impact === 'medium' ? '中' : '低'}
                        </span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Target className="w-4 h-4" />
                        <span>难度: {suggestion.effort === 'high' ? '高' : suggestion.effort === 'medium' ? '中' : '低'}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Clock className="w-4 h-4" />
                        <span>周期: {suggestion.timeline}</span>
                      </div>
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center gap-2">
                  <div className="text-2xl font-bold text-gray-300">
                    {String(index + 1).padStart(2, '0')}
                  </div>
                  <button
                    onClick={() => toggleSuggestionExpanded(suggestion.id)}
                    className="p-1 text-gray-400 hover:text-gray-600"
                  >
                    {expandedSuggestions.has(suggestion.id) ? 
                      <ChevronUp className="w-5 h-5" /> : 
                      <ChevronDown className="w-5 h-5" />
                    }
                  </button>
                </div>
              </div>

              {/* 展开内容 */}
              {expandedSuggestions.has(suggestion.id) && (
                <div className="border-t border-gray-100 pt-4 space-y-4">
                  {/* 行动项目 */}
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                      <CheckCircle className="w-4 h-4 text-green-600" />
                      具体行动项目
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      {suggestion.actionItems.map((item, itemIndex) => (
                        <div key={itemIndex} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                          <div className="w-5 h-5 bg-indigo-100 text-indigo-600 rounded-full flex items-center justify-center text-xs font-medium flex-shrink-0 mt-0.5">
                            {itemIndex + 1}
                          </div>
                          <span className="text-sm text-gray-700">{item}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* 预期结果和成功指标 */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                        <Trophy className="w-4 h-4 text-yellow-600" />
                        预期结果
                      </h4>
                      <p className="text-sm text-gray-600 bg-yellow-50 p-3 rounded-lg">
                        {suggestion.expectedOutcome}
                      </p>
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                        <BarChart3 className="w-4 h-4 text-blue-600" />
                        成功指标
                      </h4>
                      <ul className="space-y-1">
                        {suggestion.successMetrics.map((metric, idx) => (
                          <li key={idx} className="text-sm text-gray-600 bg-blue-50 p-2 rounded">
                            • {metric}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {/* 资源推荐 */}
                  {suggestion.resources && (
                    <div>
                      <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                        <Wrench className="w-4 h-4 text-purple-600" />
                        推荐资源
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {suggestion.resources.tools && suggestion.resources.tools.length > 0 && (
                          <div>
                            <h5 className="text-sm font-medium text-gray-700 mb-2">工具</h5>
                            <div className="space-y-1">
                              {suggestion.resources.tools.map((tool, idx) => (
                                <div key={idx} className="text-xs bg-purple-50 text-purple-700 px-2 py-1 rounded">
                                  {tool}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                        {suggestion.resources.links && suggestion.resources.links.length > 0 && (
                          <div>
                            <h5 className="text-sm font-medium text-gray-700 mb-2">链接</h5>
                            <div className="space-y-1">
                              {suggestion.resources.links.map((link, idx) => (
                                <div key={idx} className="text-xs bg-blue-50 text-blue-700 px-2 py-1 rounded">
                                  {link}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                        {suggestion.resources.contacts && suggestion.resources.contacts.length > 0 && (
                          <div>
                            <h5 className="text-sm font-medium text-gray-700 mb-2">联系人</h5>
                            <div className="space-y-1">
                              {suggestion.resources.contacts.map((contact, idx) => (
                                <div key={idx} className="text-xs bg-green-50 text-green-700 px-2 py-1 rounded">
                                  {contact}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              )}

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
                    <button className="px-3 py-1 text-sm bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors flex items-center gap-1">
                      开始执行
                      <ArrowRight className="w-3 h-3" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* 发展路线图 */}
      {data.roadmap.milestones.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
          <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <MapPin className="w-5 h-5" />
              发展路线图
            </h3>
          </div>
          <div className="p-6">
            <div className="mb-4">
              <div className="flex items-center gap-4 text-sm text-gray-600">
                <span>当前阶段: <strong>{data.roadmap.currentPhase}</strong></span>
                <span>下一阶段: <strong>{data.roadmap.nextPhase}</strong></span>
                <span>预计时间线: <strong>{data.roadmap.estimatedTimeline}</strong></span>
              </div>
            </div>
            
            <div className="space-y-4">
              {data.roadmap.milestones.map((milestone, index) => (
                <div key={milestone.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <h4 className="font-medium text-gray-900">{milestone.title}</h4>
                        <span className={`px-2 py-1 text-xs rounded-full ${
                          milestone.status === 'completed' ? 'bg-green-100 text-green-800' :
                          milestone.status === 'in_progress' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {milestone.status === 'completed' ? '已完成' :
                           milestone.status === 'in_progress' ? '进行中' : '待开始'}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mb-3">{milestone.description}</p>
                      <div className="text-xs text-gray-500">
                        目标时间: {milestone.targetDate}
                      </div>
                    </div>
                    <div className="text-lg font-bold text-gray-300">
                      {String(index + 1).padStart(2, '0')}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* 元信息 */}
      <div className="text-center text-sm text-gray-500 border-t border-gray-200 pt-4">
        <p>建议版本：{data.metadata.version} | 会话ID：{data.metadata.sessionId}</p>
        <p className="mt-1">由创业星球智能引导系统生成 • 数据质量：{data.metadata.dataQuality}</p>
        <p className="text-xs text-gray-400 mt-1">
          生成时间：{new Date(data.metadata.generatedAt).toLocaleString()}
        </p>
      </div>
    </div>
  );
};

export default SuggestionsTemplate;
