import React from 'react';
import { Clock, CheckCircle, Loader, AlertCircle, Bot, TrendingUp } from 'lucide-react';

interface AnalysisStep {
  id: string;
  name: string;
  description: string;
  status: 'waiting' | 'running' | 'completed' | 'error';
  progress?: number;
  estimatedTime?: number;
  agentName?: string;
  details?: string;
}

interface AnalysisProgressTabProps {
  currentAnalysis: any;
  isAnalyzing: boolean;
}

export const AnalysisProgressTab: React.FC<AnalysisProgressTabProps> = ({
  currentAnalysis,
  isAnalyzing
}) => {
  // 分析步骤数据 - 根据分析状态动态显示
  const analysisSteps: AnalysisStep[] = [
    {
      id: 'intent_analysis',
      name: '意图分析',
      description: '分析用户需求和项目意图',
      status: currentAnalysis ? 'completed' : 'waiting',
      agentName: '意图分析智能体',
      details: currentAnalysis ? '已识别项目类型和核心需求' : '等待开始分析'
    },
    {
      id: 'requirement_analysis',
      name: '需求分析',
      description: '深度分析项目需求和可行性',
      status: isAnalyzing ? 'running' : currentAnalysis ? 'completed' : 'waiting',
      progress: isAnalyzing ? 75 : currentAnalysis ? 100 : 0,
      agentName: '需求分析智能体',
      details: isAnalyzing ? '正在分析目标用户群体...' : currentAnalysis ? '需求分析完成' : '等待开始分析'
    },
    {
      id: 'swot_analysis',
      name: 'SWOT分析',
      description: '分析项目优势、劣势、机会和威胁',
      status: isAnalyzing ? 'waiting' : currentAnalysis ? 'completed' : 'waiting',
      estimatedTime: 15,
      agentName: 'SWOT分析智能体',
      details: currentAnalysis ? 'SWOT分析完成' : '等待开始分析'
    },
    {
      id: 'business_canvas',
      name: '商业模式分析',
      description: '分析商业模式画布九大要素',
      status: isAnalyzing ? 'waiting' : currentAnalysis ? 'completed' : 'waiting',
      estimatedTime: 20,
      agentName: '商业模式智能体',
      details: currentAnalysis ? '商业模式分析完成' : '等待开始分析'
    },
    {
      id: 'hypothesis_validation',
      name: '假设验证',
      description: '验证四层创业假设的有效性',
      status: isAnalyzing ? 'waiting' : currentAnalysis ? 'completed' : 'waiting',
      estimatedTime: 12,
      agentName: '假设验证智能体',
      details: currentAnalysis ? '假设验证完成' : '等待开始分析'
    },
    {
      id: 'scoring',
      name: '综合评分',
      description: '计算项目综合评分和等级',
      status: isAnalyzing ? 'waiting' : currentAnalysis ? 'completed' : 'waiting',
      estimatedTime: 10,
      agentName: '评分引擎',
      details: currentAnalysis ? '评分计算完成' : '等待开始分析'
    }
  ];

  const getStepIcon = (step: AnalysisStep) => {
    switch (step.status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'running':
        return <Loader className="w-5 h-5 text-blue-500 animate-spin" />;
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-500" />;
      default:
        return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-700 bg-green-50 border-green-200';
      case 'running':
        return 'text-blue-700 bg-blue-50 border-blue-200';
      case 'error':
        return 'text-red-700 bg-red-50 border-red-200';
      default:
        return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const overallProgress = analysisSteps.reduce((acc, step) => {
    if (step.status === 'completed') return acc + 20;
    if (step.status === 'running' && step.progress) return acc + (step.progress / 100) * 20;
    return acc;
  }, 0);

  const estimatedRemaining = analysisSteps
    .filter(step => step.status === 'waiting')
    .reduce((acc, step) => acc + (step.estimatedTime || 0), 0);

  // 移除等待状态，始终显示完整的分析进度界面

  return (
    <div className="h-full overflow-y-auto bg-gray-50">
      <div className="p-6">
        {/* 总体进度 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">分析进度</h2>
            <div className="flex items-center gap-2 text-sm text-gray-600">
              {isAnalyzing && (
                <>
                  <Loader className="w-4 h-4 animate-spin" />
                  <span>预计剩余 {estimatedRemaining}s</span>
                </>
              )}
            </div>
          </div>

          {/* 总体进度条 */}
          <div className="mb-6">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>整体进度</span>
              <span>{Math.round(overallProgress)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-3">
              <div
                className="bg-gradient-to-r from-blue-500 to-purple-600 h-3 rounded-full transition-all duration-500"
                style={{ width: `${overallProgress}%` }}
              />
            </div>
          </div>

          {/* 当前状态 */}
          {isAnalyzing && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex items-center gap-3">
                <Bot className="w-5 h-5 text-blue-600" />
                <div>
                  <h3 className="font-medium text-blue-900">AI正在分析中...</h3>
                  <p className="text-sm text-blue-700">
                    {analysisSteps.find(s => s.status === 'running')?.details || '正在处理您的项目信息'}
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* 详细步骤 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">分析步骤</h3>
          
          <div className="space-y-4">
            {analysisSteps.map((step, index) => (
              <div key={step.id} className="relative">
                {/* 连接线 */}
                {index < analysisSteps.length - 1 && (
                  <div className="absolute left-6 top-12 w-px h-8 bg-gray-200" />
                )}
                
                <div className={`
                  flex items-start gap-4 p-4 rounded-lg border transition-all duration-200
                  ${getStatusColor(step.status)}
                `}>
                  <div className="flex-shrink-0 mt-1">
                    {getStepIcon(step)}
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium text-gray-900">{step.name}</h4>
                      <div className="flex items-center gap-2 text-sm">
                        {step.status === 'waiting' && step.estimatedTime && (
                          <span className="text-gray-500">~{step.estimatedTime}s</span>
                        )}
                        {step.status === 'running' && step.progress && (
                          <span className="text-blue-600 font-medium">{step.progress}%</span>
                        )}
                        {step.status === 'completed' && (
                          <span className="text-green-600 font-medium">完成</span>
                        )}
                      </div>
                    </div>
                    
                    <p className="text-sm text-gray-600 mb-2">{step.description}</p>
                    
                    {step.agentName && (
                      <div className="flex items-center gap-2 text-xs text-gray-500">
                        <Bot className="w-3 h-3" />
                        <span>{step.agentName}</span>
                      </div>
                    )}
                    
                    {step.details && (
                      <p className="text-sm text-gray-700 mt-2 font-medium">{step.details}</p>
                    )}
                    
                    {/* 步骤进度条 */}
                    {step.status === 'running' && step.progress !== undefined && (
                      <div className="mt-3">
                        <div className="w-full bg-gray-200 rounded-full h-1.5">
                          <div
                            className="bg-blue-500 h-1.5 rounded-full transition-all duration-300"
                            style={{ width: `${step.progress}%` }}
                          />
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* 分析结果预览 */}
        {currentAnalysis && !isAnalyzing && (
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mt-6">
            <div className="flex items-center gap-3 mb-4">
              <TrendingUp className="w-5 h-5 text-green-600" />
              <h3 className="text-lg font-semibold text-gray-900">分析完成</h3>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600 mb-1">
                  {currentAnalysis.scoring?.total_score || '--'}
                </div>
                <div className="text-sm text-gray-600">综合评分</div>
              </div>
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <div className="text-2xl font-bold text-green-600 mb-1">
                  {currentAnalysis.scoring?.grade || '--'}
                </div>
                <div className="text-sm text-gray-600">项目等级</div>
              </div>
              <div className="text-center p-4 bg-purple-50 rounded-lg">
                <div className="text-2xl font-bold text-purple-600 mb-1">
                  {currentAnalysis.scoring?.success_probability ? 
                    `${Math.round(currentAnalysis.scoring.success_probability)}%` : '--'}
                </div>
                <div className="text-sm text-gray-600">成功概率</div>
              </div>
            </div>
            
            <p className="text-sm text-gray-600 text-center">
              点击"评分仪表板"标签页查看详细评分结果
            </p>
          </div>
        )}
      </div>
    </div>
  );
};