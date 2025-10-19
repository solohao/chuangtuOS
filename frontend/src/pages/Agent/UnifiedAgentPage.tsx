import React, { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import { useParams } from 'react-router-dom';
import { BarChart3, FileText, Lightbulb, TrendingUp, Clock, CheckCircle, Bot, Target, MessageSquare, Award, Layout } from 'lucide-react';
import ProjectSidebar from './components/ProjectSidebar';
import AIAssistant from './components/AIAssistant';
import { ProjectOverviewTab } from './components/tabs/ProjectOverviewTab';
import { ScoringDashboardTab } from './components/tabs/ScoringDashboardTab';
import ScoringReportTab from './components/tabs/ScoringReportTab';
import CanvasWorkspaceTab from './components/tabs/CanvasWorkspaceTab';
import { AnalysisTabsContainer } from './components/AnalysisTabsContainer';
import ResizablePanel from '../../components/common/ResizablePanel';
import SessionHistoryDrawer from '../../components/specialized/SessionHistoryDrawer';
import { hypothesesService, type HypothesesState } from '../../services/hypothesesService';
import { chatSessionService } from '../../services/chatSessionService';
import { chatHistoryService } from '../../services/chatHistoryService';
import { startupAgentService } from '../../services/startupAgentService';

interface Project {
  id: string;
  name: string;
  status: 'active' | 'paused' | 'completed';
  type: 'owned' | 'participated' | 'watching';
  progress: number;
  stage: 'idea' | 'validation' | 'growth' | 'expansion';
  health: 'excellent' | 'good' | 'warning' | 'critical';
  teamCompletion: number;
  fundingStatus: number;
  marketValidation: number;
  score?: number;
  grade?: string;
}

interface AnalysisTab {
  id: string;
  title: string;
  icon: React.ReactNode;
  status: 'pending' | 'active' | 'completed' | 'disabled';
  content?: React.ReactNode;
  progress?: number;
  visible?: boolean; // 新增：控制标签页是否显示
}

// 四层假设状态接口已从hypothesesService导入，无需重复定义

interface RealTimeHypothesesData {
  hypotheses: HypothesesState;
  keywords: string[];
  confidence: number;
  completeness: number;
  consistency: number;
  lastUpdated: string;
}

interface ReportGenerationState {
  isGenerating: boolean;
  isReady: boolean;
  error: string | null;
  reportContent: string | null;
  reportData: any | null; // 结构化报告数据
  progress: number; // 生成进度 0-100
  warning?: string; // 新增：用于报告生成过程中的警告信息
}

const UnifiedAgentPage: React.FC = () => {
  const { agentType = 'guidance' } = useParams<{ agentType?: string }>();
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [currentAnalysis, setCurrentAnalysis] = useState<any>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  // 四层假设状态管理
  const [realTimeHypotheses, setRealTimeHypotheses] = useState<RealTimeHypothesesData | null>(null);
  const [sessionId, setSessionId] = useState<string>('');
  const [hypothesesPollingInterval, setHypothesesPollingInterval] = useState<NodeJS.Timeout | null>(null);

  // 会话历史管理
  const [isSessionHistoryOpen, setIsSessionHistoryOpen] = useState(false);
  const [isLoadingSession, setIsLoadingSession] = useState(false);
  const [currentMessages, setCurrentMessages] = useState<any[]>([]);
  const [sessionMessages, setSessionMessages] = useState<{ [key: string]: any[] }>({});

  // 评分报告生成状态
  const [reportGenerationState, setReportGenerationState] = useState<ReportGenerationState>({
    isGenerating: false,
    isReady: false,
    error: null,
    reportContent: null,
    reportData: null,
    progress: 0,
    warning: undefined
  });

  // 改进建议生成状态
  const [suggestionsGenerationState, setSuggestionsGenerationState] = useState<{
    isGenerating: boolean;
    isReady: boolean;
    error: string | null;
    suggestionsData: any | null;
    progress: number;
    warning?: string;
  }>({
    isGenerating: false,
    isReady: false,
    error: null,
    suggestionsData: null,
    progress: 0,
    warning: undefined
  });

  // 使用useRef存储定时器引用，避免状态更新导致的重复轮询
  const pollingIntervalRef = useRef<NodeJS.Timeout | null>(null);
  const isPollingRef = useRef<boolean>(false);
  const aiAssistantRef = useRef<any>(null);



  // 根据智能体类型配置标签页 - 使用useMemo确保状态正确更新
  const analysisTabs = useMemo<AnalysisTab[]>(() => {
    const baseTabs = [
    {
      id: 'overview',
      title: '项目对话',
        icon: <MessageSquare className="w-4 h-4" />,
        status: 'active' as const,
      content: null,
      visible: true // 两种智能体都显示
      }
    ];

    // 根据智能体类型添加不同的第二个标签页
    if (agentType === 'guidance') {
      baseTabs.push({
        id: 'suggestions',
        title: '改进建议',
        icon: <Lightbulb className="w-4 h-4" />,
        status: 'active' as const,
        content: null,
        visible: true
      });
    } else if (agentType === 'scoring') {
      baseTabs.push({
        id: 'scoring_report',
        title: '评分报告',
        icon: <Award className="w-4 h-4" />,
        status: 'active' as const,
        content: null,
        visible: true
      });
    }

    // 添加画布工作台标签（两种智能体都显示）
    baseTabs.push({
      id: 'canvas',
      title: '画布工作台',
      icon: <Layout className="w-4 h-4" />,
      status: 'active' as const,
      content: null,
      visible: true
    });

    // 保留原有的隐藏标签页（用于向后兼容）
    baseTabs.push(
    {
      id: 'progress',
      title: '分析进度',
      icon: <Clock className="w-4 h-4" />,
        status: 'active' as const,
        content: null,
      visible: false // 隐藏但保留代码
    },
    {
      id: 'report',
      title: '详细报告',
      icon: <FileText className="w-4 h-4" />,
        status: 'active' as const,
        content: null,
      visible: false // 隐藏但保留代码
      }
    );

    return baseTabs;
  }, [agentType, currentMessages.length]);

  const [activeTabId, setActiveTabId] = useState('overview');

  // 初始化会话ID
  useEffect(() => {
    const newSessionId = `session_${Date.now()}_${Math.random().toString(36).substring(2, 11)}`;
    setSessionId(newSessionId);
    console.log('初始化新会话:', newSessionId);
  }, []);

  // 清理定时器的useEffect - 修正依赖
  useEffect(() => {
    return () => {
      if (pollingIntervalRef.current) {
        clearInterval(pollingIntervalRef.current);
        pollingIntervalRef.current = null;
        isPollingRef.current = false;
      }
    };
  }, []); // 移除依赖，只在组件卸载时清理

  // 获取实时假设状态 - 添加防抖机制
  const fetchRealTimeHypotheses = useCallback(async () => {
    if (!sessionId || isPollingRef.current === false) return;

    try {
      const response = await hypothesesService.getHypothesesState(sessionId);
      if (response.success && response.data) {
        setRealTimeHypotheses({
          hypotheses: response.data.updated_hypotheses || {},
          keywords: response.data.extracted_keywords || [],
          confidence: response.data.confidence_scores?.extraction_confidence || 0,
          completeness: response.data.confidence_scores?.hypothesis_completeness || 0,
          consistency: response.data.confidence_scores?.consistency_score || 0,
          lastUpdated: response.data.processing_timestamp || new Date().toISOString()
        });
      }
    } catch (error) {
      console.error('获取实时假设状态失败:', error);
    }
  }, [sessionId]);

  // 开始实时假设状态轮询 - 重构为更安全的实现
  const startHypothesesPolling = useCallback(() => {
    // 防止重复启动
    if (isPollingRef.current) {
      return;
    }

    // 清除现有的轮询
    if (pollingIntervalRef.current) {
      clearInterval(pollingIntervalRef.current);
      pollingIntervalRef.current = null;
    }

    console.log('开始假设状态轮询，会话ID:', sessionId);
    isPollingRef.current = true;

    // 立即获取一次
    fetchRealTimeHypotheses();

    // 设置定时轮询（每10秒，减少频率）
    const interval = setInterval(() => {
      if (isPollingRef.current) {
        fetchRealTimeHypotheses();
      }
    }, 10000);
    
    pollingIntervalRef.current = interval;
    setHypothesesPollingInterval(interval);
  }, [sessionId, fetchRealTimeHypotheses]);

  // 停止实时假设状态轮询 - 重构为更安全的实现
  const stopHypothesesPolling = useCallback(() => {
    console.log('停止假设状态轮询');
    isPollingRef.current = false;
    
    if (pollingIntervalRef.current) {
      clearInterval(pollingIntervalRef.current);
      pollingIntervalRef.current = null;
    }
    
    setHypothesesPollingInterval(null);
  }, []);

  const handleSelectProject = (project: Project | null) => {
    setSelectedProject(project);
  };

  const handleToggleSidebar = () => {
    setSidebarCollapsed(!sidebarCollapsed);
  };

  // 处理分析开始
  const handleAnalysisStart = (analysis: any) => {
    setCurrentAnalysis(analysis);
    setIsAnalyzing(true);

    // 开始实时假设状态轮询
    startHypothesesPolling();

    // 保持在项目概览标签页（因为分析进度标签页已隐藏）
    setActiveTabId('overview');
  };

  // AIAssistant内消息变化时，同步到当前页状态，便于持久化
  const handleMessagesChange = useCallback((msgs: any[]) => {
    setCurrentMessages(msgs);
    setSessionMessages(prev => ({
      ...prev,
      [sessionId]: msgs
    }));
  }, [sessionId]);

  // 处理分析完成
  const handleAnalysisComplete = (result: any) => {
    setCurrentAnalysis(result);
    setIsAnalyzing(false);

    // 停止实时假设状态轮询
    stopHypothesesPolling();

    // 最后获取一次完整的假设状态
    fetchRealTimeHypotheses();

    // 不再自动切换标签页，保持在当前标签页
    // 用户可以手动点击标签页进行切换

    // 更新选中项目的评分信息
    if (selectedProject && result.scoring) {
      setSelectedProject(prev => prev ? {
        ...prev,
        score: result.scoring.total_score,
        grade: result.scoring.grade,
        status: 'completed' as const
      } : null);
    }

    // 持久化当前会话消息，确保历史对话可加载
    try {
      if (sessionId && currentMessages) {
        chatSessionService.saveSessionMessages(sessionId, currentMessages, {
          projectId: selectedProject?.id,
          agentId: 'entrepreneurship_guidance_v2',
          mode: 'orchestrated'
        }).catch(() => {});
      }
    } catch (e) {
      console.warn('保存会话消息失败(忽略)：', e);
    }
  };

  // 会话管理相关函数
  const handleToggleSessionHistory = () => {
    setIsSessionHistoryOpen(!isSessionHistoryOpen);
  };

  const handleSelectSession = async (selectedSessionId: string) => {
    if (selectedSessionId === sessionId) {
      setIsSessionHistoryOpen(false);
      return;
    }

    setIsLoadingSession(true);

    try {
      // 1. 停止当前轮询
      stopHypothesesPolling();

      // 2. 保存当前会话数据（如果有的话）
      if (sessionId && currentMessages.length > 0) {
        await chatSessionService.saveSessionMessages(
          sessionId,
          currentMessages,
          {
            projectId: selectedProject?.id,
            agentId: 'entrepreneurship_guidance_v2',
            mode: 'orchestrated'
          }
        );
      }

      // 3. 切换到新会话
      setSessionId(selectedSessionId);

      // 4. 加载新会话的数据
      await loadSessionData(selectedSessionId);

      // 5. 重启假设数据轮询
      startHypothesesPolling();

      // 6. 关闭会话历史抽屉
      setIsSessionHistoryOpen(false);

    } catch (error) {
      console.error('切换会话失败:', error);
    } finally {
      setIsLoadingSession(false);
    }
  };

  const loadSessionData = async (targetSessionId: string) => {
    try {
      // 并行加载会话相关的所有数据
      const [messages, hypothesesResponse] = await Promise.all([
        chatSessionService.getSessionMessages(targetSessionId),
        hypothesesService.getHypothesesState(targetSessionId).catch(() => null)
      ]);

      // 更新假设状态
      if (hypothesesResponse?.success && hypothesesResponse.data) {
        setRealTimeHypotheses({
          hypotheses: hypothesesResponse.data.updated_hypotheses || {},
          keywords: hypothesesResponse.data.extracted_keywords || [],
          confidence: hypothesesResponse.data.confidence_scores?.extraction_confidence || 0,
          completeness: hypothesesResponse.data.confidence_scores?.hypothesis_completeness || 0,
          consistency: hypothesesResponse.data.confidence_scores?.consistency_score || 0,
          lastUpdated: hypothesesResponse.data.processing_timestamp || new Date().toISOString()
        });
      } else {
        // 如果没有假设数据，重置状态
        setRealTimeHypotheses(null);
      }

      // 更新当前消息列表
      if (messages && messages.length > 0) {
        setCurrentMessages(messages);
        setSessionMessages(prev => ({
          ...prev,
          [targetSessionId]: messages
        }));
      } else {
        // 如果没有消息，保持当前消息不变（让AIAssistant显示默认消息）
        console.log('会话无消息，保持默认消息显示');
        setSessionMessages(prev => ({
          ...prev,
          [targetSessionId]: []
        }));
      }

      console.log(`已加载会话 ${targetSessionId} 的数据:`, {
        messagesCount: messages.length,
        hasHypotheses: !!hypothesesResponse?.success
      });

    } catch (error) {
      console.error('加载会话数据失败:', error);
    }
  };

  // 处理标签页切换
  const handleTabChange = (tabId: string) => {
    const tab = analysisTabs.find(t => t.id === tabId);
    if (tab && tab.status !== 'disabled' && tab.visible !== false) {
      setActiveTabId(tabId);
      
      // 如果是切换到评分报告标签页，需要检查是否有足够的对话内容生成报告
      if (tabId === 'scoring_report' && agentType === 'scoring') {
        if (currentMessages.length <= 1) {
          // 如果没有足够的对话内容，显示提示信息
          setReportGenerationState(prev => ({
            ...prev,
            isGenerating: false,
            isReady: false,
            error: null,
            reportContent: null,
            reportData: null,
            progress: 0
          }));
        } else {
          // 如果有对话内容，检查是否已经生成过报告
          if (!reportGenerationState.isReady && !reportGenerationState.isGenerating && !reportGenerationState.reportContent && !reportGenerationState.reportData) {
            // 开始生成报告
            generateScoringReport();
          }
        }
      }
      
      // 如果是切换到改进建议标签页，需要检查是否有足够的对话内容生成建议
      if (tabId === 'suggestions' && agentType === 'guidance') {
        if (currentMessages.length <= 1) {
          // 如果没有足够的对话内容，显示提示信息
          setSuggestionsGenerationState(prev => ({
            ...prev,
            isGenerating: false,
            isReady: false,
            error: null,
            suggestionsData: null,
            progress: 0
          }));
        } else {
          // 如果有对话内容，检查是否已经生成过建议
          if (!suggestionsGenerationState.isReady && !suggestionsGenerationState.isGenerating && !suggestionsGenerationState.suggestionsData) {
            // 开始生成建议
            generateImprovementSuggestions();
          }
        }
      }
    }
  };
  
  // 生成评分报告
  const generateScoringReport = async () => {
    if (!sessionId || reportGenerationState.isGenerating) return;
    
    try {
      setReportGenerationState(prev => ({
        ...prev,
        isGenerating: true,
        error: null,
        warning: undefined,
        reportContent: '', // 清空之前的内容
        reportData: null, // 清空之前的结构化数据
        progress: 0 // 重置进度
      }));
      
      // 先检查报告生成准备状态
      const readinessCheck = await startupAgentService.checkScoringReportReadiness(sessionId);
      
      if (!readinessCheck.success || !readinessCheck.data?.ready) {
        setReportGenerationState(prev => ({
          ...prev,
          isGenerating: false,
          error: readinessCheck.error || '对话内容不足以生成完整报告，请先进行更多对话'
        }));
        return;
      }
      
      // 收集报告内容
      let reportContent = '';
      let updateTimer: any = null;
      const debounceTime = 80; // 降低防抖时间到80毫秒，使更新更频繁但仍有缓冲
      let retryCount = 0;
      const maxRetries = 3;
      
      // 使用累积计数器来控制更新频率
      let chunkCount = 0;
      const updateThreshold = 5; // 每收到5个块更新一次，小块内容除外
      
      // 防抖动更新函数
      const debouncedUpdate = (content: string) => {
        if (updateTimer) clearTimeout(updateTimer);
        
        updateTimer = setTimeout(() => {
          setReportGenerationState(prev => ({
            ...prev,
            reportContent: content
          }));
        }, debounceTime);
      };
      
      const startReportGeneration = async () => {
        try {
          await startupAgentService.generateScoringReportStream(
            sessionId,
            'html',
            (chunk) => {
              console.log('收到报告生成数据类型:', chunk.type);
              
              if (chunk.type === 'ping') {
                // 心跳信号，忽略
                console.log('收到心跳信号');
                return;
              }
              
              if (chunk.type === 'report_start') {
                // 报告生成开始
                console.log('报告生成开始');
                setReportGenerationState(prev => ({
                  ...prev,
                  isGenerating: true,
                  error: null,
                  reportContent: '', // 清空之前的内容
                  progress: 0
                }));
              } else if (chunk.type === 'report_progress') {
                // 报告生成进度更新
                console.log('报告生成进度:', chunk.progress, '%');
                setReportGenerationState(prev => ({
                  ...prev,
                  progress: chunk.progress || 0
                }));
              } else if (chunk.type === 'report_stream' && chunk.content) {
                // 报告内容流式更新 - 使用累积计数器和防抖结合的更新策略
                console.log('收到报告内容片段长度:', chunk.content.length);
                reportContent += chunk.content;
                chunkCount++;
                
                // 对于小块内容，直接更新，不使用防抖
                if (chunk.content.length < 50) {
                  setReportGenerationState(prev => ({
                    ...prev,
                    reportContent: reportContent
                  }));
                } 
                // 对于大块内容，使用累积计数器控制更新频率
                else if (chunkCount >= updateThreshold) {
                  debouncedUpdate(reportContent);
                  chunkCount = 0; // 重置计数器
                }
              } else if (chunk.type === 'report_complete') {
                // 报告生成完成 - 清除定时器并立即更新
                console.log('报告生成完成，数据:', chunk.data ? '结构化数据' : '仅HTML内容');
                if (updateTimer) clearTimeout(updateTimer);
                
                setReportGenerationState({
                  isGenerating: false,
                  isReady: true,
                  error: null,
                  reportContent: chunk.final_content || reportContent,
                  reportData: chunk.data || null, // 结构化数据
                  progress: 100,
                  warning: chunk.warning
                });
              } else if (chunk.type === 'error') {
                // 报告生成错误 - 清除定时器
                console.error('报告生成错误:', chunk.message || chunk.error);
                if (updateTimer) clearTimeout(updateTimer);
                
                // 如果是连接错误且有内容，尝试保留内容并显示警告
                if ((chunk.error?.includes('connection') || chunk.error?.includes('timeout')) && reportContent) {
                  setReportGenerationState(prev => ({
                    ...prev,
                    isGenerating: false,
                    isReady: true,
                    error: null, // 不显示错误，因为有部分内容
                    reportContent: reportContent,
                    warning: '报告生成过程中连接中断，显示的内容可能不完整'
                  }));
                } else if (retryCount < maxRetries) {
                  // 尝试重试
                  console.log(`尝试重新生成报告 (${retryCount + 1}/${maxRetries})`);
                  retryCount++;
                  setTimeout(() => startReportGeneration(), 2000); // 2秒后重试
                } else {
                  // 重试次数用完，显示错误
                  setReportGenerationState(prev => ({
                    ...prev,
                    isGenerating: false,
                    error: chunk.message || chunk.error || '报告生成失败'
                  }));
                }
              } else {
                // 处理其他类型的事件
                console.log('未处理的事件类型:', chunk.type, chunk);
              }
            }
          );
        } catch (error) {
          console.error('生成评分报告失败:', error);
          
          // 如果已经有内容，尝试保留内容
          if (reportContent) {
            setReportGenerationState(prev => ({
              ...prev,
              isGenerating: false,
              isReady: true,
              reportContent: reportContent,
              warning: '报告生成过程中发生错误，显示的内容可能不完整'
            }));
          } else if (retryCount < maxRetries) {
            // 尝试重试
            console.log(`尝试重新生成报告 (${retryCount + 1}/${maxRetries})`);
            retryCount++;
            setTimeout(() => startReportGeneration(), 2000); // 2秒后重试
          } else {
            // 重试次数用完，显示错误
            setReportGenerationState(prev => ({
              ...prev,
              isGenerating: false,
              error: error instanceof Error ? error.message : '报告生成失败'
            }));
          }
        }
      };
      
      // 开始生成报告
      await startReportGeneration();
      
    } catch (error) {
      console.error('启动评分报告生成失败:', error);
      setReportGenerationState(prev => ({
        ...prev,
        isGenerating: false,
        error: error instanceof Error ? error.message : '报告生成失败'
      }));
    }
  };

  // 生成改进建议
  const generateImprovementSuggestions = async () => {
    if (!sessionId || suggestionsGenerationState.isGenerating) return;
    
    try {
      setSuggestionsGenerationState(prev => ({
        ...prev,
        isGenerating: true,
        error: null,
        warning: undefined,
        suggestionsData: null,
        progress: 0
      }));
      
      console.log('开始生成改进建议，会话ID:', sessionId);
      
      await startupAgentService.generateImprovementSuggestions(
        sessionId,
        (chunk) => {
          console.log('收到建议生成数据类型:', chunk.type);
          
          if (chunk.type === 'ping') {
            // 心跳信号，忽略
            return;
          }
          
          if (chunk.type === 'suggestions_start') {
            console.log('改进建议生成开始');
            setSuggestionsGenerationState(prev => ({
              ...prev,
              isGenerating: true,
              error: null,
              progress: 0
            }));
          } else if (chunk.type === 'suggestions_progress') {
            console.log('改进建议生成进度:', chunk.progress, '%');
            setSuggestionsGenerationState(prev => ({
              ...prev,
              progress: chunk.progress || 0
            }));
          } else if (chunk.type === 'suggestions_complete') {
            console.log('改进建议生成完成，数据:', chunk.data ? '结构化数据' : '无数据');
            
            setSuggestionsGenerationState({
              isGenerating: false,
              isReady: true,
              error: null,
              suggestionsData: chunk.data || null,
              progress: 100,
              warning: chunk.warning
            });
          } else if (chunk.type === 'error') {
            console.error('改进建议生成错误:', chunk.error);
            setSuggestionsGenerationState(prev => ({
              ...prev,
              isGenerating: false,
              error: chunk.error || chunk.message || '改进建议生成失败'
            }));
          } else {
            // 处理其他类型的事件
            console.log('未处理的建议事件类型:', chunk.type, chunk);
          }
        },
        currentMessages  // 传递对话历史
      );
      
    } catch (error) {
      console.error('启动改进建议生成失败:', error);
      setSuggestionsGenerationState(prev => ({
        ...prev,
        isGenerating: false,
        error: error instanceof Error ? error.message : '改进建议生成失败'
      }));
    }
  };

  return (
    <div className="w-full flex bg-gray-100" style={{ height: '100%' }}>
      {/* 隐藏项目管理器后的主内容区域 - 全屏显示 */}
      <div className="w-full h-full flex flex-col bg-white">
        {/* 顶部标签栏 */}
        <div className="flex-shrink-0 border-b border-gray-200">
          <div className="flex items-center justify-between px-4 py-2">
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                {agentType === 'scoring' ? (
                  <Target className="w-5 h-5 text-purple-600" />
                ) : (
                  <Bot className="w-5 h-5 text-blue-600" />
                )}
                <span className="font-medium text-gray-900">
                  {selectedProject
                    ? selectedProject.name
                    : agentType === 'scoring'
                      ? '评分智能体工作台'
                      : '创业引导智能体工作台'
                  }
                </span>
              </div>
              {selectedProject && (
                <div className="flex items-center space-x-2 text-sm text-gray-500">
                  <span>状态: {selectedProject.status}</span>
                  {selectedProject.score && (
                    <span>评分: {selectedProject.score}分 ({selectedProject.grade}级)</span>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* 分析标签页 */}
          <div className="flex space-x-1 px-4">
            {analysisTabs.filter(tab => tab.visible !== false).map(tab => (
              <button
                key={tab.id}
                onClick={() => handleTabChange(tab.id)}
                disabled={tab.status === 'disabled'}
                className={`
                  flex items-center gap-2 px-3 py-2 text-sm font-medium rounded-t-lg transition-all duration-200
                  ${activeTabId === tab.id
                    ? 'bg-white text-blue-600 border-t-2 border-blue-600'
                    : tab.status === 'disabled'
                      ? 'text-gray-400 cursor-not-allowed'
                      : tab.status === 'completed'
                        ? 'text-green-600 hover:bg-green-50'
                        : 'text-gray-600 hover:bg-gray-50'
                  }
                `}
              >
                {tab.status === 'completed' ? (
                  <CheckCircle className="w-4 h-4" />
                ) : (
                  tab.icon
                )}
                {tab.title}
                {tab.status === 'active' && isAnalyzing && tab.progress && (
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                )}
              </button>
            ))}
          </div>
        </div>

        {/* 主内容区域 - 动态显示内容 */}
        <div className="flex-1 overflow-hidden">
          {activeTabId === 'overview' ? (
            /* 对话区域 - 全宽显示 */
            <div className="w-full h-full">
            <AIAssistant
              projectId={selectedProject?.id}
              sessionId={sessionId}
              initialMessages={currentMessages}
              onAnalysisStart={handleAnalysisStart}
              onAnalysisComplete={handleAnalysisComplete}
              onMessagesChange={handleMessagesChange}
              onToggleSessionHistory={handleToggleSessionHistory}
              isSessionHistoryOpen={isSessionHistoryOpen}
              isLoadingSession={isLoadingSession}
              showWelcomeScreen={currentMessages.length <= 1}
              agentType={agentType}
                ref={aiAssistantRef}
              />
            </div>
          ) : (
            /* 分析标签页区域 - 全宽显示 */
            <div className="w-full h-full">
              <AnalysisTabsContainer
                activeTabId={activeTabId}
                analysisTabs={analysisTabs}
                selectedProject={selectedProject}
                currentAnalysis={currentAnalysis}
                isAnalyzing={isAnalyzing}
                realTimeHypotheses={realTimeHypotheses}
                onStartChat={(message) => {
                  if (aiAssistantRef.current) {
                    aiAssistantRef.current.focusInput();
                    if (message) {
                      aiAssistantRef.current.setInputValue(message);
                    }
                    // 切换回对话标签页
                    handleTabChange('overview');
                  }
                }}
                currentMessages={currentMessages}
                reportGenerationState={reportGenerationState}
                // 新增：改进建议相关状态
                suggestionsGenerationState={suggestionsGenerationState}
                onGenerateSuggestions={generateImprovementSuggestions}
            />
          </div>
          )}
        </div>
      </div>

      {/* 会话历史抽屉 */}
      <SessionHistoryDrawer
        isOpen={isSessionHistoryOpen}
        onClose={() => setIsSessionHistoryOpen(false)}
        onSelectSession={handleSelectSession}
        currentSessionId={sessionId}
      />
    </div>
  );
};

export default UnifiedAgentPage;