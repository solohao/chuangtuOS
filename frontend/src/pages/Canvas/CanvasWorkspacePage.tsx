import React, { useState, useCallback, useEffect, useRef } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  BackgroundVariant,
  Panel,
  Node,
  useReactFlow,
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
  ChevronLeft,
  ChevronRight,
  Folder,
  ArrowLeft,
  MessageCircle,
  X
} from 'lucide-react';

import IdeaNodeV2 from '../../components/Canvas/nodes/IdeaNodeV2';
import ActionNode from '../../components/Canvas/nodes/ActionNode';
import ResultCard from '../../components/Canvas/nodes/ResultCard';
import AIAssistant from '../Agent/components/AIAssistant';
import { useCanvasStore } from '../../store/canvasStore';
import { Message } from '../../types/chat.types';

// 注册自定义节点类型
const nodeTypes = {
  ideaNode: IdeaNodeV2,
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

const CanvasWorkspacePage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const templateFromUrl = searchParams.get('template');
  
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

  const [selectedTemplate, setSelectedTemplate] = useState<string>(templateFromUrl || 'creative-validation');
  const [isNavCollapsed, setIsNavCollapsed] = useState(false);
  const [canvasList] = useState<{ id: string; name: string; template: string; date: string }[]>([
    { id: 'canvas-1', name: '我的第一个创意', template: 'creative-validation', date: '2025-01-15' },
  ]);

  // 侧边栏状态
  const [selectedCardId, setSelectedCardId] = useState<string | null>(null);
  const [sidebarWidth, setSidebarWidth] = useState(30); // 30%
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      type: 'system',
      content: '👋 你好！点击画布上的结果卡片查看详情，或直接向我提问。',
      timestamp: new Date(),
    }
  ]);
  const [sessionId] = useState(`canvas_session_${Date.now()}`);
  const aiAssistantRef = useRef<any>(null);

  // 获取选中的卡片
  const selectedCard = nodes.find(n => n.id === selectedCardId);

  // 模板定义
  const templates: CanvasTemplate[] = [
    {
      id: 'creative-validation',
      name: '创意验证画布',
      icon: <Lightbulb className="w-5 h-5" />,
      color: 'text-amber-600 bg-amber-50 hover:bg-amber-100',
      description: '多维度评估项目可行性'
    },
    {
      id: 'feature-matrix',
      name: '功能矩阵面板',
      icon: <Grid3x3 className="w-5 h-5" />,
      color: 'text-blue-600 bg-blue-50 hover:bg-blue-100',
      description: 'AI评估优先级和工时'
    },
    {
      id: 'business-model',
      name: '商业模式画布',
      icon: <DollarSign className="w-5 h-5" />,
      color: 'text-green-600 bg-green-50 hover:bg-green-100',
      description: '设计盈利模式'
    },
    {
      id: 'tech-selection',
      name: '技术选型画布',
      icon: <Code className="w-5 h-5" />,
      color: 'text-purple-600 bg-purple-50 hover:bg-purple-100',
      description: '架构设计和技术决策'
    },
    {
      id: 'user-research',
      name: '用户调研画布',
      icon: <BarChart3 className="w-5 h-5" />,
      color: 'text-pink-600 bg-pink-50 hover:bg-pink-100',
      description: '验证用户需求'
    },
    {
      id: 'growth-experiment',
      name: '增长实验画布',
      icon: <TrendingUp className="w-5 h-5" />,
      color: 'text-teal-600 bg-teal-50 hover:bg-teal-100',
      description: '设计增长实验'
    },
    {
      id: 'pitch-deck',
      name: '融资路演画布',
      icon: <FileText className="w-5 h-5" />,
      color: 'text-violet-600 bg-violet-50 hover:bg-violet-100',
      description: 'AI生成BP内容'
    },
    {
      id: 'blank-canvas',
      name: '空白画布',
      icon: <Layout className="w-5 h-5" />,
      color: 'text-gray-600 bg-gray-50 hover:bg-gray-100',
      description: '从零开始'
    },
  ];

  // 加载模板
  useEffect(() => {
    if (selectedTemplate) {
      loadTemplate(selectedTemplate);
    }
  }, [selectedTemplate, loadTemplate]);

  // 切换模板
  const handleSelectTemplate = useCallback((templateId: string) => {
    setSelectedTemplate(templateId);
    setSearchParams({ template: templateId });
  }, [setSearchParams]);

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

  // 处理节点点击 - 展开/收起侧边栏
  const handleNodeClick = useCallback((event: any, node: Node) => {
    // 只处理resultCard类型的节点
    if (node.type === 'resultCard') {
      if (selectedCardId === node.id) {
        // 再次点击同一卡片 = 收起
        setSelectedCardId(null);
        console.log('🔽 收起侧边栏');
      } else {
        // 点击新卡片 = 展开并显示详情
        setSelectedCardId(node.id);
        console.log('🔼 展开侧边栏，显示卡片:', node.id, node.data);
        
        // 在对话栏中添加卡片详情消息
        const cardData = node.data as any;
        const detailMessage: Message = {
          id: `card-detail-${node.id}`,
          type: 'ai',
          content: `### ${cardData.title}\n\n${cardData.content}`,
          timestamp: cardData.timestamp ? new Date(cardData.timestamp) : new Date(),
        };
        
        setMessages(prev => [...prev, detailMessage]);
      }
    }
  }, [selectedCardId]);

  // AI工作完成时自动展开侧边栏
  useEffect(() => {
    if (!isAIWorking && currentWorkflow) {
      // AI完成工作，找到最新的结果卡片
      const latestResult = nodes
        .filter(n => n.type === 'resultCard')
        .sort((a, b) => {
          const timeA = (a.data as any)?.timestamp || '';
          const timeB = (b.data as any)?.timestamp || '';
          return timeB.localeCompare(timeA);
        })[0];
      
      if (latestResult) {
        setSelectedCardId(latestResult.id);
        console.log('✅ AI完成工作，自动展开最新结果:', latestResult.id);
      }
    }
  }, [isAIWorking, currentWorkflow, nodes]);

  // 消息变化回调
  const handleMessagesChange = useCallback((newMessages: Message[]) => {
    setMessages(newMessages);
  }, []);

  return (
    <div className="flex h-screen bg-gray-50">
      {/* 左侧导航栏 */}
      <div 
        className={`bg-white border-r border-gray-200 flex flex-col overflow-hidden transition-all duration-300 ${
          isNavCollapsed ? 'w-16' : 'w-80'
        }`}
      >
        {/* 头部 */}
        <div className="p-4 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-indigo-50 flex items-center justify-between">
          {!isNavCollapsed && (
            <div className="flex-1">
              <h2 className="text-lg font-bold text-gray-800">画布工作台</h2>
              <p className="text-xs text-gray-600">选择模板或新建</p>
            </div>
          )}
          <button
            onClick={() => setIsNavCollapsed(!isNavCollapsed)}
            className="p-2 hover:bg-white rounded-lg transition-colors"
          >
            {isNavCollapsed ? (
              <ChevronRight className="w-5 h-5 text-gray-600" />
            ) : (
              <ChevronLeft className="w-5 h-5 text-gray-600" />
            )}
          </button>
        </div>

        {!isNavCollapsed && (
          <>
            {/* 新建按钮 */}
            <div className="p-4 border-b border-gray-200">
              <button
                onClick={() => handleSelectTemplate('blank-canvas')}
                className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors font-medium shadow-sm"
              >
                <Plus className="w-5 h-5" />
                新建空白画布
              </button>
            </div>

            {/* 模板列表 */}
            <div className="flex-1 overflow-y-auto p-4">
              <div className="mb-4">
                <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3 px-2">
                  场景模板
                </h3>
                <div className="space-y-1">
                  {templates.filter(t => t.id !== 'blank-canvas').map((template) => (
                    <button
                      key={template.id}
                      onClick={() => handleSelectTemplate(template.id)}
                      className={`
                        w-full text-left p-3 rounded-lg transition-all
                        ${selectedTemplate === template.id
                          ? 'bg-blue-50 border-2 border-blue-500 shadow-sm'
                          : 'border-2 border-transparent hover:bg-gray-50'
                        }
                      `}
                    >
                      <div className="flex items-start gap-3">
                        <div className={`p-2 rounded-lg ${template.color}`}>
                          {template.icon}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="font-medium text-sm text-gray-800 mb-0.5">
                            {template.name}
                          </div>
                          <div className="text-xs text-gray-500 line-clamp-1">
                            {template.description}
                          </div>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              </div>

              {/* 我的画布 */}
              <div>
                <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3 px-2">
                  我的画布
                </h3>
                <div className="space-y-1">
                  {canvasList.map((canvas) => (
                    <button
                      key={canvas.id}
                      onClick={() => handleSelectTemplate(canvas.template)}
                      className="w-full text-left p-3 rounded-lg border-2 border-transparent hover:bg-gray-50 transition-all"
                    >
                      <div className="flex items-start gap-3">
                        <div className="p-2 rounded-lg bg-gray-100 text-gray-600">
                          <Folder className="w-4 h-4" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="font-medium text-sm text-gray-800 mb-0.5">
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
          </>
        )}

        {/* 折叠状态的图标导航 */}
        {isNavCollapsed && (
          <div className="flex-1 overflow-y-auto py-4">
            <div className="space-y-2 px-2">
              {templates.map((template) => (
                <button
                  key={template.id}
                  onClick={() => handleSelectTemplate(template.id)}
                  className={`
                    w-full p-3 rounded-lg transition-all flex items-center justify-center
                    ${selectedTemplate === template.id
                      ? 'bg-blue-50 border-2 border-blue-500'
                      : 'border-2 border-transparent hover:bg-gray-50'
                    }
                  `}
                  title={template.name}
                >
                  <div className={`${template.color.split(' ')[0]}`}>
                    {template.icon}
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* 中间：画布区域 */}
      <div 
        className="relative transition-all duration-300"
        style={{ width: selectedCardId ? `${100 - sidebarWidth}%` : '100%' }}
      >
        {nodes.length === 0 ? (
          // 空状态
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <Layout className="w-16 h-16 text-gray-300 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-700 mb-2">
                画布加载中...
              </h3>
              <p className="text-gray-500">
                请稍候，正在初始化画布
              </p>
            </div>
          </div>
        ) : (
          // 画布工作区
          <ReactFlow
            nodes={nodes.map(node => ({
              ...node,
              // 高亮选中的卡片
              style: node.id === selectedCardId ? {
                ...node.style,
                boxShadow: '0 0 0 3px #3b82f6',
                zIndex: 1000,
              } : node.style,
            }))}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={handleNodeClick}
            nodeTypes={nodeTypes}
            defaultEdgeOptions={{
              type: 'smoothstep',
              animated: true,
              style: { strokeWidth: 2, stroke: '#94a3b8' },
            }}
            nodesDraggable={true}
            nodesConnectable={true}
            elementsSelectable={true}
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
                  onClick={() => navigate('/')}
                  className="flex items-center gap-2 px-3 py-2 text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <ArrowLeft className="w-4 h-4" />
                  <span className="text-sm font-medium">返回首页</span>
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

            {/* 当前模板提示 */}
            <Panel position="top-right" className="m-4">
              <div className="bg-white shadow-lg rounded-lg border border-gray-200 px-4 py-2 flex items-center gap-2">
                {templates.find(t => t.id === selectedTemplate)?.icon}
                <span className="text-sm font-medium text-gray-700">
                  {templates.find(t => t.id === selectedTemplate)?.name}
                </span>
              </div>
            </Panel>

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

      {/* 右侧：AI助手侧边栏（卡片详情+对话） */}
      {selectedCardId && selectedCard && (
        <div 
          className="border-l border-gray-200 bg-white shadow-xl flex flex-col transition-all duration-300"
          style={{ width: `${sidebarWidth}%` }}
        >
          {/* 侧边栏头部 */}
          <div className="flex items-center justify-between p-4 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-indigo-50">
            <div className="flex items-center gap-2 flex-1 min-w-0">
              <MessageCircle className="w-5 h-5 text-blue-600 flex-shrink-0" />
              <h3 className="font-semibold text-gray-800 truncate">
                {(selectedCard.data as any)?.title || '卡片详情'}
              </h3>
            </div>
            <button
              onClick={() => setSelectedCardId(null)}
              className="p-1 hover:bg-white rounded transition-colors flex-shrink-0"
            >
              <X className="w-4 h-4 text-gray-500" />
            </button>
          </div>

          {/* 卡片详情区域 */}
          <div className="flex-1 overflow-y-auto">
            {/* 详细内容卡片 */}
            <div className="p-4 border-b border-gray-200 bg-gray-50">
              <div className="bg-white rounded-lg p-4 shadow-sm">
                <h4 className="font-semibold text-gray-800 mb-3">详细信息</h4>
                
                {/* 渲染卡片内容 */}
                <div className="space-y-3 text-sm">
                  <div className="whitespace-pre-wrap text-gray-700">
                    {(selectedCard.data as any)?.content}
                  </div>
                  
                  {/* 详细数据 */}
                  {(selectedCard.data as any)?.details && (
                    <div className="mt-4 pt-4 border-t border-gray-200">
                      <div className="space-y-2">
                        {Object.entries((selectedCard.data as any).details).map(([key, value]) => (
                          <div key={key} className="flex justify-between items-center">
                            <span className="text-gray-600">{key}:</span>
                            <span className="font-semibold text-gray-900">{String(value)}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>

                {/* 时间戳 */}
                <div className="mt-3 pt-3 border-t border-gray-200 text-xs text-gray-500">
                  生成时间：{(selectedCard.data as any)?.timestamp}
                </div>
              </div>
            </div>

            {/* AI对话区域 */}
            <div className="flex-1 bg-white">
              <div className="p-4">
                <div className="flex items-center gap-2 mb-4">
                  <div className="w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center">
                    <MessageCircle className="w-4 h-4 text-white" />
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-800 text-sm">针对这个结果继续对话</h4>
                    <p className="text-xs text-gray-500">向AI提问或请求进一步分析</p>
                  </div>
                </div>

                {/* 快捷问题建议 */}
                <div className="space-y-2 mb-4">
                  <p className="text-xs font-medium text-gray-600">快捷提问：</p>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={() => {
                        aiAssistantRef.current?.sendMessage(`详细解释一下${(selectedCard.data as any)?.title}的结果`);
                      }}
                      className="text-xs px-3 py-1.5 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 transition-colors border border-blue-200"
                    >
                      详细解释
                    </button>
                    <button
                      onClick={() => {
                        aiAssistantRef.current?.sendMessage('如何改进这个结果？');
                      }}
                      className="text-xs px-3 py-1.5 bg-purple-50 text-purple-700 rounded-lg hover:bg-purple-100 transition-colors border border-purple-200"
                    >
                      如何改进
                    </button>
                    <button
                      onClick={() => {
                        aiAssistantRef.current?.sendMessage('有什么风险需要注意？');
                      }}
                      className="text-xs px-3 py-1.5 bg-orange-50 text-orange-700 rounded-lg hover:bg-orange-100 transition-colors border border-orange-200"
                    >
                      风险提示
                    </button>
                  </div>
                </div>
              </div>

              {/* 集成AIAssistant组件 */}
              <div className="h-96">
                <AIAssistant
                  sessionId={sessionId}
                  initialMessages={messages}
                  onMessagesChange={handleMessagesChange}
                  showWelcomeScreen={false}
                  agentType="guidance"
                  ref={aiAssistantRef}
                />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 浮动的对话栏切换按钮（无选中卡片时显示） */}
      {!selectedCardId && nodes.length > 0 && (
        <button
          className="fixed bottom-8 right-8 w-14 h-14 bg-blue-500 hover:bg-blue-600 text-white rounded-full shadow-2xl flex items-center justify-center transition-all hover:scale-110 z-10"
          onClick={() => {
            // 如果有结果卡片，选中最新的
            const latestResult = nodes.filter(n => n.type === 'resultCard')[0];
            if (latestResult) {
              setSelectedCardId(latestResult.id);
            }
          }}
          title="打开AI助手"
        >
          <MessageCircle className="w-6 h-6" />
        </button>
      )}
    </div>
  );
};

export default CanvasWorkspacePage;

