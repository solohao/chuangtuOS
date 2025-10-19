import React, { useCallback, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  BackgroundVariant,
  Panel,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';

import IdeaNodeV2 from './nodes/IdeaNodeV2';
import ActionNode from './nodes/ActionNode';
import ResultCard from './nodes/ResultCard';
import { useCanvasStore } from '../../store/canvasStore';
import { ArrowLeft, Save, Download, Loader2, MessageCircle, X } from 'lucide-react';

// 注册自定义节点类型
const nodeTypes = {
  ideaNode: IdeaNodeV2, // 使用V2版本节点
  actionNode: ActionNode,
  resultCard: ResultCard,
};

const CanvasWorkspace: React.FC = () => {
  const { templateId } = useParams<{ templateId: string }>();
  const navigate = useNavigate();
  
  const {
    nodes,
    edges,
    onNodesChange,
    onEdgesChange,
    onConnect,
    loadTemplate,
    isAIWorking,
    currentWorkflow,
    isChatPanelOpen,
    chatPanelWidth,
    toggleChatPanel,
  } = useCanvasStore();

  // 加载模板
  useEffect(() => {
    if (templateId) {
      loadTemplate(templateId);
    }
  }, [templateId, loadTemplate]);

  const handleSave = useCallback(() => {
    // TODO: 保存画布到后端
    console.log('保存画布:', { nodes, edges });
    alert('画布已保存！（演示功能）');
  }, [nodes, edges]);

  const handleExport = useCallback(() => {
    // TODO: 导出画布为PDF/图片
    console.log('导出画布');
    alert('导出功能开发中...');
  }, []);

  return (
    <div className="flex h-screen bg-gray-50">
      {/* 画布区域 */}
      <div 
        className="relative transition-all duration-300"
        style={{ width: `${100 - (isChatPanelOpen ? chatPanelWidth : 0)}%` }}
      >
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
                onClick={() => navigate('/canvas')}
                className="flex items-center gap-2 px-3 py-2 text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <ArrowLeft className="w-4 h-4" />
                <span className="text-sm font-medium">返回</span>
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

          {/* 对话栏切换按钮 */}
          <Panel position="top-right" className="m-4">
            <button
              onClick={toggleChatPanel}
              className="bg-white shadow-lg rounded-lg border border-gray-200 p-2 hover:bg-gray-50 transition-colors"
            >
              {isChatPanelOpen ? (
                <X className="w-5 h-5 text-gray-600" />
              ) : (
                <MessageCircle className="w-5 h-5 text-blue-600" />
              )}
            </button>
          </Panel>

          {/* 节点统计 */}
          <Panel position="bottom-left" className="m-4">
            <div className="bg-white shadow-lg rounded-lg border border-gray-200 px-4 py-2 text-sm text-gray-600">
              <span className="font-medium">{nodes.length}</span> 个节点 • 
              <span className="font-medium ml-2">{edges.length}</span> 个连接
            </div>
          </Panel>
        </ReactFlow>
      </div>

      {/* 对话栏 */}
      {isChatPanelOpen && (
        <div 
          className="border-l border-gray-200 bg-white shadow-xl flex flex-col transition-all duration-300"
          style={{ width: `${chatPanelWidth}%` }}
        >
          {/* 对话栏头部 */}
          <div className="flex items-center justify-between p-4 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-indigo-50">
            <div className="flex items-center gap-2">
              <MessageCircle className="w-5 h-5 text-blue-600" />
              <h3 className="font-semibold text-gray-800">AI 助手</h3>
            </div>
            <button
              onClick={toggleChatPanel}
              className="p-1 hover:bg-white rounded transition-colors"
            >
              <X className="w-4 h-4 text-gray-500" />
            </button>
          </div>

          {/* 对话内容区域 */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {/* 欢迎消息 */}
            <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
              <p className="text-sm text-blue-800">
                👋 你好！我是你的AI创业助手。
              </p>
              <p className="text-sm text-blue-700 mt-2">
                点击画布上的功能按钮，我会帮你执行相应的分析任务。你也可以直接向我提问！
              </p>
            </div>

            {/* AI工作流消息 */}
            {isAIWorking && (
              <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                <div className="flex items-center gap-2">
                  <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
                  <p className="text-sm text-gray-700">
                    正在执行{currentWorkflow === 'evaluate' ? 'AI评估' : 
                             currentWorkflow === 'research' ? '用户调研' :
                             currentWorkflow === 'competitor' ? '竞品分析' :
                             currentWorkflow === 'trends' ? '趋势分析' : 'AI工作流'}...
                  </p>
                </div>
              </div>
            )}

            {/* TODO: 实际的对话消息列表 */}
          </div>

          {/* 输入框 */}
          <div className="p-4 border-t border-gray-200 bg-gray-50">
            <div className="flex gap-2">
              <input
                type="text"
                placeholder="向AI提问或描述你的需求..."
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                disabled={isAIWorking}
              />
              <button
                className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors text-sm font-medium"
                disabled={isAIWorking}
              >
                发送
              </button>
            </div>
            <p className="text-xs text-gray-500 mt-2">
              提示：你可以询问关于创业的任何问题
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

export default CanvasWorkspace;

