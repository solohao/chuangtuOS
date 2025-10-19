import React from 'react';
import { TrendingUp, TrendingDown, Minus, Award, AlertTriangle, Target, BarChart3 } from 'lucide-react';

interface Project {
  id: string;
  name: string;
  score?: number;
  grade?: string;
}

interface DimensionScore {
  score: number;
  weight: number;
  description: string;
  factors?: string[];
}

// 导入四层假设状态接口
import { type HypothesesState, type HypothesisLayer } from '../../../../services/hypothesesService';

interface RealTimeHypothesesData {
  hypotheses: HypothesesState;
  keywords: string[];
  confidence: number;
  completeness: number;
  consistency: number;
  lastUpdated: string;
}

interface ScoringDashboardTabProps {
  currentAnalysis: any;
  selectedProject: Project | null;
  dashboardData?: any; // 保留原有的仪表板数据
  realTimeHypotheses?: RealTimeHypothesesData | null; // 新增：实时假设状态
}

export const ScoringDashboardTab: React.FC<ScoringDashboardTabProps> = ({
  currentAnalysis,
  selectedProject,
  dashboardData,
  realTimeHypotheses
}) => {
  // 优先使用实时假设数据，然后是仪表板数据，最后是分析结果
  const scoringData = dashboardData || currentAnalysis?.scoring;

  // 如果有实时假设数据，将其转换为评分数据格式
  const getHypothesesBasedScoringData = () => {
    if (!realTimeHypotheses?.hypotheses) return null;

    const hypotheses = realTimeHypotheses.hypotheses;

    // 计算每层假设的平均分
    const calculateLayerScore = (layer: HypothesisLayer) => {
      const scores = Object.values(layer).map(h => h.score || 0);
      return scores.length > 0 ? Math.round(scores.reduce((sum, score) => sum + score, 0) / scores.length) : 0;
    };

    return {
      hypothesis_scores: {
        problem_solution_fit: hypotheses.需求假设 || {},
        product_market_fit: hypotheses.市场假设 || {},
        business_model_fit: hypotheses.商业假设 || {},
        execution_fit: hypotheses.执行假设 || {}
      },
      layer_scores: {
        需求假设: calculateLayerScore(hypotheses.需求假设 || {}),
        市场假设: calculateLayerScore(hypotheses.市场假设 || {}),
        商业假设: calculateLayerScore(hypotheses.商业假设 || {}),
        执行假设: calculateLayerScore(hypotheses.执行假设 || {})
      },
      validation_progress: {
        overall_completeness: realTimeHypotheses.completeness
      },
      confidence_metrics: {
        extraction_confidence: realTimeHypotheses.confidence,
        consistency_score: realTimeHypotheses.consistency
      },
      real_time_keywords: realTimeHypotheses.keywords,
      last_updated: realTimeHypotheses.lastUpdated
    };
  };

  // 创建默认的空数据结构
  const createDefaultScoringData = () => ({
    hypothesis_scores: {
      problem_solution_fit: {},
      product_market_fit: {},
      business_model_fit: {},
      execution_fit: {}
    },
    layer_scores: {
      需求假设: 0,
      市场假设: 0,
      商业假设: 0,
      执行假设: 0
    },
    validation_progress: {
      overall_completeness: 0
    },
    confidence_metrics: {
      extraction_confidence: 0,
      consistency_score: 0
    },
    real_time_keywords: [],
    last_updated: new Date().toISOString()
  });

  // 使用实时假设数据（如果可用）或回退到原有数据，最后回退到默认空数据
  const enhancedScoringData = getHypothesesBasedScoringData() || scoringData || createDefaultScoringData();

  // 现在enhancedScoringData总是有值，移除等待状态的判断
  // 直接显示仪表板，即使数据为空也显示完整界面

  // 使用增强的评分数据
  const hypothesisScores = enhancedScoringData.hypothesis_scores || {};
  const validationProgress = enhancedScoringData.validation_progress || {};
  const riskAlerts = enhancedScoringData.risk_alerts || [];
  const realTimeKeywords = enhancedScoringData.real_time_keywords || [];
  const confidenceMetrics = enhancedScoringData.confidence_metrics || {};

  // 转换为仪表板显示格式，优先使用实时假设数据
  const dimensionScores = {
    problem_solution_fit: {
      score: enhancedScoringData.layer_scores?.需求假设 || 0,
      weight: 0.25,
      description: '需求假设层',
      factors: [
        `痛点存在假设: ${hypothesisScores.problem_solution_fit?.pain_point_existence || 0}分`,
        `痛点强度假设: ${hypothesisScores.problem_solution_fit?.pain_intensity || 0}分`,
        `解决方案有效假设: ${hypothesisScores.problem_solution_fit?.solution_effectiveness || 0}分`,
        `替代方案假设: ${hypothesisScores.problem_solution_fit?.alternative_analysis || 0}分`
      ],
      realTimeKeywords: realTimeHypotheses?.hypotheses?.需求假设 ?
        Object.values(realTimeHypotheses.hypotheses.需求假设).flatMap(h => h.keywords).slice(0, 5) : []
    },
    product_market_fit: {
      score: enhancedScoringData.layer_scores?.市场假设 || 0,
      weight: 0.25,
      description: '市场假设层',
      factors: [
        `市场规模假设: ${hypothesisScores.product_market_fit?.market_size || 0}分`,
        `市场增长假设: ${hypothesisScores.product_market_fit?.market_growth || 0}分`,
        `用户获取假设: ${hypothesisScores.product_market_fit?.user_acquisition || 0}分`,
        `竞争定位假设: ${hypothesisScores.product_market_fit?.competitive_positioning || 0}分`
      ],
      realTimeKeywords: realTimeHypotheses?.hypotheses?.市场假设 ?
        Object.values(realTimeHypotheses.hypotheses.市场假设).flatMap(h => h.keywords).slice(0, 5) : []
    },
    business_model_fit: {
      score: enhancedScoringData.layer_scores?.商业假设 || 0,
      weight: 0.25,
      description: '商业假设层',
      factors: [
        `付费意愿假设: ${hypothesisScores.business_model_fit?.payment_willingness || 0}分`,
        `定价合理假设: ${hypothesisScores.business_model_fit?.pricing_strategy || 0}分`,
        `收入模式假设: ${hypothesisScores.business_model_fit?.revenue_model || 0}分`,
        `盈利能力假设: ${hypothesisScores.business_model_fit?.profitability || 0}分`
      ],
      realTimeKeywords: realTimeHypotheses?.hypotheses?.商业假设 ?
        Object.values(realTimeHypotheses.hypotheses.商业假设).flatMap(h => h.keywords).slice(0, 5) : []
    },
    execution_fit: {
      score: enhancedScoringData.layer_scores?.执行假设 || 0,
      weight: 0.25,
      description: '执行假设层',
      factors: [
        `技术可行假设: ${hypothesisScores.execution_fit?.technical_feasibility || 0}分`,
        `团队能力假设: ${hypothesisScores.execution_fit?.team_capability || 0}分`,
        `资源充足假设: ${hypothesisScores.execution_fit?.resource_adequacy || 0}分`,
        `时间窗口假设: ${hypothesisScores.execution_fit?.timing_validation || 0}分`
      ],
      realTimeKeywords: realTimeHypotheses?.hypotheses?.执行假设 ?
        Object.values(realTimeHypotheses.hypotheses.执行假设).flatMap(h => h.keywords).slice(0, 5) : []
    }
  };

  // 计算综合评分
  const totalScore = Math.round(
    Object.values(dimensionScores).reduce((sum, dim) => sum + dim.score * dim.weight, 0)
  );

  const getGradeColor = (grade: string) => {
    switch (grade?.toLowerCase()) {
      case 'a': return 'text-green-600 bg-green-100 border-green-200';
      case 'b': return 'text-blue-600 bg-blue-100 border-blue-200';
      case 'c': return 'text-yellow-600 bg-yellow-100 border-yellow-200';
      case 'd': return 'text-orange-600 bg-orange-100 border-orange-200';
      case 'f': return 'text-red-600 bg-red-100 border-red-200';
      default: return 'text-gray-600 bg-gray-100 border-gray-200';
    }
  };

  const getRiskColor = (risk: string) => {
    switch (risk?.toLowerCase()) {
      case 'low': case '低': return 'text-green-600';
      case 'medium': case '中': case '中等': return 'text-yellow-600';
      case 'high': case '高': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getScoreIcon = (score: number) => {
    if (score >= 80) return <TrendingUp className="w-4 h-4 text-green-500" />;
    if (score >= 60) return <Minus className="w-4 h-4 text-yellow-500" />;
    return <TrendingDown className="w-4 h-4 text-red-500" />;
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  const getGradeFromScore = (score: number) => {
    if (score >= 90) return 'A';
    if (score >= 80) return 'B';
    if (score >= 70) return 'C';
    if (score >= 60) return 'D';
    return 'F';
  };

  const getRiskLevelColor = (alerts: any[]) => {
    if (!alerts || alerts.length === 0) return 'text-green-600';
    const hasHighRisk = alerts.some(alert => alert.level === 'high');
    if (hasHighRisk) return 'text-red-600';
    const hasMediumRisk = alerts.some(alert => alert.level === 'medium');
    if (hasMediumRisk) return 'text-yellow-600';
    return 'text-green-600';
  };

  const getRiskLevelText = (alerts: any[]) => {
    if (!alerts || alerts.length === 0) return '低风险';
    const hasHighRisk = alerts.some(alert => alert.level === 'high');
    if (hasHighRisk) return '高风险';
    const hasMediumRisk = alerts.some(alert => alert.level === 'medium');
    if (hasMediumRisk) return '中等风险';
    return '低风险';
  };

  return (
    <div className="h-full overflow-y-auto bg-gray-50">
      <div className="p-6">
        {/* 综合评分卡片 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-6">项目综合评估</h2>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* 评分圆环 */}
            <div className="text-center">
              <div className="relative w-32 h-32 mx-auto mb-4">
                <svg className="w-32 h-32 transform -rotate-90" viewBox="0 0 100 100">
                  <circle
                    cx="50"
                    cy="50"
                    r="40"
                    stroke="currentColor"
                    strokeWidth="8"
                    fill="transparent"
                    className="text-gray-200"
                  />
                  <circle
                    cx="50"
                    cy="50"
                    r="40"
                    stroke="currentColor"
                    strokeWidth="8"
                    fill="transparent"
                    strokeDasharray={`${2 * Math.PI * 40}`}
                    strokeDashoffset={`${2 * Math.PI * 40 * (1 - totalScore / 100)}`}
                    className="text-blue-600 transition-all duration-1000"
                  />
                </svg>
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="text-center">
                    <div className="text-3xl font-bold text-gray-900">{totalScore}</div>
                    <div className="text-sm text-gray-500">分</div>
                  </div>
                </div>
              </div>

              <div className="space-y-2">
                <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium border ${getGradeColor(getGradeFromScore(totalScore))}`}>
                  <Award className="w-4 h-4 mr-1" />
                  {getGradeFromScore(totalScore)}级项目
                </div>

                <div className="text-sm text-gray-600 space-y-1">
                  <div>验证完整度: <span className="font-medium text-blue-600">{Math.round((validationProgress.overall_completeness || 0) * 100)}%</span></div>
                  <div>风险预警: <span className={`font-medium ${getRiskLevelColor(riskAlerts)}`}>{getRiskLevelText(riskAlerts)}</span></div>
                </div>
              </div>
            </div>

            {/* 关键指标 */}
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-blue-50 rounded-lg p-4 text-center">
                  <div className="text-2xl font-bold text-blue-600 mb-1">{dimensionScores.problem_solution_fit.score}</div>
                  <div className="text-sm text-gray-600">需求假设层</div>
                </div>
                <div className="bg-green-50 rounded-lg p-4 text-center">
                  <div className="text-2xl font-bold text-green-600 mb-1">{dimensionScores.product_market_fit.score}</div>
                  <div className="text-sm text-gray-600">市场假设层</div>
                </div>
                <div className="bg-purple-50 rounded-lg p-4 text-center">
                  <div className="text-2xl font-bold text-purple-600 mb-1">{dimensionScores.business_model_fit.score}</div>
                  <div className="text-sm text-gray-600">商业假设层</div>
                </div>
                <div className="bg-orange-50 rounded-lg p-4 text-center">
                  <div className="text-2xl font-bold text-orange-600 mb-1">{dimensionScores.execution_fit.score}</div>
                  <div className="text-sm text-gray-600">执行假设层</div>
                </div>
              </div>

              {/* 实时假设状态卡片 - 始终显示 */}
              <div className="bg-gradient-to-r from-blue-50 to-green-50 rounded-lg p-4 border border-blue-200">
                <h3 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full ${realTimeHypotheses ? 'bg-green-500 animate-pulse' : 'bg-gray-400'}`}></div>
                  实时假设状态
                </h3>
                <div className="grid grid-cols-2 gap-3 text-sm">
                  <div className="space-y-1">
                    <div className="flex justify-between">
                      <span className="text-gray-600">假设置信度:</span>
                      <span className="font-medium text-blue-600">
                        {realTimeHypotheses ? Math.round(realTimeHypotheses.confidence * 100) : 0}%
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">假设完整度:</span>
                      <span className="font-medium text-green-600">
                        {realTimeHypotheses ? Math.round(realTimeHypotheses.completeness * 100) : 0}%
                      </span>
                    </div>
                  </div>
                  <div className="space-y-1">
                    <div className="flex justify-between">
                      <span className="text-gray-600">一致性评分:</span>
                      <span className="font-medium text-purple-600">
                        {realTimeHypotheses ? Math.round(realTimeHypotheses.consistency * 100) : 0}%
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">关键词数:</span>
                      <span className="font-medium text-orange-600">
                        {realTimeHypotheses ? realTimeHypotheses.keywords.length : 0}
                      </span>
                    </div>
                  </div>
                </div>
                {realTimeHypotheses && realTimeHypotheses.keywords.length > 0 ? (
                  <div className="mt-3">
                    <p className="text-xs text-gray-600 mb-2">最新关键词:</p>
                    <div className="flex flex-wrap gap-1">
                      {realTimeHypotheses.keywords.slice(0, 6).map((keyword, index) => (
                        <span
                          key={index}
                          className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded-full"
                        >
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="mt-3">
                    <p className="text-xs text-gray-600 mb-2">关键词:</p>
                    <div className="text-xs text-gray-400">与AI对话后将显示提取的关键词</div>
                  </div>
                )}
                <div className="text-xs text-gray-500 mt-2">
                  最后更新: {realTimeHypotheses ? new Date(realTimeHypotheses.lastUpdated).toLocaleTimeString() : '暂无数据'}
                </div>
              </div>

              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="font-medium text-gray-900 mb-2">评分说明</h3>
                <div className="text-sm text-gray-600 space-y-1">
                  <div>• 90-100分: A级项目，优秀</div>
                  <div>• 80-89分: B级项目，良好</div>
                  <div>• 70-79分: C级项目，一般</div>
                  <div>• 60-69分: D级项目，需改进</div>
                  <div>• 60分以下: F级项目，风险较高</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 详细维度评分 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-6">详细评分分析</h3>

          <div className="space-y-6">
            {Object.entries(dimensionScores).map(([key, dimension]) => (
              <div key={key} className="border-b border-gray-100 last:border-b-0 pb-6 last:pb-0">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-3">
                    {getScoreIcon(dimension.score)}
                    <div>
                      <h4 className="font-medium text-gray-900">{dimension.description}</h4>
                      <p className="text-sm text-gray-500">权重: {Math.round(dimension.weight * 100)}%</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-gray-900">{dimension.score}</div>
                    <div className="text-sm text-gray-500">分</div>
                  </div>
                </div>

                {/* 进度条 */}
                <div className="mb-3">
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full transition-all duration-500 ${getScoreColor(dimension.score)}`}
                      style={{ width: `${dimension.score}%` }}
                    />
                  </div>
                </div>

                {/* 关键因素 */}
                {dimension.factors && dimension.factors.length > 0 && (
                  <div className="mb-3">
                    <p className="text-sm text-gray-600 mb-2">关键因素:</p>
                    <div className="flex flex-wrap gap-2">
                      {dimension.factors.map((factor, index) => (
                        <span
                          key={index}
                          className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded-full"
                        >
                          {factor}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* 实时关键词 */}
                {dimension.realTimeKeywords && dimension.realTimeKeywords.length > 0 && (
                  <div>
                    <p className="text-sm text-gray-600 mb-2 flex items-center gap-2">
                      <div className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse"></div>
                      实时关键词:
                    </p>
                    <div className="flex flex-wrap gap-1">
                      {dimension.realTimeKeywords.map((keyword, index) => (
                        <span
                          key={index}
                          className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded-full border border-blue-200"
                        >
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* 评分总结 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mt-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">评分总结</h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-medium text-green-700 mb-3 flex items-center gap-2">
                <TrendingUp className="w-4 h-4" />
                优势项目
              </h4>
              <ul className="text-sm text-gray-600 space-y-2">
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-green-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>市场潜力巨大，用户需求明确</span>
                </li>
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-green-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>商业模式相对清晰可行</span>
                </li>
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-green-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>资源获取相对容易</span>
                </li>
              </ul>
            </div>

            <div>
              <h4 className="font-medium text-orange-700 mb-3 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4" />
                需要关注
              </h4>
              <ul className="text-sm text-gray-600 space-y-2">
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-orange-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>团队能力需要进一步加强</span>
                </li>
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-orange-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>技术实现存在一定挑战</span>
                </li>
                <li className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 bg-orange-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span>竞争优势需要进一步强化</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};