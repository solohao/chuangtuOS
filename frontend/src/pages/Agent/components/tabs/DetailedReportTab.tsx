import React, { useState } from 'react';
import { FileText, TrendingUp, AlertTriangle, Target, Users, DollarSign, Calendar, Download, Share2 } from 'lucide-react';

interface Project {
  id: string;
  name: string;
  score?: number;
  grade?: string;
}

interface DetailedReportTabProps {
  currentAnalysis: any;
  selectedProject: Project | null;
}

export const DetailedReportTab: React.FC<DetailedReportTabProps> = ({
  currentAnalysis,
  selectedProject
}) => {
  const [activeSection, setActiveSection] = useState('overview');

  // 创建默认报告数据
  const createDefaultReportData = () => ({
    overview: {
      projectName: selectedProject?.name || '新建项目',
      description: '项目描述将在与AI对话后自动生成',
      valueProposition: '核心价值主张待完善',
      targetMarket: '目标市场待分析',
      keyFeatures: ['功能1', '功能2', '功能3']
    },
    market: {
      marketSize: '市场规模待评估',
      targetUsers: '目标用户待定义',
      competitors: ['竞争对手分析待完成'],
      marketTrends: '市场趋势待分析'
    },
    technical: {
      architecture: '技术架构待设计',
      techStack: ['技术栈待确定'],
      development: '开发计划待制定',
      timeline: '时间规划待完善'
    },
    financial: {
      revenue: '收入预测待建模',
      costs: '成本结构待分析',
      funding: '资金需求待评估',
      roi: '投资回报待计算'
    }
  });

  // 使用分析结果中的报告数据或默认数据
  const reportData = currentAnalysis?.report || createDefaultReportData();

  const reportSections = [
    { id: 'overview', title: '项目概述', icon: <Target className="w-4 h-4" /> },
    { id: 'market', title: '市场分析', icon: <TrendingUp className="w-4 h-4" /> },
    { id: 'technical', title: '技术方案', icon: <FileText className="w-4 h-4" /> },
    { id: 'financial', title: '财务预测', icon: <DollarSign className="w-4 h-4" /> },
    { id: 'team', title: '团队规划', icon: <Users className="w-4 h-4" /> },
    { id: 'risks', title: '风险评估', icon: <AlertTriangle className="w-4 h-4" /> }
  ];

  const renderSectionContent = () => {
    switch (activeSection) {
      case 'overview':
        return (
          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-3">项目概述</h3>
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
                <p className="text-gray-700 leading-relaxed">
                  {selectedProject?.name || '创业项目'}是一个具有创新性的项目，旨在解决特定市场需求。
                  基于我们的分析，该项目在多个维度上表现出良好的潜力，特别是在市场需求和商业模式方面。
                </p>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-2">核心价值主张</h4>
                  <ul className="text-sm text-gray-600 space-y-1">
                    <li>• 解决用户核心痛点</li>
                    <li>• 提供创新解决方案</li>
                    <li>• 具备差异化优势</li>
                  </ul>
                </div>
                
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-2">目标市场</h4>
                  <ul className="text-sm text-gray-600 space-y-1">
                    <li>• 目标用户群体明确</li>
                    <li>• 市场规模具有潜力</li>
                    <li>• 用户需求强烈</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        );
        
      case 'market':
        return (
          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-3">市场分析</h3>
              
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                    <TrendingUp className="w-4 h-4 text-green-600" />
                    市场机会
                  </h4>
                  <ul className="text-sm text-gray-600 space-y-2">
                    <li className="flex items-start gap-2">
                      <div className="w-1.5 h-1.5 bg-green-500 rounded-full mt-2 flex-shrink-0"></div>
                      <span>市场需求持续增长，年增长率预计15-20%</span>
                    </li>
                    <li className="flex items-start gap-2">
                      <div className="w-1.5 h-1.5 bg-green-500 rounded-full mt-2 flex-shrink-0"></div>
                      <span>现有解决方案存在明显不足</span>
                    </li>
                    <li className="flex items-start gap-2">
                      <div className="w-1.5 h-1.5 bg-green-500 rounded-full mt-2 flex-shrink-0"></div>
                      <span>政策环境支持行业发展</span>
                    </li>
                  </ul>
                </div>
                
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 text-orange-600" />
                    竞争环境
                  </h4>
                  <ul className="text-sm text-gray-600 space-y-2">
                    <li className="flex items-start gap-2">
                      <div className="w-1.5 h-1.5 bg-orange-500 rounded-full mt-2 flex-shrink-0"></div>
                      <span>市场竞争较为激烈，需要差异化定位</span>
                    </li>
                    <li className="flex items-start gap-2">
                      <div className="w-1.5 h-1.5 bg-orange-500 rounded-full mt-2 flex-shrink-0"></div>
                      <span>大公司可能进入，需要快速建立壁垒</span>
                    </li>
                    <li className="flex items-start gap-2">
                      <div className="w-1.5 h-1.5 bg-orange-500 rounded-full mt-2 flex-shrink-0"></div>
                      <span>用户获取成本可能较高</span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        );
        
      default:
        return (
          <div className="text-center py-12">
            <FileText className="w-12 h-12 mx-auto mb-4 text-gray-300" />
            <p className="text-gray-500">该部分内容正在完善中...</p>
          </div>
        );
    }
  };

  return (
    <div className="h-full overflow-y-auto bg-gray-50">
      <div className="p-6">
        {/* 报告头部 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 mb-2">
                {selectedProject?.name || '项目'} - 详细分析报告
              </h1>
              <div className="flex items-center gap-4 text-sm text-gray-600">
                <div className="flex items-center gap-1">
                  <Calendar className="w-4 h-4" />
                  <span>生成时间: {new Date().toLocaleDateString()}</span>
                </div>
                {currentAnalysis?.scoring && (
                  <div className="flex items-center gap-1">
                    <Target className="w-4 h-4" />
                    <span>综合评分: {currentAnalysis.scoring?.total_score}分</span>
                  </div>
                )}
              </div>
            </div>
            
            <div className="flex gap-2">
              <button className="flex items-center gap-2 px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
                <Share2 className="w-4 h-4" />
                分享
              </button>
              <button className="flex items-center gap-2 px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
                <Download className="w-4 h-4" />
                导出PDF
              </button>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* 左侧导航 */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4 sticky top-6">
              <h3 className="font-medium text-gray-900 mb-4">报告目录</h3>
              <nav className="space-y-1">
                {reportSections.map((section) => (
                  <button
                    key={section.id}
                    onClick={() => setActiveSection(section.id)}
                    className={`w-full flex items-center gap-3 px-3 py-2 text-sm rounded-lg transition-colors text-left ${
                      activeSection === section.id
                        ? 'bg-blue-50 text-blue-700 border border-blue-200'
                        : 'text-gray-600 hover:bg-gray-50'
                    }`}
                  >
                    {section.icon}
                    {section.title}
                  </button>
                ))}
              </nav>
            </div>
          </div>

          {/* 右侧内容 */}
          <div className="lg:col-span-3">
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
              {renderSectionContent()}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};