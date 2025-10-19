import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import { ReportData } from '../../../../shared/types/report.types';

interface ReportTemplateProps {
  data: ReportData;
  className?: string;
}

export const ReportTemplate: React.FC<ReportTemplateProps> = ({ data, className = '' }) => {
  const radarChartRef = useRef<HTMLDivElement>(null);
  const barChartRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    initializeCharts();
    
    // 窗口大小变化时重新调整图表
    const handleResize = () => {
      if (radarChartRef.current && barChartRef.current) {
        const radarChart = echarts.getInstanceByDom(radarChartRef.current);
        const barChart = echarts.getInstanceByDom(barChartRef.current);
        radarChart?.resize();
        barChart?.resize();
      }
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, [data]);

  const initializeCharts = () => {
    // 初始化雷达图
    if (radarChartRef.current) {
      const radarChart = echarts.init(radarChartRef.current);
      const radarOption = {
        title: {
          text: '四层假设评分雷达图',
          textStyle: {
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        tooltip: {
          trigger: 'item',
          formatter: '{b}: {c}分'
        },
        legend: {
          data: ['评分'],
          bottom: 10
        },
        radar: {
          indicator: [
            { name: '需求假设', max: 10 },
            { name: '市场假设', max: 10 },
            { name: '商业假设', max: 10 },
            { name: '执行假设', max: 10 }
          ],
          radius: '60%'
        },
        series: [{
          name: '评分详情',
          type: 'radar',
          data: [
            {
              value: [
                data.scores.demand,
                data.scores.market,
                data.scores.business,
                data.scores.execution
              ],
              name: '评分',
              areaStyle: {
                color: 'rgba(59, 130, 246, 0.3)'
              },
              lineStyle: {
                color: 'rgba(59, 130, 246, 0.8)',
                width: 2
              },
              symbol: 'circle',
              symbolSize: 8
            }
          ]
        }]
      };
      radarChart.setOption(radarOption);
    }

    // 初始化柱状图
    if (barChartRef.current) {
      const barChart = echarts.init(barChartRef.current);
      const barOption = {
        title: {
          text: '各维度评分详情',
          textStyle: {
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        tooltip: {
          trigger: 'axis',
          formatter: '{b}: {c}分'
        },
        xAxis: {
          type: 'category',
          data: ['需求假设', '市场假设', '商业假设', '执行假设']
        },
        yAxis: {
          type: 'value',
          max: 10,
          min: 0
        },
        series: [{
          name: '评分',
          type: 'bar',
          data: [
            data.scores.demand,
            data.scores.market,
            data.scores.business,
            data.scores.execution
          ],
          itemStyle: {
            color: function(params: any) {
              const value = params.value;
              if (value >= 8) return '#10b981'; // 高分绿色
              if (value >= 6) return '#f59e0b'; // 中分黄色
              return '#ef4444'; // 低分红色
            }
          },
          label: {
            show: true,
            position: 'top',
            formatter: '{c}分',
            fontWeight: 'bold'
          },
          barWidth: '50%'
        }]
      };
      barChart.setOption(barOption);
    }
  };

  const getScoreBadgeClass = (score: number) => {
    if (score >= 8) return 'bg-green-100 text-green-800';
    if (score >= 6) return 'bg-yellow-100 text-yellow-800';
    return 'bg-red-100 text-red-800';
  };

  const getGradeBadgeClass = (grade: string) => {
    switch (grade) {
      case 'A': return 'bg-green-100 text-green-800';
      case 'B': return 'bg-blue-100 text-blue-800';
      case 'C': return 'bg-yellow-100 text-yellow-800';
      case 'D': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getRiskBadgeClass = (level: string) => {
    switch (level) {
      case 'high': return 'bg-red-100 text-red-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'low': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className={`report-template bg-white ${className}`}>
      {/* 报告头部 */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-800 text-white p-6 rounded-lg mb-6">
        <h1 className="text-3xl font-bold mb-2">创业项目评分报告</h1>
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl opacity-90">{data.projectInfo.name}</h2>
            <p className="opacity-75">{data.projectInfo.industry} • {data.projectInfo.stage}</p>
          </div>
          <div className="text-right">
            <div className={`inline-block px-4 py-2 rounded-full text-lg font-bold ${getGradeBadgeClass(data.overall.grade)}`}>
              综合评级：{data.overall.grade}
            </div>
            <p className="text-sm opacity-75 mt-1">
              生成时间：{new Date(data.metadata.generatedAt).toLocaleString()}
            </p>
          </div>
        </div>
      </div>

      {/* 项目概述 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
        <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">项目概述</h3>
        </div>
        <div className="p-6">
          <p className="text-gray-700 leading-relaxed mb-4">{data.projectInfo.description}</p>
          
          {/* 评分概览 */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${getScoreBadgeClass(data.scores.demand)}`}>
                需求假设：{data.scores.demand}/10
              </div>
            </div>
            <div className="text-center">
              <div className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${getScoreBadgeClass(data.scores.market)}`}>
                市场假设：{data.scores.market}/10
              </div>
            </div>
            <div className="text-center">
              <div className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${getScoreBadgeClass(data.scores.business)}`}>
                商业假设：{data.scores.business}/10
              </div>
            </div>
            <div className="text-center">
              <div className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${getScoreBadgeClass(data.scores.execution)}`}>
                执行假设：{data.scores.execution}/10
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 图表区域 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
          <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900">四层假设评分雷达图</h3>
          </div>
          <div className="p-6">
            <div ref={radarChartRef} style={{ height: '400px', width: '100%' }}></div>
          </div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
          <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900">各维度评分详情</h3>
          </div>
          <div className="p-6">
            <div ref={barChartRef} style={{ height: '400px', width: '100%' }}></div>
          </div>
        </div>
      </div>

      {/* 四层假设详细分析 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
        <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">四层假设详细分析</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {Object.entries(data.analysis).map(([key, analysis]) => {
              const titles = {
                demand: '需求假设',
                market: '市场假设',
                business: '商业假设',
                execution: '执行假设'
              };
              
              return (
                <div key={key} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-center mb-3">
                    <h4 className="text-md font-semibold text-gray-900">
                      {titles[key as keyof typeof titles]}
                    </h4>
                    <span className={`px-2 py-1 rounded text-sm font-medium ${getScoreBadgeClass(analysis.score)}`}>
                      {analysis.score}/10
                    </span>
                  </div>
                  
                  {analysis.strengths.length > 0 && (
                    <div className="mb-3">
                      <h5 className="text-sm font-medium text-green-700 mb-1">优势</h5>
                      <ul className="text-sm text-gray-600 space-y-1">
                        {analysis.strengths.map((strength, idx) => (
                          <li key={idx} className="flex items-start">
                            <span className="text-green-500 mr-2">✓</span>
                            {strength}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  
                  {analysis.weaknesses.length > 0 && (
                    <div className="mb-3">
                      <h5 className="text-sm font-medium text-red-700 mb-1">不足</h5>
                      <ul className="text-sm text-gray-600 space-y-1">
                        {analysis.weaknesses.map((weakness, idx) => (
                          <li key={idx} className="flex items-start">
                            <span className="text-red-500 mr-2">✗</span>
                            {weakness}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  
                  {analysis.recommendations.length > 0 && (
                    <div>
                      <h5 className="text-sm font-medium text-blue-700 mb-1">建议</h5>
                      <ul className="text-sm text-gray-600 space-y-1">
                        {analysis.recommendations.map((recommendation, idx) => (
                          <li key={idx} className="flex items-start">
                            <span className="text-blue-500 mr-2">→</span>
                            {recommendation}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* 综合评估 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
        <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">综合评估</h3>
        </div>
        <div className="p-6">
          <div className="mb-4">
            <div className="flex items-center gap-4 mb-3">
              <span className="text-gray-700">平均得分：</span>
              <span className={`px-3 py-1 rounded-full font-medium ${getScoreBadgeClass(data.overall.averageScore)}`}>
                {data.overall.averageScore.toFixed(1)}/10
              </span>
              <span className="text-gray-700">综合评级：</span>
              <span className={`px-3 py-1 rounded-full font-medium ${getGradeBadgeClass(data.overall.grade)}`}>
                {data.overall.grade}级
              </span>
            </div>
            <p className="text-gray-700 leading-relaxed">{data.overall.summary}</p>
          </div>
          
          {data.overall.keyFindings.length > 0 && (
            <div>
              <h5 className="text-md font-medium text-gray-900 mb-2">关键发现</h5>
              <ul className="space-y-2">
                {data.overall.keyFindings.map((finding, idx) => (
                  <li key={idx} className="flex items-start text-gray-700">
                    <span className="text-blue-500 mr-2 mt-1">•</span>
                    {finding}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      {/* 改进建议 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
        <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">改进建议</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <h5 className="text-md font-medium text-red-600 mb-3">立即行动</h5>
              <ul className="space-y-2">
                {data.recommendations.immediate.map((rec, idx) => (
                  <li key={idx} className="text-sm text-gray-700 bg-red-50 p-2 rounded">
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h5 className="text-md font-medium text-yellow-600 mb-3">短期计划 (1-3个月)</h5>
              <ul className="space-y-2">
                {data.recommendations.shortTerm.map((rec, idx) => (
                  <li key={idx} className="text-sm text-gray-700 bg-yellow-50 p-2 rounded">
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h5 className="text-md font-medium text-green-600 mb-3">长期规划 (6-12个月)</h5>
              <ul className="space-y-2">
                {data.recommendations.longTerm.map((rec, idx) => (
                  <li key={idx} className="text-sm text-gray-700 bg-green-50 p-2 rounded">
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* 风险评估 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
        <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">风险评估</h3>
        </div>
        <div className="p-6">
          {['high', 'medium', 'low'].map((level) => {
            const risks = data.risks[level as keyof typeof data.risks];
            const levelNames = { high: '高风险', medium: '中等风险', low: '低风险' };
            
            if (risks.length === 0) return null;
            
            return (
              <div key={level} className="mb-6 last:mb-0">
                <h5 className={`text-md font-medium mb-3 ${
                  level === 'high' ? 'text-red-600' : 
                  level === 'medium' ? 'text-yellow-600' : 'text-green-600'
                }`}>
                  {levelNames[level as keyof typeof levelNames]}
                </h5>
                <div className="space-y-3">
                  {risks.map((risk, idx) => (
                    <div key={idx} className={`border-l-4 pl-4 py-2 ${
                      level === 'high' ? 'border-red-400 bg-red-50' :
                      level === 'medium' ? 'border-yellow-400 bg-yellow-50' : 'border-green-400 bg-green-50'
                    }`}>
                      <h6 className="font-medium text-gray-900 mb-1">{risk.title}</h6>
                      <p className="text-sm text-gray-700 mb-2">{risk.description}</p>
                      <p className="text-sm text-gray-600">
                        <span className="font-medium">应对措施：</span>
                        {risk.mitigation}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* 报告元信息 */}
      <div className="text-center text-sm text-gray-500 border-t border-gray-200 pt-4">
        <p>报告版本：{data.metadata.version} | 会话ID：{data.metadata.sessionId}</p>
        <p className="mt-1">由创业星球智能评分系统生成 • 仅供参考</p>
      </div>
    </div>
  );
};

export default ReportTemplate;
