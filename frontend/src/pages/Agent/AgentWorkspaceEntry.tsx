import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Upload,
  Edit3,
  FileText,
  Brain,
  Sparkles,
  ArrowRight,
  Download,
  Star
} from 'lucide-react';

const AgentWorkspaceEntry: React.FC = () => {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState<'input' | 'upload'>('input');

  const handleDirectInput = () => {
    navigate('/agent/workspace');
  };

  const handleFileUpload = () => {
    navigate('/agent/workspace');
  };

  return (
    <div className="w-full min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      <div className="container mx-auto px-4 py-6 max-w-6xl">

        {/* Header */}
        <div className="text-center mb-12">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl mb-6 shadow-lg">
            <Brain className="h-8 w-8 text-white" />
          </div>
          <h1 className="text-4xl md:text-5xl font-bold text-gray-800 mb-4">
            一句话，让
            <span className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              AI分析
            </span>
            你的
            <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
              创业项目！
            </span>
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            输入您的创业想法或上传商业计划书，AI自动为您生成深度分析，匹配最佳创业策略
          </p>
        </div>

        {/* Tab Navigation */}
        <div className="flex justify-center mb-8">
          <div className="inline-flex bg-white rounded-xl p-2 shadow-lg border border-gray-100">
            <button
              onClick={() => setActiveTab('input')}
              className={`flex items-center px-6 py-3 rounded-lg font-medium transition-all duration-200 ${activeTab === 'input'
                  ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-md'
                  : 'text-gray-600 hover:text-gray-800'
                }`}
            >
              <Edit3 className="h-5 w-5 mr-2" />
              输入创业想法
            </button>
            <button
              onClick={() => setActiveTab('upload')}
              className={`flex items-center px-6 py-3 rounded-lg font-medium transition-all duration-200 ${activeTab === 'upload'
                  ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-md'
                  : 'text-gray-600 hover:text-gray-800'
                }`}
            >
              <Upload className="h-5 w-5 mr-2" />
              导入BP文件
            </button>
          </div>
        </div>

        {/* Main Content Area */}
        <div className="max-w-4xl mx-auto">
          {activeTab === 'input' ? (
            /* Direct Input Section */
            <div
              className="bg-white rounded-3xl shadow-xl border border-gray-100 overflow-hidden cursor-pointer hover:shadow-2xl transition-shadow duration-300"
              onClick={handleDirectInput}
            >
              <div className="p-8">
                <div className="relative">
                  <textarea
                    placeholder="请输入您的创业想法，如：新能源汽车充电桩共享平台"
                    className="w-full h-32 p-6 border-2 border-gray-200 rounded-2xl resize-none focus:border-blue-500 focus:outline-none text-lg placeholder-gray-400 transition-colors"
                    style={{ background: 'linear-gradient(145deg, #f8fafc 0%, #ffffff 100%)' }}
                    onClick={(e) => e.stopPropagation()}
                  />
                  <div className="absolute bottom-4 left-6 flex items-center space-x-4">
                    <button className="flex items-center text-gray-500 hover:text-gray-700 transition-colors">
                      <Upload className="h-5 w-5 mr-1" />
                      <span className="text-sm">参考文档</span>
                    </button>
                    <div className="flex items-center text-sm text-gray-400">
                      <Sparkles className="h-4 w-4 mr-1" />
                      豆包1.5pro-32k
                    </div>
                    <div className="flex items-center text-sm text-gray-400">
                      <Star className="h-4 w-4 mr-1" />
                      联网搜索
                    </div>
                  </div>
                </div>

                <div className="mt-6 flex justify-center">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDirectInput();
                    }}
                    className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-8 py-4 rounded-2xl font-semibold text-lg hover:shadow-lg transform hover:scale-105 transition-all duration-200 flex items-center"
                  >
                    开始AI创业分析
                    <ArrowRight className="h-5 w-5 ml-2" />
                  </button>
                </div>
              </div>
            </div>
          ) : (
            /* File Upload Section */
            <div
              className="bg-white rounded-3xl shadow-xl border border-gray-100 overflow-hidden cursor-pointer hover:shadow-2xl transition-shadow duration-300"
              onClick={handleFileUpload}
            >
              <div className="p-8">
                <div className="relative">
                  {/* Simple File Upload Area - 与输入框高度一致 */}
                  <div
                    className="w-full h-32 border-2 border-dashed border-gray-200 rounded-2xl p-6 text-center hover:border-blue-400 transition-colors cursor-pointer flex flex-col justify-center"
                    style={{ background: 'linear-gradient(145deg, #f8fafc 0%, #ffffff 100%)' }}
                    onClick={(e) => e.stopPropagation()}
                  >
                    <Upload className="h-6 w-6 text-gray-400 mx-auto mb-2" />
                    <p className="text-lg font-medium text-gray-700">拖拽BP文件到此处或点击上传</p>
                    <p className="text-sm text-gray-500">支持Word、PDF、txt格式</p>
                  </div>

                  {/* File Icon in corner */}
                  <div className="absolute top-3 right-3 w-8 h-8 bg-gradient-to-br from-blue-100 to-purple-100 rounded-lg flex items-center justify-center">
                    <FileText className="h-4 w-4 text-blue-600" />
                  </div>
                </div>

                <div className="mt-6 flex justify-center">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleFileUpload();
                    }}
                    className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-8 py-4 rounded-2xl font-semibold text-lg hover:shadow-lg transform hover:scale-105 transition-all duration-200 flex items-center"
                  >
                    开始BP文件分析
                    <ArrowRight className="h-5 w-5 ml-2" />
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Popular Topics */}
        <div className="mt-12 text-center">
          <h3 className="text-lg font-semibold text-gray-700 mb-6">热门创业主题：</h3>
          <div className="flex flex-wrap justify-center gap-3">
            {[
              '人工智能课件',
              '人力资源工作总结',
              '竞品分析全方位解析',
              '自媒体运营之路'
            ].map((topic, index) => (
              <button
                key={index}
                className="px-4 py-2 bg-white border border-gray-200 rounded-full text-gray-600 hover:border-blue-400 hover:text-blue-600 transition-colors text-sm"
              >
                {topic}
              </button>
            ))}
          </div>
        </div>

        {/* Bottom Features */}
        <div className="mt-16 grid grid-cols-4 gap-6">
          <div className="text-center">
            <div className="w-16 h-16 bg-purple-100 rounded-2xl mx-auto mb-4 flex items-center justify-center">
              <Brain className="h-8 w-8 text-purple-600" />
            </div>
            <h4 className="font-semibold text-gray-800 mb-2">AI一键生成分析</h4>
          </div>

          <div className="text-center">
            <div className="w-16 h-16 bg-green-100 rounded-2xl mx-auto mb-4 flex items-center justify-center">
              <FileText className="h-8 w-8 text-green-600" />
            </div>
            <h4 className="font-semibold text-gray-800 mb-2">导入文档生成分析</h4>
          </div>

          <div className="text-center">
            <div className="w-16 h-16 bg-blue-100 rounded-2xl mx-auto mb-4 flex items-center justify-center">
              <Download className="h-8 w-8 text-blue-600" />
            </div>
            <h4 className="font-semibold text-gray-800 mb-2">海量分析模板</h4>
          </div>

          <div className="text-center">
            <div className="w-16 h-16 bg-yellow-100 rounded-2xl mx-auto mb-4 flex items-center justify-center">
              <Sparkles className="h-8 w-8 text-yellow-600" />
            </div>
            <h4 className="font-semibold text-gray-800 mb-2">AI助手优化内容</h4>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AgentWorkspaceEntry; 