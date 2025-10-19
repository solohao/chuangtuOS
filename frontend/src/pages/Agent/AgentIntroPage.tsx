import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Bot, 
  BarChart3, 
  Brain, 
  Shield, 
  DollarSign, 
  GraduationCap, 
  Building2,
  ArrowRight,
  ArrowLeft,
  CheckCircle,
  TrendingUp,
  AlertTriangle,
  Target,
  Zap,
  Layout,
  Lightbulb,
  Users2,
  FileText,
  Sparkles
} from 'lucide-react';
import PolicyChatInterface, { PolicyType } from './components/PolicyChatInterface';

const AgentIntroPage: React.FC = () => {
  const navigate = useNavigate();
  const [selectedPolicyType, setSelectedPolicyType] = useState<PolicyType | null>(null);

  const handleEnterAgent = () => {
    navigate('/agent/entry');
  };

  const handlePolicyClick = (policyType: PolicyType) => {
    setSelectedPolicyType(policyType);
  };

  const handleBackToIntro = () => {
    setSelectedPolicyType(null);
  };

  // 如果选择了政策类型，直接显示对话界面
  if (selectedPolicyType) {
    const policyConfig = {
      funding: {
        title: '资金政策',
        description: '政府资助基金、天使投资对接、银行贷款政策等资金支持相关政策咨询',
        examples: [
          '创业担保贷款的申请条件是什么？',
          '“专精特新贷”贴息如何申请？',
          '企业吸纳就业创业担保贷款需要满足哪些要求？'
        ]
      },
      student: {
        title: '大学生创业政策',
        description: '创业扶持计划、学生贷款优惠、导师配对服务等大学生专项创业政策',
        examples: [
          '大学生创业有哪些扶持和补贴？',
          '大学生创业生活补贴与租房补贴怎么申请？',
          '大学生创业担保贷款政策是什么？'
        ]
      },
      lifecycle: {
        title: '企业全生命周期政策',
        description: '初创期政策、成长期支持、成熟期激励等企业不同发展阶段的政策支持',
        examples: [
          '初创企业可享受哪些税收优惠？',
          '高新技术企业认定条件有哪些？',
          '在孵企业毕业需要满足哪些条件？'
        ]
      }
    };

    const config = policyConfig[selectedPolicyType];

    return (
      <div className="w-full h-screen bg-white flex flex-col">
        {/* 返回按钮 */}
        <div className="flex-shrink-0 px-4 py-3 border-b border-gray-200 bg-gray-50">
          <button
            onClick={handleBackToIntro}
            className="flex items-center gap-2 text-gray-600 hover:text-gray-800 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            <span className="text-sm">返回主页</span>
          </button>
        </div>

        {/* 政策对话界面 */}
        <div className="flex-1 min-h-0">
          <PolicyChatInterface 
            policyType={selectedPolicyType}
            policyTitle={config.title}
            policyDescription={config.description}
            examples={config.examples}
          />
        </div>
      </div>
    );
  }

  return (
    <div className="w-full bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      <div className="container mx-auto px-4 py-6 max-w-7xl min-h-screen">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-3">
            创业星球 AI 智能体平台
          </h1>
          <p className="text-base md:text-lg text-gray-600 max-w-3xl mx-auto leading-relaxed">
            基于双智能体协作创业指导系统，提供假设驱动的验证循环和全方位政策支持
          </p>
        </div>

        {/* 双智能体核心模块 */}
        <div className="mb-10">
          <div className="text-center mb-6">
            <h2 className="text-xl md:text-2xl font-bold text-gray-800 mb-2">智能体核心</h2>
            <p className="text-sm md:text-base text-gray-600">智能协作，精准指导，可视化规划</p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-6 max-w-7xl mx-auto">
            {/* 创业助手智能体 */}
            <div 
              onClick={() => navigate('/agent/workspace/guidance')}
              className="bg-white rounded-2xl shadow-xl overflow-hidden hover:shadow-2xl transition-all duration-300 border border-blue-100 cursor-pointer transform hover:scale-105"
            >
              <div className="bg-gradient-to-r from-blue-600 to-indigo-600 p-6">
                <div className="flex items-center mb-4">
                  <Bot className="h-8 w-8 text-white mr-3" />
                  <h3 className="text-2xl font-bold text-white">创业引导智能体</h3>
                </div>
                <p className="text-blue-100">假设驱动的创业验证循环引导</p>
              </div>
              
                             <div className="p-6">
                 <div className="space-y-4">
                   <div className="flex items-center">
                     <CheckCircle className="h-5 w-5 text-green-500 mr-3" />
                     <span className="text-gray-700">需求假设形成</span>
                   </div>
                   <div className="flex items-center">
                     <TrendingUp className="h-5 w-5 text-blue-500 mr-3" />
                     <span className="text-gray-700">市场假设验证</span>
                   </div>
                   <div className="flex items-center">
                     <DollarSign className="h-5 w-5 text-purple-500 mr-3" />
                     <span className="text-gray-700">商业假设测试</span>
                   </div>
                   <div className="flex items-center">
                     <Brain className="h-5 w-5 text-orange-500 mr-3" />
                     <span className="text-gray-700">执行假设评估</span>
                   </div>
                 </div>
                
                <div className="mt-6 p-4 bg-blue-50 rounded-lg">
                  <p className="text-sm text-blue-800">
                    基于精益创业方法论，通过四层假设验证循环，为创业者提供系统性的指导和建议。
                  </p>
                </div>
                
                {/* 点击提示 */}
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="flex items-center justify-center py-2 bg-blue-50 rounded-lg">
                    <span className="text-xs text-blue-600 font-medium">点击进入工作台</span>
                    <ArrowRight className="ml-2 h-3 w-3 text-blue-600" />
                  </div>
                </div>
              </div>
            </div>

            {/* 评分智能体 */}
            <div 
              onClick={() => navigate('/agent/workspace/scoring')}
              className="bg-white rounded-2xl shadow-xl overflow-hidden hover:shadow-2xl transition-all duration-300 border border-purple-100 cursor-pointer transform hover:scale-105"
            >
              <div className="bg-gradient-to-r from-purple-600 to-pink-600 p-6">
                <div className="flex items-center mb-4">
                  <BarChart3 className="h-8 w-8 text-white mr-3" />
                  <h3 className="text-2xl font-bold text-white">评分智能体</h3>
                </div>
                <p className="text-purple-100">四层假设验证状态追踪与风险预警</p>
              </div>
              
              <div className="p-6">
                <div className="space-y-4">
                  <div className="flex items-center">
                    <BarChart3 className="h-5 w-5 text-red-500 mr-3" />
                    <span className="text-gray-700">需求层验证度</span>
                  </div>
                  <div className="flex items-center">
                    <Target className="h-5 w-5 text-blue-500 mr-3" />
                    <span className="text-gray-700">市场层完整性</span>
                  </div>
                  <div className="flex items-center">
                    <AlertTriangle className="h-5 w-5 text-yellow-500 mr-3" />
                    <span className="text-gray-700">商业层风险预警</span>
                  </div>
                  <div className="flex items-center">
                    <Zap className="h-5 w-5 text-purple-500 mr-3" />
                    <span className="text-gray-700">执行层准备度</span>
                  </div>
                </div>
                
                <div className="mt-6 p-4 bg-purple-50 rounded-lg">
                  <p className="text-sm text-purple-800">
                    实时监控验证进度，智能评估风险等级，提供数据驱动的决策支持。
                  </p>
                </div>
                
                {/* 点击提示 */}
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="flex items-center justify-center py-2 bg-purple-50 rounded-lg">
                    <span className="text-xs text-purple-600 font-medium">点击进入工作台</span>
                    <ArrowRight className="ml-2 h-3 w-3 text-purple-600" />
                  </div>
                </div>
              </div>
            </div>

            {/* 无限画布工作台 */}
            <div 
              onClick={() => navigate('/canvas/workspace')}
              className="bg-white rounded-2xl shadow-xl overflow-hidden hover:shadow-2xl transition-all duration-300 border border-emerald-100 cursor-pointer transform hover:scale-105"
            >
              <div className="bg-gradient-to-r from-emerald-600 to-teal-600 p-6">
                <div className="flex items-center mb-4">
                  <Layout className="h-8 w-8 text-white mr-3" />
                  <h3 className="text-2xl font-bold text-white">无限画布工作台</h3>
                </div>
                <p className="text-emerald-100">可视化项目规划与AI智能工作流</p>
              </div>
              
              <div className="p-6">
                <div className="space-y-4">
                  <div className="flex items-center">
                    <Lightbulb className="h-5 w-5 text-amber-500 mr-3" />
                    <span className="text-gray-700">创意验证画布</span>
                  </div>
                  <div className="flex items-center">
                    <FileText className="h-5 w-5 text-blue-500 mr-3" />
                    <span className="text-gray-700">功能矩阵规划</span>
                  </div>
                  <div className="flex items-center">
                    <Users2 className="h-5 w-5 text-green-500 mr-3" />
                    <span className="text-gray-700">商业模式画布</span>
                  </div>
                  <div className="flex items-center">
                    <Sparkles className="h-5 w-5 text-purple-500 mr-3" />
                    <span className="text-gray-700">AI工作流自动化</span>
                  </div>
                </div>
                
                <div className="mt-6 p-4 bg-emerald-50 rounded-lg">
                  <p className="text-sm text-emerald-800">
                    80/20画布布局，预置场景模板，AI深度集成，从构思到执行的完整闭环。
                  </p>
                </div>
                
                {/* 点击提示 */}
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="flex items-center justify-center py-2 bg-emerald-50 rounded-lg">
                    <span className="text-xs text-emerald-600 font-medium">点击进入画布</span>
                    <ArrowRight className="ml-2 h-3 w-3 text-emerald-600" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 政策支持体系 */}
        <div className="mb-8">
          <div className="text-center mb-6">
            <h2 className="text-xl md:text-2xl font-bold text-gray-800 mb-2">政策支持体系</h2>
            <p className="text-sm md:text-base text-gray-600">全方位政策匹配，助力创业成功</p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8 max-w-6xl mx-auto">
            {/* 资金政策 */}
            <div 
              onClick={() => handlePolicyClick('funding')}
              className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-xl transition-all duration-300 cursor-pointer transform hover:scale-105"
            >
              <div className="bg-gradient-to-r from-green-500 to-emerald-500 p-6">
                <DollarSign className="h-8 w-8 text-white mb-2" />
                <h3 className="text-xl font-bold text-white">资金政策</h3>
              </div>
              <div className="p-6">
                <div className="space-y-3">
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-green-400 rounded-full mr-3"></div>
                    政府资助基金
                  </div>
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-green-400 rounded-full mr-3"></div>
                    天使投资对接
                  </div>
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-green-400 rounded-full mr-3"></div>
                    银行贷款政策
                  </div>
                </div>
                
                {/* 点击提示 */}
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="flex items-center justify-center py-2 bg-green-50 rounded-lg">
                    <span className="text-xs text-green-600 font-medium">点击进入政策咨询</span>
                  </div>
                </div>
              </div>
            </div>

            {/* 大学生创业政策 */}
            <div 
              onClick={() => handlePolicyClick('student')}
              className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-xl transition-all duration-300 cursor-pointer transform hover:scale-105"
            >
              <div className="bg-gradient-to-r from-blue-500 to-cyan-500 p-6">
                <GraduationCap className="h-8 w-8 text-white mb-2" />
                <h3 className="text-xl font-bold text-white">大学生创业政策</h3>
              </div>
              <div className="p-6">
                <div className="space-y-3">
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-blue-400 rounded-full mr-3"></div>
                    创业扶持计划
                  </div>
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-blue-400 rounded-full mr-3"></div>
                    学生贷款优惠
                  </div>
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-blue-400 rounded-full mr-3"></div>
                    导师配对服务
                  </div>
                </div>
                
                {/* 点击提示 */}
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="flex items-center justify-center py-2 bg-blue-50 rounded-lg">
                    <span className="text-xs text-blue-600 font-medium">点击进入政策咨询</span>
                  </div>
                </div>
              </div>
            </div>

            {/* 企业全生命周期政策 */}
            <div 
              onClick={() => handlePolicyClick('lifecycle')}
              className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-xl transition-all duration-300 cursor-pointer transform hover:scale-105"
            >
              <div className="bg-gradient-to-r from-purple-500 to-indigo-500 p-6">
                <Building2 className="h-8 w-8 text-white mb-2" />
                <h3 className="text-xl font-bold text-white">企业全生命周期政策</h3>
              </div>
              <div className="p-6">
                <div className="space-y-3">
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-purple-400 rounded-full mr-3"></div>
                    初创期政策
                  </div>
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-purple-400 rounded-full mr-3"></div>
                    成长期支持
                  </div>
                  <div className="flex items-center text-sm text-gray-600">
                    <div className="w-2 h-2 bg-purple-400 rounded-full mr-3"></div>
                    成熟期激励
                  </div>
                </div>
                
                {/* 点击提示 */}
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="flex items-center justify-center py-2 bg-purple-50 rounded-lg">
                    <span className="text-xs text-purple-600 font-medium">点击进入政策咨询</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 特色功能展示 */}
        <div className="mb-8">
          <div className="bg-white rounded-xl shadow-lg p-4 max-w-4xl mx-auto">
            <h3 className="text-lg md:text-xl font-bold text-gray-800 mb-3 text-center">核心优势</h3>
            <div className="grid md:grid-cols-2 gap-8">
              <div className="space-y-4">
                <div className="flex items-start">
                  <Shield className="h-6 w-6 text-blue-500 mr-3 mt-1" />
                  <div>
                    <h4 className="font-semibold text-gray-800 mb-1">智能协作</h4>
                    <p className="text-sm text-gray-600">双智能体实时协作，提供全方位创业指导</p>
                  </div>
                </div>
                <div className="flex items-start">
                  <Brain className="h-6 w-6 text-purple-500 mr-3 mt-1" />
                  <div>
                    <h4 className="font-semibold text-gray-800 mb-1">假设驱动</h4>
                    <p className="text-sm text-gray-600">基于精益创业方法论的系统性验证</p>
                  </div>
                </div>
              </div>
              <div className="space-y-4">
                <div className="flex items-start">
                  <BarChart3 className="h-6 w-6 text-green-500 mr-3 mt-1" />
                  <div>
                    <h4 className="font-semibold text-gray-800 mb-1">数据驱动</h4>
                    <p className="text-sm text-gray-600">实时评分和风险预警，科学决策支持</p>
                  </div>
                </div>
                <div className="flex items-start">
                  <DollarSign className="h-6 w-6 text-orange-500 mr-3 mt-1" />
                  <div>
                    <h4 className="font-semibold text-gray-800 mb-1">政策匹配</h4>
                    <p className="text-sm text-gray-600">精准政策推荐，最大化资源利用</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* CTA按钮 */}
        <div className="text-center">
          <button
            onClick={handleEnterAgent}
            className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white px-12 py-4 rounded-full text-lg font-semibold shadow-xl hover:shadow-2xl transition-all duration-300 transform hover:scale-105 flex items-center mx-auto"
          >
            进入智能体工作台
            <ArrowRight className="ml-3 h-5 w-5" />
          </button>
          <p className="mt-4 text-gray-500">开始您的创业验证之旅</p>
        </div>
      </div>
    </div>
  );
};

export default AgentIntroPage; 