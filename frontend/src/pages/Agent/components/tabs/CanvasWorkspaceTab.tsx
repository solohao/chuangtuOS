import React, { useState, useCallback, useEffect } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  BackgroundVariant,
  Panel,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { 
  Lightbulb, 
  Grid3x3, 
  DollarSign, 
  Code, 
  TrendingUp, 
  FileText, 
  BarChart3,
  Layout,
  Plus,
  Save,
  Download,
  Loader2,
  Folder,
  ChevronRight
} from 'lucide-react';

import IdeaNodeV2 from '../../../../components/Canvas/nodes/IdeaNodeV2';
import ActionNode from '../../../../components/Canvas/nodes/ActionNode';
import ResultCard from '../../../../components/Canvas/nodes/ResultCard';
import { useCanvasStore } from '../../../../store/canvasStore';

// 注册自定义节点类型
const nodeTypes = {
  ideaNode: IdeaNodeV2, // 使用V2版本节点
  actionNode: ActionNode,
  resultCard: ResultCard,
};

interface CanvasTemplate {
  id: string;
  name: string;
  icon: React.ReactNode;
  color: string;
  description: string;
}

const CanvasWorkspaceTab: React.FC = () => {
  const {
    nodes,
    edges,
    onNodesChange,
    onEdgesChange,
    onConnect,
    loadTemplate,
    isAIWorking,
    currentWorkflow,
  } = useCanvasStore();

  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  const [showTemplatePanel, setShowTemplatePanel] = useState(true);
  const [canvasList, setCanvasList] = useState<{ id: string; name: string; template: string; date: string }[]>([
    { id: 'canvas-1', name: '我的第一个创意', template: 'creative-validation', date: '2025-01-15' },
  ]);

  // 模板定义
  const templates: CanvasTemplate[] = [
    {
      id: 'creative-validation',
      name: '创意验证画布',
      icon: <Lightbulb className="w-5 h-5" />,
      color: 'text-amber-600 bg-amber-50',
      description: '多维度评估项目可行性'
    },
    {
      id: 'feature-matrix',
      name: '功能矩阵面板',
      icon: <Grid3x3 className="w-5 h-5" />,
      color: 'text-blue-600 bg-blue-50',
      description: 'AI评估优先级和工时'
    },
    {
      id: 'business-model',
      name: '商业模式画布',
      icon: <DollarSign className="w-5 h-5" />,
      color: 'text-green-600 bg-green-50',
      description: '设计盈利模式'
    },
    {
      id: 'tech-selection',
      name: '技术选型画布',
      icon: <Code className="w-5 h-5" />,
      color: 'text-purple-600 bg-purple-50',
      description: '架构设计和技术决策'
    },
    {
      id: 'user-research',
      name: '用户调研画布',
      icon: <BarChart3 className="w-5 h-5" />,
      color: 'text-pink-600 bg-pink-50',
      description: '验证用户需求'
    },
    {
      id: 'growth-experiment',
      name: '增长实验画布',
      icon: <TrendingUp className="w-5 h-5" />,
      color: 'text-teal-600 bg-teal-50',
      description: '设计增长实验'
    },
    {
      id: 'pitch-deck',
      name: '融资路演画布',
      icon: <FileText className="w-5 h-5" />,
      color: 'text-violet-600 bg-violet-50',
      description: 'AI生成BP内容'
    },
    {
      id: 'blank-canvas',
      name: '空白画布',
      icon: <Layout className="w-5 h-5" />,
      color: 'text-gray-600 bg-gray-50',
      description: '从零开始'
    },
  ];

  // 加载模板
  const handleSelectTemplate = useCallback((templateId: string) => {
    setSelectedTemplate(templateId);
    loadTemplate(templateId);
    setShowTemplatePanel(false);
  }, [loadTemplate]);

  // 新建空白画布
  const handleNewBlankCanvas = useCallback(() => {
    handleSelectTemplate('blank-canvas');
  }, [handleSelectTemplate]);

  // 保存画布
  const handleSave = useCallback(() => {
    console.log('保存画布:', { nodes, edges });
    alert('画布已保存！（演示功能）');
  }, [nodes, edges]);

  // 导出画布
  const handleExport = useCallback(() => {
    console.log('导出画布');
    alert('导出功能开发中...');
  }, []);

  return (
    <div className="flex h-full bg-gray-50">
      {/* 左侧导航面板 */}
      {showTemplatePanel && (
        <div className="w-80 bg-white border-r border-gray-200 flex flex-col overflow-hidden">
          {/* 头部 */}
          <div className="p-4 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-indigo-50">
            <h2 className="text-lg font-bold text-gray-800 mb-2">画布工作台</h2>
            <p className="text-sm text-gray-600">选择模板或创建空白画布</p>
          </div>

          {/* 新建按钮 */}
          <div className="p-4 border-b border-gray-200">
            <button
              onClick={handleNewBlankCanvas}
              className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors font-medium shadow-sm"
            >
              <Plus className="w-5 h-5" />
              新建空白画布
            </button>
          </div>

          {/* 模板列表 */}
          <div className="flex-1 overflow-y-auto p-4">
            <div className="mb-4">
              <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
                场景模板
              </h3>
              <div className="space-y-2">
                {templates.filter(t => t.id !== 'blank-canvas').map((template) => (
                  <button
                    key={template.id}
                    onClick={() => handleSelectTemplate(template.id)}
                    className={`
                      w-full text-left p-3 rounded-lg border transition-all
                      ${selectedTemplate === template.id
                        ? 'border-blue-500 bg-blue-50 shadow-sm'
                        : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                      }
                    `}
                  >
                    <div className="flex items-start gap-3">
                      <div className={`p-2 rounded-lg ${template.color}`}>
                        {template.icon}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="font-medium text-sm text-gray-800 mb-1">
                          {template.name}
                        </div>
                        <div className="text-xs text-gray-500 line-clamp-1">
                          {template.description}
                        </div>
                      </div>
                      <ChevronRight className="w-4 h-4 text-gray-400 flex-shrink-0 mt-1" />
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {/* 我的画布 */}
            <div>
              <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
                我的画布
              </h3>
              <div className="space-y-2">
                {canvasList.map((canvas) => (
                  <button
                    key={canvas.id}
                    onClick={() => handleSelectTemplate(canvas.template)}
                    className="w-full text-left p-3 rounded-lg border border-gray-200 hover:border-gray-300 hover:bg-gray-50 transition-all"
                  >
                    <div className="flex items-start gap-3">
                      <div className="p-2 rounded-lg bg-gray-100 text-gray-600">
                        <Folder className="w-4 h-4" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="font-medium text-sm text-gray-800 mb-1">
                          {canvas.name}
                        </div>
                        <div className="text-xs text-gray-500">
                          {canvas.date}
                        </div>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 右侧画布区域 */}
      <div className="flex-1 relative">
        {!showTemplatePanel && nodes.length === 0 ? (
          // 未选择模板的空状态
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <Layout className="w-16 h-16 text-gray-300 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-700 mb-2">
                选择模板开始创作
              </h3>
              <p className="text-gray-500 mb-4">
                从左侧选择一个场景模板，或创建空白画布
              </p>
              <button
                onClick={() => setShowTemplatePanel(true)}
                className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
              >
                显示模板面板
              </button>
            </div>
          </div>
        ) : (
          // 画布工作区
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            nodeTypes={nodeTypes}
            defaultEdgeOptions={{
              type: 'smoothstep',
              animated: true,
              style: { strokeWidth: 2, stroke: '#94a3b8' },
            }}
            fitView
            className="bg-white"
          >
            <Background variant={BackgroundVariant.Dots} gap={16} size={1} color="#94a3b8" />
            <Controls className="bg-white shadow-lg rounded-lg border border-gray-200" />
            <MiniMap
              nodeStrokeColor={(n) => {
                if (n.type === 'ideaNode') return '#3b82f6';
                if (n.type === 'actionNode') return '#8b5cf6';
                if (n.type === 'resultCard') return '#10b981';
                return '#6b7280';
              }}
              nodeColor={(n) => {
                if (n.type === 'ideaNode') return '#dbeafe';
                if (n.type === 'actionNode') return '#ede9fe';
                if (n.type === 'resultCard') return '#d1fae5';
                return '#f3f4f6';
              }}
              className="bg-white shadow-lg rounded-lg border border-gray-200"
              pannable
              zoomable
            />

            {/* 顶部工具栏 */}
            <Panel position="top-left" className="m-4">
              <div className="bg-white shadow-lg rounded-lg border border-gray-200 p-2 flex items-center gap-2">
                <button
                  onClick={() => setShowTemplatePanel(!showTemplatePanel)}
                  className="flex items-center gap-2 px-3 py-2 text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <Layout className="w-4 h-4" />
                  <span className="text-sm font-medium">
                    {showTemplatePanel ? '隐藏' : '显示'}模板
                  </span>
                </button>
                
                <div className="w-px h-6 bg-gray-300"></div>
                
                <button
                  onClick={handleSave}
                  className="flex items-center gap-2 px-3 py-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                >
                  <Save className="w-4 h-4" />
                  <span className="text-sm font-medium">保存</span>
                </button>
                
                <button
                  onClick={handleExport}
                  className="flex items-center gap-2 px-3 py-2 text-green-600 hover:bg-green-50 rounded-lg transition-colors"
                >
                  <Download className="w-4 h-4" />
                  <span className="text-sm font-medium">导出</span>
                </button>
              </div>
            </Panel>

            {/* AI工作流状态指示器 */}
            {isAIWorking && (
              <Panel position="top-center" className="m-4">
                <div className="bg-blue-500 text-white shadow-lg rounded-lg px-4 py-2 flex items-center gap-2 animate-pulse">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span className="text-sm font-medium">
                    AI正在{currentWorkflow === 'evaluate' ? '评估' : 
                           currentWorkflow === 'research' ? '调研' :
                           currentWorkflow === 'competitor' ? '分析竞品' :
                           currentWorkflow === 'trends' ? '分析趋势' : '工作'}中...
                  </span>
                </div>
              </Panel>
            )}

            {/* 节点统计 */}
            <Panel position="bottom-left" className="m-4">
              <div className="bg-white shadow-lg rounded-lg border border-gray-200 px-4 py-2 text-sm text-gray-600">
                <span className="font-medium">{nodes.length}</span> 个节点 • 
                <span className="font-medium ml-2">{edges.length}</span> 个连接
              </div>
            </Panel>
          </ReactFlow>
        )}
      </div>
    </div>
  );
};

export default CanvasWorkspaceTab;

