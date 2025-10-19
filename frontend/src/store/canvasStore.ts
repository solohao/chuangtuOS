import { create } from 'zustand';
import { Node, Edge, addEdge, applyNodeChanges, applyEdgeChanges, NodeChange, EdgeChange, Connection } from '@xyflow/react';

interface CanvasState {
  // 画布节点和边
  nodes: Node[];
  edges: Edge[];
  
  // AI工作流状态
  isAIWorking: boolean;
  currentWorkflow: string | null;
  
  // 对话栏状态
  isChatPanelOpen: boolean;
  chatPanelWidth: number;
  
  // 操作方法
  setNodes: (nodes: Node[]) => void;
  setEdges: (edges: Edge[]) => void;
  onNodesChange: (changes: NodeChange[]) => void;
  onEdgesChange: (changes: EdgeChange[]) => void;
  onConnect: (connection: Connection) => void;
  
  addNode: (node: Node) => void;
  addResultCard: (data: any, sourceNodeId?: string, handlePosition?: 'top' | 'right' | 'bottom' | 'left') => void;
  updateNodeData: (nodeId: string, data: any) => void;
  
  // AI工作流
  executeAIWorkflow: (actionType: string, nodeId: string, handlePosition?: 'top' | 'right' | 'bottom' | 'left') => Promise<void>;
  
  // 对话栏控制
  toggleChatPanel: () => void;
  setChatPanelWidth: (width: number) => void;
  
  // 模板初始化
  loadTemplate: (templateId: string) => void;
  
  // 重置画布
  resetCanvas: () => void;
}

export const useCanvasStore = create<CanvasState>((set, get) => ({
  nodes: [],
  edges: [],
  isAIWorking: false,
  currentWorkflow: null,
  isChatPanelOpen: true,
  chatPanelWidth: 20, // 20%
  
  setNodes: (nodes) => set({ nodes }),
  setEdges: (edges) => set({ edges }),
  
  onNodesChange: (changes) => {
    set({
      nodes: applyNodeChanges(changes, get().nodes),
    });
  },
  
  onEdgesChange: (changes) => {
    set({
      edges: applyEdgeChanges(changes, get().edges),
    });
  },
  
  onConnect: (connection) => {
    set({
      edges: addEdge(connection, get().edges),
    });
  },
  
  addNode: (node) => {
    set((state) => ({
      nodes: [...state.nodes, node],
    }));
  },
  
  addResultCard: (data, sourceNodeId?: string, handlePosition?: 'top' | 'right' | 'bottom' | 'left') => {
    const nodes = get().nodes;
    const newNodeId = `result-${Date.now()}`;
    
    // 如果指定了源节点，根据handle位置计算合适的位置
    let position = { x: Math.random() * 400 + 600, y: Math.random() * 300 + 200 };
    let sourceHandle = 'right'; // 默认从右侧连接
    let targetHandle = 'left';  // 默认连接到左侧
    
    if (sourceNodeId && handlePosition) {
      const sourceNode = nodes.find(n => n.id === sourceNodeId);
      if (sourceNode) {
        // 根据按钮方位计算结果卡片位置
        const baseDistance = 350;
        const existingResults = nodes.filter(n => n.type === 'resultCard');
        const offset = existingResults.length * 60;
        
        switch (handlePosition) {
          case 'top':
            position = {
              x: sourceNode.position.x + offset,
              y: sourceNode.position.y - baseDistance,
            };
            sourceHandle = 'top';
            targetHandle = 'bottom';
            break;
          case 'right':
            position = {
              x: sourceNode.position.x + baseDistance,
              y: sourceNode.position.y + offset - 100,
            };
            sourceHandle = 'right';
            targetHandle = 'left';
            break;
          case 'bottom':
            position = {
              x: sourceNode.position.x + offset,
              y: sourceNode.position.y + baseDistance,
            };
            sourceHandle = 'bottom';
            targetHandle = 'top';
            break;
          case 'left':
            position = {
              x: sourceNode.position.x - baseDistance,
              y: sourceNode.position.y + offset - 100,
            };
            sourceHandle = 'left';
            targetHandle = 'right';
            break;
        }
      }
    }

    const newNode: Node = {
      id: newNodeId,
      type: 'resultCard',
      position,
      data: {
        ...data,
        timestamp: new Date().toLocaleString('zh-CN'),
      },
    };
    
    get().addNode(newNode);
    
    // 自动创建连线，使用对应的handle
    if (sourceNodeId) {
      const newEdge = {
        id: `e-${sourceNodeId}-${newNodeId}`,
        source: sourceNodeId,
        target: newNodeId,
        sourceHandle,
        targetHandle,
        type: 'smoothstep',
        animated: true,
        style: { 
          stroke: data.type === 'evaluation' ? '#3b82f6' :
                  data.type === 'research' ? '#a855f7' :
                  data.type === 'competitor' ? '#f97316' :
                  data.type === 'trends' ? '#10b981' : '#94a3b8',
          strokeWidth: 2 
        },
      };
      
      set((state) => ({
        edges: [...state.edges, newEdge],
      }));
    }
  },
  
  updateNodeData: (nodeId, data) => {
    set((state) => ({
      nodes: state.nodes.map((node) =>
        node.id === nodeId
          ? { 
              ...node, 
              data: typeof data === 'function' 
                ? data(node.data) 
                : { ...node.data, ...data }
            }
          : node
      ),
    }));
  },
  
  executeAIWorkflow: async (actionType, nodeId, handlePosition) => {
    set({ isAIWorking: true, currentWorkflow: actionType });
    
    // 标记该功能为已使用
    get().updateNodeData(nodeId, (prevData: any) => ({
      ...prevData,
      usedActions: [...(prevData.usedActions || []), actionType].filter((v, i, a) => a.indexOf(v) === i), // 去重
    }));
    
    try {
      // 模拟AI工作流执行
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // 生成模拟结果
      const mockResults: Record<string, any> = {
        evaluate: {
          title: 'AI多维评估结果',
          content: '市场潜力: 8.5/10\n技术可行性: 7.8/10\n商业价值: 8.2/10\n竞争强度: 6.5/10\n团队匹配度: 7.5/10',
          type: 'evaluation',
          status: 'success',
          details: {
            '市场潜力': '8.5/10',
            '技术可行性': '7.8/10',
            '商业价值': '8.2/10',
            '竞争强度': '6.5/10',
            '团队匹配度': '7.5/10',
          }
        },
        research: {
          title: '用户调研结果',
          content: '通过分析32条小红书讨论，发现用户主要痛点集中在：\n1. 学习成本高（85%提及）\n2. 缺乏系统指导（72%提及）\n3. 商业化困难（68%提及）',
          type: 'research',
          status: 'success',
        },
        competitor: {
          title: '竞品分析结果',
          content: '主要竞品：\n• Product Hunt - 优势：流量大 劣势：无AI评估\n• IndieHackers - 优势：社区活跃 劣势：无系统指导\n\n差异化机会：AI深度集成 + 本地化社区',
          type: 'competitor',
          status: 'success',
        },
        trends: {
          title: 'Google趋势分析',
          content: '"AI创业"搜索量同比增长320%\n"独立开发者"搜索量持续上升\n最活跃地区：北京、上海、杭州、深圳',
          type: 'trends',
          status: 'success',
        }
      };
      
      const result = mockResults[actionType] || mockResults.evaluate;
      
      // 添加结果卡片，自动连接到源节点的对应handle
      get().addResultCard(result, nodeId, handlePosition);
      
      // TODO: 实际集成AI Agent API
      // const response = await fetch('/api/agent/execute', {
      //   method: 'POST',
      //   body: JSON.stringify({ action: actionType, nodeId }),
      // });
      // const result = await response.json();
      // get().addResultCard(result);
      
    } catch (error) {
      console.error('AI工作流执行失败:', error);
      get().addResultCard({
        title: '执行失败',
        content: '抱歉，AI工作流执行失败，请稍后重试。',
        type: actionType as any,
        status: 'error',
      }, nodeId, handlePosition);
    } finally {
      set({ isAIWorking: false, currentWorkflow: null });
    }
  },
  
  toggleChatPanel: () => {
    set((state) => ({
      isChatPanelOpen: !state.isChatPanelOpen,
    }));
  },
  
  setChatPanelWidth: (width) => {
    set({ chatPanelWidth: Math.min(Math.max(width, 15), 40) }); // 限制在15-40%之间
  },
  
  loadTemplate: (templateId) => {
    // 根据模板ID加载不同的初始画布
    const templates: Record<string, { nodes: Node[], edges: Edge[] }> = {
      'creative-validation': {
        nodes: [
          // 中心Idea节点（混合交互模式）
          {
            id: 'idea-1',
            type: 'ideaNode',
            position: { x: 400, y: 300 },
            data: {
              title: '我的创业想法',
              description: '在这里描述你的创意...',
              usedActions: [], // 追踪已使用的功能
              onEvaluate: () => get().executeAIWorkflow('evaluate', 'idea-1', 'top'),
              onResearch: () => get().executeAIWorkflow('research', 'idea-1', 'right'),
              onCompetitor: () => get().executeAIWorkflow('competitor', 'idea-1', 'bottom'),
              onTrends: () => get().executeAIWorkflow('trends', 'idea-1', 'left'),
            },
          },
        ],
        edges: [],
      },
      // 可以添加更多模板
      'blank-canvas': {
        nodes: [
          {
            id: 'idea-1',
            type: 'ideaNode',
            position: { x: 400, y: 300 },
            data: {
              title: '开始你的创意',
              description: '',
              isExpanded: false,
            },
          },
        ],
        edges: [],
      },
    };
    
    const template = templates[templateId] || templates['blank-canvas'];
    set({
      nodes: template.nodes,
      edges: template.edges,
    });
  },
  
  resetCanvas: () => {
    set({
      nodes: [],
      edges: [],
      isAIWorking: false,
      currentWorkflow: null,
    });
  },
}));

