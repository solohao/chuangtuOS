import React, { useState, useEffect, useRef, useCallback, forwardRef, useImperativeHandle } from 'react';
import {
    Send,
    Paperclip,
    Mic,
    Sparkles,
    TrendingUp,
    AlertTriangle,
    History,
    Bot,
    Target,
    Users,
    Lightbulb,
    X,
    FileText
} from 'lucide-react';
import { startupAgentService, type StreamChunk } from '../../../services/startupAgentService';
import { Message } from '../../../types/chat.types';
import StreamingText from '../../../components/StreamingText';
import { fileUploadService, type UploadedFile } from '../../../services/fileUpload.service';
import FileUploadModal from '../../../components/common/FileUploadModal';
import DocumentUploadGuide from '../../../components/common/DocumentUploadGuide';

interface AIAssistantProps {
    projectId?: string;
    sessionId?: string; // 新增：从外部传入sessionId
    initialMessages?: Message[]; // 新增：初始消息列表
    onAnalysisStart?: (analysis: any) => void;
    onAnalysisComplete?: (result: any) => void;
    onMessagesChange?: (messages: Message[]) => void; // 新增：消息变化回调
    onToggleSessionHistory?: () => void; // 新增：切换会话历史
    isSessionHistoryOpen?: boolean; // 新增：会话历史开启状态
    isLoadingSession?: boolean; // 新增：会话切换加载状态
    showWelcomeScreen?: boolean; // 新增：是否显示欢迎界面
    agentType?: string; // 新增：智能体类型
}

// 定义ref接口
export interface AIAssistantRef {
    sendMessage: (message: string) => void;
}

interface CollaborationStatus {
    guidanceActive: boolean;
    scoringActive: boolean;
    currentScore?: number;
    currentGrade?: string;
    riskAlerts?: Array<{
        type: string;
        level: string;
        description: string;
        timestamp: string;
    }>;
    hypothesesCount?: number;
    validationProgress?: number;
}

const AIAssistant = forwardRef<AIAssistantRef, AIAssistantProps>(({
    sessionId: propSessionId, // 使用propSessionId
    initialMessages, // 使用初始消息
    onAnalysisStart,
    onAnalysisComplete,
    onMessagesChange, // 使用消息变化回调
    onToggleSessionHistory, // 会话历史切换
    isSessionHistoryOpen, // 会话历史状态
    isLoadingSession, // 会话加载状态
    showWelcomeScreen = false, // 是否显示欢迎界面
    agentType = 'guidance' // 智能体类型，默认为创业引导
}, ref) => {
    // 会话ID管理 - 优先使用传入的sessionId，否则生成新的
    const [sessionId] = useState<string>(() =>
        propSessionId || `session_${Date.now()}_${Math.random().toString(36).substring(2, 11)}`
    );

    // 监听外部sessionId变化
    const [currentSessionId, setCurrentSessionId] = useState<string>(sessionId);
    const [isInitialized, setIsInitialized] = useState(false);

    useEffect(() => {
        if (propSessionId && propSessionId !== currentSessionId) {
            setCurrentSessionId(propSessionId);
        }
        if (!isInitialized) {
            setIsInitialized(true);
        }
    }, [propSessionId, currentSessionId, isInitialized]);

    const [messages, setMessages] = useState<Message[]>(initialMessages || [
        {
            id: '1',
            type: 'ai',
            content: agentType === 'scoring' 
                ? '👋 您好！我是评分智能体，专注于项目评估和风险分析。我将基于四层假设验证状态，为您提供实时评分、风险预警和数据分析。请描述您的项目，让我开始评估吧！'
                : '👋 您好！我是创业引导智能体，专注于假设验证和创业指导。我将基于精益创业方法论，引导您完成需求、市场、商业、执行四层假设的系统性验证。请描述您的创业想法，让我们开始吧！',
            timestamp: new Date(Date.now() - 5 * 60 * 1000)
        }
    ]);

    // 本地控制欢迎界面显示状态
    const [localShowWelcome, setLocalShowWelcome] = useState(showWelcomeScreen);

    // 同步父组件的欢迎界面状态，但如果已有用户消息则不显示欢迎界面
    useEffect(() => {
        const hasUserMessages = messages.some(msg => msg.type === 'user');
        setLocalShowWelcome(showWelcomeScreen && !hasUserMessages);
    }, [showWelcomeScreen, messages]);

    // 调试：打印消息状态 (防抖)
    useEffect(() => {
        const timeoutId = setTimeout(() => {
            console.log('AIAssistant消息状态:', {
                messagesCount: messages.length,
                hasInitialMessages: !!initialMessages,
                initialMessagesLength: initialMessages?.length || 0,
                sessionId: currentSessionId
            });
        }, 100); // 100ms防抖

        return () => clearTimeout(timeoutId);
    }, [messages.length, !!initialMessages, currentSessionId]); // 只监听数量变化，不监听具体内容

    // 消息同步
    useEffect(() => {
        if (isInitialized) {
            onMessagesChange?.(messages);
        }
    }, [messages, isInitialized]);

    // 支持外部重置消息列表
    const resetMessages = useCallback((newMessages: Message[]) => {
        setMessages(newMessages.length > 0 ? newMessages : [
            {
                id: '1',
                type: 'ai',
                content: '👋 您好！我是您的AI创业指导团队。我们由创业引导智能体和评分智能体组成，将为您提供专业的创业分析和实时评估。请描述您的创业想法，让我们开始吧！',
                timestamp: new Date(Date.now() - 5 * 60 * 1000)
            }
        ]);
    }, []);

    // 监听initialMessages变化（用于会话切换），增加会话级去抖与幂等保护
    useEffect(() => {
        if (!isInitialized) return;
        if (!initialMessages || initialMessages.length === 0) return;

        // 以会话ID + 首条消息ID + 长度构成幂等Key
        const nextKey = `${currentSessionId}:${initialMessages[0]?.id || 'nil'}:${initialMessages.length}`;
        if (lastSyncedKeyRef.current === nextKey) return;

        // 同一会话内，若用户已开始对话，不再用initialMessages强制覆盖，避免来回触发
        const hasUserMessages = messages.some(m => m.type === 'user');
        if (hasUserMessages && lastSyncedKeyRef.current.startsWith(`${currentSessionId}:`)) {
            return;
        }

        // 执行一次性同步
        resetMessages(initialMessages);
        lastSyncedKeyRef.current = nextKey;
    }, [currentSessionId, initialMessages, resetMessages, isInitialized, messages]);

    const [inputMessage, setInputMessage] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const [, setIsWaitingForClarification] = useState(false);
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const lastSyncedKeyRef = useRef<string>('');
    
    // 文件上传相关状态
    const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
    const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    // 智能体协作状态
    const [collaborationStatus, setCollaborationStatus] = useState<CollaborationStatus>({
        guidanceActive: false,
        scoringActive: false
    });

    // 智能体工作进度状态
    const [agentProgress, setAgentProgress] = useState<{
        isWorking: boolean;
        currentStage: string;
        currentTask: string;
        progress: number;
    }>({
        isWorking: false,
        currentStage: '',
        currentTask: '',
        progress: 0
    });

    // 会话ID管理
    const [, setRequestId] = useState<string>('');

    // 暴露给父组件的方法
    useImperativeHandle(ref, () => ({
        sendMessage: (message: string) => {
            handleSendMessage(message);
        }
    }), []);

    // 快捷建议 - 根据智能体类型提供不同的选项
    const quickSuggestions = agentType === 'scoring' ? [
        '请对项目进行四层假设评分',
        '分析需求假设验证程度',
        '评估市场假设完整性',
        '检查商业模式可行性',
        '评价团队执行能力'
    ] : [
        '分析创业可行性',
        '评估市场潜力',
        '商业模式建议',
        '风险评估',
        '资源匹配'
    ];

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    // 移除自动滚动效果，让用户手动控制滚动
    // useEffect(() => {
    //     scrollToBottom();
    // }, [messages]);

    // 流式显示辅助函数
    const addStreamingMessage = (
        messageId: string,
        messageType: 'ai' | 'system',
        content: string,
        prefix: string = '',
        streamingSpeed: number = 30,
        onComplete?: () => void
    ) => {
        // 先添加一个带前缀的空消息
        setMessages(prev => [...prev, {
            id: messageId,
            type: messageType,
            content: prefix,
            timestamp: new Date()
        }]);

        // 根据内容长度智能调整流式显示参数
        const contentLength = content.length;
        let chunkSize = 3;
        let actualSpeed = streamingSpeed;

        if (contentLength > 500) {
            // 长文本：增大块大小，减少延迟
            chunkSize = 5;
            actualSpeed = Math.max(15, streamingSpeed - 10);
        } else if (contentLength > 200) {
            // 中等文本：适中参数
            chunkSize = 4;
            actualSpeed = Math.max(20, streamingSpeed - 5);
        }

        // 流式显示消息内容
        let currentIndex = 0;

        const streamMessage = () => {
            if (currentIndex < content.length) {
                const nextChunkSize = Math.min(chunkSize, content.length - currentIndex);
                const nextChunk = content.slice(currentIndex, currentIndex + nextChunkSize);

                setMessages(prev => prev.map(msg =>
                    msg.id === messageId
                        ? { ...msg, content: msg.content + nextChunk }
                        : msg
                ));

                currentIndex += nextChunkSize;
                setTimeout(streamMessage, actualSpeed);
            } else {
                // 流式显示完成
                setIsTyping(false);
                onComplete?.();
            }
        };

        // 开始流式显示
        setIsTyping(true);
        setTimeout(streamMessage, 100);
    };

    const handleSendMessage = async (message?: string) => {
        const messageToSend = message || inputMessage.trim();
        if (!messageToSend) return;

        // 立即隐藏欢迎界面 - 在任何其他操作之前
        setLocalShowWelcome(false);

        // 生成新的请求ID
        const newRequestId = `req_${Date.now()}_${Math.random().toString(36).substring(2, 11)}`;
        setRequestId(newRequestId);

        // 添加用户消息
        const userMessage: Message = {
            id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_user`,
            type: 'user',
            content: messageToSend,
            timestamp: new Date()
        };
        setMessages(prev => [...prev, userMessage]);
        setInputMessage('');
        setIsTyping(true);

        // 重置协作状态
        setCollaborationStatus({
            guidanceActive: false,
            scoringActive: false
        });

        try {
            // 开始分析
            onAnalysisStart?.({
                query: messageToSend,
                sessionId: currentSessionId, // 使用currentSessionId
                requestId: newRequestId
            });

            // 根据智能体类型调用不同的API
            const collaborationMode = agentType === 'scoring' ? 'scoring_only' : 'guidance_only';
            
            if (agentType === 'guidance') {
                // 使用创业引导智能体V2 API
                await startupAgentService.analyzeEntrepreneurshipGuidanceStream(
                    {
                        query: messageToSend,
                        project_type: 'startup_guidance',
                        session_id: currentSessionId
                    },
                    (chunk) => {
                        handleStreamChunk(chunk);
                    }
                );
            } else if (agentType === 'scoring') {
                // 使用评分智能体V2 API
                await startupAgentService.analyzeScoringV2Stream(
                    {
                        query: messageToSend,
                        project_type: 'startup_scoring',
                        session_id: currentSessionId
                    },
                    (chunk) => {
                        handleStreamChunk(chunk);
                    }
                );
            } else {
                // 兼容原有双智能体协作模式
            await startupAgentService.analyzeDualAgentCollaborationStream(
                {
                    query: messageToSend,
                    project_description: messageToSend,
                    project_type: 'startup_guidance',
                    collaboration_mode: collaborationMode,
                        session_id: currentSessionId,
                        user_id: 'current_user',
                    analysis_type: agentType === 'scoring' ? 'scoring' : 'comprehensive'
                },
                (chunk) => {
                    handleStreamChunk(chunk);
                }
            );
            }
        } catch (error) {
            console.error(`${agentType === 'scoring' ? '评分智能体' : agentType === 'guidance' ? '创业引导智能体' : '双智能体协作'}分析失败:`, error);
            const errorMessage: Message = {
                id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_error`,
                type: 'ai',
                content: `抱歉，${agentType === 'scoring' ? '评分智能体' : agentType === 'guidance' ? '创业引导智能体' : 'AI创业指导团队'}暂时不可用，请稍后重试。`,
                timestamp: new Date()
            };
            setMessages(prev => [...prev, errorMessage]);

            // 重置协作状态
            setCollaborationStatus({
                guidanceActive: false,
                scoringActive: false
            });
        } finally {
            setIsTyping(false);
        }
    };

    const handleStreamChunk = (chunk: StreamChunk) => {
        console.log(`收到${agentType === 'scoring' ? '评分智能体' : agentType === 'guidance' ? '创业引导智能体' : '双智能体协作'}流式数据:`, chunk);

        switch (chunk.type) {
            case 'collaboration_start':
                // 智能体分析开始
                setCollaborationStatus(prev => ({
                    ...prev,
                    guidanceActive: agentType === 'guidance' || agentType !== 'scoring',
                    scoringActive: agentType === 'scoring' || agentType !== 'guidance'
                }));

                const startMessage: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_start`,
                    type: 'system',
                    content: chunk.message || (agentType === 'scoring' 
                        ? '📊 评分智能体已启动，正在为您分析...'
                        : agentType === 'guidance'
                            ? '🤖 创业引导智能体已启动，正在为您分析...'
                            : '🤝 AI创业指导团队已启动，正在为您分析...'),
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, startMessage]);
                break;

            // 新增：智能体初始化完成
            case 'agents_initialized': {
                const initMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_agents_initialized`,
                    type: 'system',
                    content: chunk.message || '🤖 智能体初始化完成',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, initMsg]);
                break;
            }

            // 新增：分析开始
            case 'analysis_start': {
                const analysisStartMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_analysis_start`,
                    type: 'system',
                    content: chunk.message || '🔍 开始分析',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, analysisStartMsg]);
                break;
            }

            // 新增：状态结果（来自状态机）
            case 'state_result': {
                const stateName = (chunk as any).state || 'state';
                const msgText = chunk.message ? `【${stateName}】${chunk.message}` : `【${stateName}】阶段结果更新`;
                const stateResultMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_state_result`,
                    type: 'ai',
                    content: msgText,
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, stateResultMsg]);
                break;
            }

            // 新增：协作总结（单智能体模式也会返回摘要）
            case 'collaboration_summary': {
                const g = (chunk as any).guidance_insights ?? 0;
                const s = (chunk as any).scoring_insights ?? 0;
                const summaryMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_collab_summary`,
                    type: 'system',
                    content: chunk.message || `📋 分析摘要：引导洞察${g}条，评分洞察${s}条`,
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, summaryMsg]);
                break;
            }

            // 新增：状态转换说明
            case 'state_transition': {
                const stateTransitionMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_state_transition`,
                    type: 'system',
                    content: chunk.message || '🔄 状态转换中...',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, stateTransitionMsg]);
                break;
            }

            // 新增：假设形成阶段消息
            case 'hypothesis_formation_start': {
                const hypothesisStartMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_hypothesis_start`,
                    type: 'system',
                    content: chunk.message || '🎯 开始假设形成分析...',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, hypothesisStartMsg]);
                break;
            }

            case 'hypothesis_formation_progress': {
                if (chunk.message) {
                    // 如果消息较长，使用流式显示
                    if (chunk.message.length > 100) {
                        const hypothesisProgressId = `${Date.now()}_hypothesis_progress_streaming`;
                        addStreamingMessage(hypothesisProgressId, 'ai', chunk.message, '🔍 ', 25);
                    } else {
                        const hypothesisProgressMsg: Message = {
                            id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_hypothesis_progress`,
                            type: 'ai',
                            content: chunk.message,
                            timestamp: new Date()
                        };
                        setMessages(prev => [...prev, hypothesisProgressMsg]);
                    }
                }
                break;
            }

            case 'hypothesis_formation_complete': {
                if (chunk.message) {
                    const hypothesisCompleteId = `${Date.now()}_hypothesis_complete_streaming`;
                    addStreamingMessage(hypothesisCompleteId, 'ai', chunk.message, '✅ ', 20);
                }
                break;
            }

            case 'validation_design_start': {
                const validationStartMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_validation_start`,
                    type: 'system',
                    content: chunk.message || '🛠️ 开始设计验证方案...',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, validationStartMsg]);
                break;
            }

            // 新增：反馈流式输出处理
            case 'feedback_start': {
                // 更新进度状态
                const stage = (chunk as any).stage || '分析中';
                setAgentProgress(prev => ({
                    ...prev,
                    isWorking: true,
                    currentStage: stage,
                    currentTask: chunk.message || '处理中...',
                }));

                // 开始反馈流式输出
                const feedbackStartMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_feedback_streaming`,
                    type: 'system',
                    content: '',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, feedbackStartMsg]);
                break;
            }

            case 'feedback_stream': {
                // 更新反馈流式内容
                if (chunk.accumulated_content) {
                    setMessages(prev => {
                        const lastMessage = prev[prev.length - 1];
                        if (lastMessage && lastMessage.id.includes('feedback_streaming')) {
                            return prev.map(msg =>
                                msg.id === lastMessage.id
                                    ? { ...msg, content: chunk.accumulated_content || '' }
                                    : msg
                            );
                        } else {
                            // 创建新的反馈流式消息
                            return [...prev, {
                                id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_feedback_streaming`,
                                type: 'system' as const,
                                content: chunk.accumulated_content || '',
                                timestamp: new Date()
                            }];
                        }
                    });
                }
                break;
            }

            case 'feedback_complete': {
                // 完成反馈流式输出
                setMessages(prev => {
                    const lastMessage = prev[prev.length - 1];
                    if (lastMessage && lastMessage.id.includes('feedback_streaming')) {
                        return prev.map(msg =>
                            msg.id === lastMessage.id
                                ? { 
                                    ...msg, 
                                    content: chunk.final_content || msg.content,
                                    id: msg.id.replace('streaming', 'final')
                                }
                                : msg
                        );
                    }
                    return prev;
                });
                break;
            }

            // 新增：信息提取过程反馈
            case 'extraction_start': {
                const extractionStartMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_extraction`,
                    type: 'system',
                    content: chunk.message || '🔍 开始信息提取...',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, extractionStartMsg]);
                break;
            }

            case 'extraction_progress': {
                const extractionProgressMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_extraction_progress`,
                    type: 'system',
                    content: chunk.message || '',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, extractionProgressMsg]);
                break;
            }

            case 'extraction_complete': {
                if (chunk.message) {
                    const extractionCompleteId = `${Date.now()}_extraction_complete_streaming`;
                    addStreamingMessage(extractionCompleteId, 'ai', chunk.message, '✅ ', 20);
                }
                break;
            }

            case 'extraction_error': {
                const extractionErrorMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_extraction_error`,
                    type: 'system',
                    content: `⚠️ ${chunk.message || '提取过程出现问题'}`,
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, extractionErrorMsg]);
                break;
            }

            case 'extraction_retry': {
                const extractionRetryMsg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_extraction_retry`,
                    type: 'system',
                    content: chunk.message || '🔄 正在重试...',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, extractionRetryMsg]);
                break;
            }

            case 'state_complete': {
                // 状态处理完成
                break;
            }

            case 'guidance_start':
                // 创业引导智能体开始工作
                const guidanceStartMessage: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_guidance_start`,
                    type: 'system',
                    content: '💬 创业引导智能体正在分析您的想法...',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, guidanceStartMessage]);
                break;

            case 'scoring_start':
                // 评分智能体开始工作
                setCollaborationStatus(prev => ({
                    ...prev,
                    scoringActive: true
                }));
                break;

            case 'start':
                // 智能体开始分析
                if (chunk.message) {
                    const startMessage: Message = {
                        id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_start`,
                        type: 'system',
                        content: `🚀 ${chunk.message}`,
                        timestamp: new Date()
                    };
                    setMessages(prev => [...prev, startMessage]);
                }
                break;

            case 'progress':
                if (chunk.message) {
                    const progressMessage: Message = {
                        id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_progress`,
                        type: 'system',
                        content: `📊 ${chunk.message}`,
                        timestamp: new Date()
                    };
                    setMessages(prev => [...prev, progressMessage]);
                }
                break;

            case 'analysis':
                // 分析阶段信息 - 支持流式显示
                if (chunk.message) {
                    // 如果消息较长，使用流式显示
                    if (chunk.message.length > 50) {
                        const analysisId = `${Date.now()}_analysis_streaming`;
                        addStreamingMessage(analysisId, 'ai', chunk.message, '💡 ', 30);
                    } else {
                        // 短消息直接显示
                        const analysisMessage: Message = {
                            id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_analysis`,
                            type: 'system',
                            content: `💡 ${chunk.message}`,
                            timestamp: new Date()
                        };
                        setMessages(prev => [...prev, analysisMessage]);
                    }
                }
                break;

            case 'clarification_needed':
                // 需要澄清用户意图 - 支持流式显示
                if (chunk.message) {
                    const clarificationId = `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_clarification_streaming`;

                    // 使用辅助函数进行流式显示，完成后设置等待澄清状态
                    addStreamingMessage(
                        clarificationId,
                        'ai',
                        chunk.message,
                        '',
                        25,
                        () => setIsWaitingForClarification(true)
                    );
                }
                break;

            case 'waiting_for_clarification':
                // 等待用户澄清
                setIsTyping(false);
                setIsWaitingForClarification(true);
                break;

            case 'clarification_received':
                // 收到澄清信息
                setIsWaitingForClarification(false);
                setIsTyping(true);
                break;

            case 'clarification':
                // 澄清阶段信息 - 支持流式显示
                if (chunk.message) {
                    // 如果消息较长，使用流式显示
                    if (chunk.message.length > 50) {
                        const clarificationId = `${Date.now()}_clarification_streaming`;
                        addStreamingMessage(clarificationId, 'ai', chunk.message, '🔍 ', 30);
                    } else {
                        // 短消息直接显示
                        const clarificationMessage: Message = {
                            id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_clarification`,
                            type: 'system',
                            content: `🔍 ${chunk.message}`,
                            timestamp: new Date()
                        };
                        setMessages(prev => [...prev, clarificationMessage]);
                    }
                }
                break;

            case 'clarification_processing_start': {
                const msg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_clar_proc_start`,
                    type: 'system',
                    content: chunk.message || '🔄 正在基于会话历史处理澄清回应...',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, msg]);
                break;
            }

            case 'processing_error': {
                const msg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_processing_error`,
                    type: 'ai',
                    content: `❌ 处理错误: ${chunk.message || chunk.error || '未知错误'}`,
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, msg]);
                setAgentProgress(prev => ({ ...prev, isWorking: false }));
                break;
            }

            case 'node_complete':
                // 工作流节点完成（暂时忽略，因为我们现在直接使用创业引导智能体）
                console.log('工作流节点完成:', chunk);
                break;

            case 'content':
            case 'stream':
            case 'guidance_stream':
                // 创业引导智能体的流式输出 - 实时显示
                if (chunk.accumulated_content || chunk.content) {
                    setMessages(prev => {
                        const lastMessage = prev[prev.length - 1];
                        if (lastMessage && lastMessage.type === 'ai' && lastMessage.id.includes('streaming')) {
                            // 更新现有的流式消息，优先使用累积内容
                            return prev.map(msg =>
                                msg.id === lastMessage.id
                                    ? { ...msg, content: chunk.accumulated_content || (msg.content + (chunk.content || '')) }
                                    : msg
                            );
                        } else {
                            // 创建新的流式消息
                            return [...prev, {
                                id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_streaming`,
                                type: 'ai' as const,
                                content: chunk.accumulated_content || chunk.content || '',
                                timestamp: new Date()
                            }];
                        }
                    });
                }
                break;

            case 'scoring_update':
                // 评分智能体的后台更新
                if (chunk.data) {
                    setCollaborationStatus(prev => ({
                        ...prev,
                        currentScore: chunk.data.current_score,
                        currentGrade: chunk.data.current_grade,
                        hypothesesCount: chunk.data.hypotheses_count,
                        validationProgress: chunk.data.validation_progress,
                        riskAlerts: chunk.data.risk_alerts || prev.riskAlerts
                    }));
                }
                break;

            case 'risk_alert':
                // 风险预警处理
                const riskAlert = {
                    type: chunk.data?.risk_type || 'general',
                    level: chunk.data?.level || 'medium',
                    description: chunk.message || '检测到潜在风险',
                    timestamp: new Date().toISOString()
                };

                setCollaborationStatus(prev => ({
                    ...prev,
                    riskAlerts: [...(prev.riskAlerts || []), riskAlert]
                }));

                // 显示风险预警消息
                const riskMessage: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_risk`,
                    type: 'system',
                    content: `⚠️ 风险提醒: ${riskAlert.description}`,
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, riskMessage]);
                break;

            case 'scoring_display_ready':
                // 评分展示就绪
                if (chunk.data?.scores) {
                    setCollaborationStatus(prev => ({
                        ...prev,
                        currentScore: chunk.data.scores.total_score,
                        currentGrade: chunk.data.scores.grade
                    }));
                }
                break;

            // 新增：评分智能体完成，输出评分结果摘要
            case 'scoring_complete': {
                const data: any = (chunk as any).data || {};
                const total = data.overall_score ?? 0;
                const grade = data.grade ?? 'N/A';
                const layers = data.layer_scores ?? {};
                const recs: string[] = data.recommendations?.map((r: any) => r.title || r) || [];

                let text = '📊 智能评分完成\n';
                text += `• 综合评分：${total} 分 (${grade}级)\n`;
                if (layers && Object.keys(layers).length > 0) {
                    text += '• 各层评分：\n';
                    Object.entries(layers).forEach(([k, v]) => {
                        text += `  - ${k}：${v} 分\n`;
                    });
                }
                if (recs.length > 0) {
                    text += '• 建议：\n';
                    recs.slice(0, 3).forEach((r, i) => {
                        text += `  ${i + 1}. ${r}\n`;
                    });
                }

                const scoringDoneId = `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_scoring_result_streaming`;
                addStreamingMessage(scoringDoneId, 'ai', text, '', 20);
                break;
            }

            // 新增：创业引导智能体完成（简单提示）
            case 'guidance_complete': {
                const msg: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_guidance_complete`,
                    type: 'system',
                    content: chunk.message || '✅ 创业引导分析完成',
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, msg]);
                break;
            }

            case 'hypothesis_formed':
                // 假设形成通知
                if (chunk.data?.hypothesis_count) {
                    setCollaborationStatus(prev => ({
                        ...prev,
                        hypothesesCount: chunk.data.hypothesis_count
                    }));
                }
                break;

            case 'validation_completed':
                // 验证完成通知
                if (chunk.data?.validation_progress) {
                    setCollaborationStatus(prev => ({
                        ...prev,
                        validationProgress: chunk.data.validation_progress
                    }));
                }
                break;

            case 'stream_complete':
                // 流式输出完成，确保显示最终完整内容
                if (chunk.final_content) {
                    setMessages(prev => {
                        const lastMessage = prev[prev.length - 1];
                        if (lastMessage && lastMessage.type === 'ai' && lastMessage.id.includes('streaming')) {
                            // 更新为最终完整内容
                            return prev.map(msg =>
                                msg.id === lastMessage.id
                                    ? { ...msg, content: chunk.final_content || msg.content || '', id: msg.id.replace('streaming', 'final') }
                                    : msg
                            );
                        }
                        return prev;
                    });
                }

                // 重置进度状态
                setAgentProgress(prev => ({
                    ...prev,
                    isWorking: false,
                    currentStage: '',
                    currentTask: '',
                    progress: 0
                }));
                break;

            case 'result':
                if (chunk.data) {
                    // 显示结构化的分析结果 - 使用流式显示
                    const resultId = `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_result_streaming`;
                    const formattedResult = formatAnalysisResult(chunk.data);

                    // 使用流式显示分析结果
                    addStreamingMessage(resultId, 'ai', formattedResult, '', 20);
                }
                break;

            case 'collaboration_complete':
            case 'complete':
                // 协作完成
                setCollaborationStatus(prev => ({
                    ...prev,
                    guidanceActive: false,
                    scoringActive: false
                }));

                onAnalysisComplete?.({
                    type: 'collaboration_complete',
                    message: agentType === 'scoring' 
                        ? '评分智能体分析完成'
                        : agentType === 'guidance'
                            ? '创业引导智能体分析完成'
                            : '双智能体协作分析完成',
                    content: chunk.message,
                    collaborationSummary: chunk.data?.collaboration_summary
                });
                setIsTyping(false);
                break;

            case 'error':
                const errorMessage: Message = {
                    id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_error`,
                    type: 'ai',
                    content: `❌ ${chunk.error || (agentType === 'scoring' ? '评分分析过程中出现错误' : agentType === 'guidance' ? '创业引导分析过程中出现错误' : '协作分析过程中出现错误')}`,
                    timestamp: new Date()
                };
                setMessages(prev => [...prev, errorMessage]);

                // 重置协作状态
                setCollaborationStatus({
                    guidanceActive: false,
                    scoringActive: false
                });
                setIsTyping(false);
                break;

            default:
                // 处理其他未知类型的chunk
                console.log('未处理的chunk类型:', chunk.type, chunk);
                break;
        }
    };

    // 格式化分析结果 - 支持不同智能体模式
    const formatAnalysisResult = (data: any): string => {
        if (!data) return '分析结果为空';

        // 检查是否是智能体分析结果
        if (data.collaboration_summary || data.guidance_result || data.scoring_result) {
            return formatCollaborationResult(data);
        }

        // 兼容原有的需求分析结果格式
        let result = '📋 **分析结果**\n\n';

        if (data.project_overview) {
            result += `**项目概述：**\n`;
            result += `• 描述：${data.project_overview.description || '未提供'}\n`;
            result += `• 类别：${data.project_overview.category || '未分类'}\n`;
            result += `• 复杂度：${data.project_overview.complexity || '未评估'}\n\n`;
        }

        if (data.functional_requirements && data.functional_requirements.length > 0) {
            result += `**功能需求：**\n`;
            data.functional_requirements.slice(0, 5).forEach((req: string, index: number) => {
                result += `${index + 1}. ${req}\n`;
            });
            result += '\n';
        }

        if (data.success_criteria && data.success_criteria.length > 0) {
            result += `**成功标准：**\n`;
            data.success_criteria.slice(0, 3).forEach((criteria: string, index: number) => {
                result += `${index + 1}. ${criteria}\n`;
            });
            result += '\n';
        }

        if (data.risks_and_challenges && data.risks_and_challenges.length > 0) {
            result += `**风险与挑战：**\n`;
            data.risks_and_challenges.slice(0, 3).forEach((risk: string, index: number) => {
                result += `${index + 1}. ${risk}\n`;
            });
            result += '\n';
        }

        if (data.recommendations && data.recommendations.length > 0) {
            result += `**建议：**\n`;
            data.recommendations.slice(0, 3).forEach((rec: string, index: number) => {
                result += `${index + 1}. ${rec}\n`;
            });
        }

        return result;
    };

    // 格式化分析结果
    const formatCollaborationResult = (data: any): string => {
        let result = agentType === 'scoring' 
            ? '📊 **评分智能体分析结果**\n\n'
            : agentType === 'guidance'
                ? '🤖 **创业引导智能体分析结果**\n\n'
                : '🤝 **双智能体协作分析结果**\n\n';

        // 协作摘要
        if (data.collaboration_summary) {
            const summary = data.collaboration_summary;
            result += `**协作概况：**\n`;
            result += `• 工作模式：${agentType === 'scoring' ? '评分智能体' : agentType === 'guidance' ? '创业引导智能体' : summary.mode || '双智能体'}\n`;
            result += `• 引导分析：${summary.guidance_success ? '✅ 完成' : '❌ 失败'}\n`;
            result += `• 评分分析：${summary.scoring_success ? '✅ 完成' : '❌ 失败'}\n`;
            result += `• 信号交换：${summary.signals_exchanged || 0} 次\n\n`;
        }

        // 创业引导结果
        if (data.guidance_result && data.guidance_result.success) {
            const guidance = data.guidance_result;
            result += `**💬 创业引导分析：**\n`;

            if (guidance.startup_type) {
                result += `• 创业类型：${guidance.startup_type}\n`;
            }

            if (guidance.hypothesis_layers) {
                result += `• 假设层次：${Object.keys(guidance.hypothesis_layers).length} 层\n`;
            }

            if (guidance.validation_methods && guidance.validation_methods.length > 0) {
                result += `• 验证方法：${guidance.validation_methods.slice(0, 3).join('、')}\n`;
            }

            result += '\n';
        }

        // 评分结果
        if (data.scoring_result && data.scoring_result.success) {
            const scoring = data.scoring_result;
            result += `**📊 智能评分结果：**\n`;

            if (scoring.overall_score) {
                result += `• 综合评分：${scoring.overall_score.total_score || 0} 分 (${scoring.overall_score.grade || 'N/A'}级)\n`;

                if (scoring.overall_score.layer_scores) {
                    const layers = scoring.overall_score.layer_scores;
                    result += `• 需求假设：${layers.需求假设 || 0} 分\n`;
                    result += `• 市场假设：${layers.市场假设 || 0} 分\n`;
                    result += `• 商业假设：${layers.商业假设 || 0} 分\n`;
                    result += `• 执行假设：${layers.执行假设 || 0} 分\n`;
                }
            }

            if (scoring.critical_risks && scoring.critical_risks.length > 0) {
                result += `• 关键风险：${scoring.critical_risks.length} 项\n`;
            }

            result += '\n';
        }

        // 关键洞察
        if (data.key_insights && data.key_insights.length > 0) {
            result += `**💡 关键洞察：**\n`;
            data.key_insights.slice(0, 3).forEach((insight: string, index: number) => {
                result += `${index + 1}. ${insight}\n`;
            });
            result += '\n';
        }

        // 下一步建议
        if (data.next_steps && data.next_steps.length > 0) {
            result += `**🎯 下一步建议：**\n`;
            data.next_steps.slice(0, 3).forEach((step: string, index: number) => {
                result += `${index + 1}. ${step}\n`;
            });
        }

        return result;
    };

    const handleInputChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
        setInputMessage(e.target.value);
        // 如果用户开始输入且欢迎界面还在显示，立即隐藏
        if (localShowWelcome && e.target.value.trim()) {
            setLocalShowWelcome(false);
        }
    };

    const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };

    const handleQuickSuggestionClick = (suggestion: string) => {
        handleSendMessage(suggestion);
    };

    // 文件上传处理函数
    const handleFileUploaded = (file: UploadedFile) => {
        setUploadedFiles(prev => [...prev, file]);
        
        // 自动将文件内容添加到输入框
        const formattedContent = fileUploadService.formatFileContentForAI(file);
        setInputMessage(prev => {
            const separator = prev.trim() ? '\n\n' : '';
            return prev + separator + formattedContent;
        });
        
        // 显示成功消息
        const successMessage: Message = {
            id: `${Date.now()}_${Math.random().toString(36).substring(2, 11)}_upload_success`,
            type: 'system',
            content: `✅ 文档上传成功：${file.name} (${(file.size / 1024).toFixed(2)} KB)`,
            timestamp: new Date()
        };
        setMessages(prev => [...prev, successMessage]);
    };

    // 触发文件上传模态框
    const handlePaperclipClick = () => {
        setIsUploadModalOpen(true);
    };

    // 移除已上传的文件
    const handleRemoveFile = (fileId: string) => {
        setUploadedFiles(prev => prev.filter(f => f.id !== fileId));
        
        // 从输入框中移除对应的文件内容
        const fileToRemove = uploadedFiles.find(f => f.id === fileId);
        if (fileToRemove) {
            const formattedContent = fileUploadService.formatFileContentForAI(fileToRemove);
            setInputMessage(prev => prev.replace(formattedContent, '').trim());
        }
    };

    return (
        <div className="w-full h-full bg-white flex flex-col">
            {/* 对话头部 - 紧凑布局 */}
            <div className="flex-shrink-0 px-3 py-1.5 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-purple-50">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <div className="w-6 h-6 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
                            <Sparkles className="w-3 h-3 text-white" />
                        </div>
                        <div>
                            <h3 className="font-medium text-gray-900 text-sm">
                                {agentType === 'scoring' 
                                    ? '评分智能体'
                                    : agentType === 'guidance'
                                        ? '创业引导智能体'
                                        : 'AI创业指导团队'
                                }
                            </h3>
                            <p className="text-xs text-gray-500">
                                {agentType === 'scoring' 
                                    ? '专业评分 · 风险预警'
                                    : agentType === 'guidance'
                                        ? '假设验证 · 创业指导'
                                        : '双智能体协作 · 实时分析'
                                }
                            </p>
                        </div>
                    </div>

                    {/* 操作按钮区域 */}
                    <div className="flex items-center gap-2">
                        {/* 会话历史按钮 */}
                        <button
                            onClick={onToggleSessionHistory}
                            disabled={isLoadingSession}
                            className={`p-1.5 rounded-full transition-colors ${isSessionHistoryOpen
                                ? 'bg-blue-100 text-blue-600'
                                : 'text-gray-400 hover:text-gray-600 hover:bg-gray-50'
                                } disabled:opacity-50`}
                            title="会话历史"
                        >
                            <History className="w-4 h-4" />
                        </button>
                    </div>
                </div>
            </div>

            {/* 智能体工作进度指示器 */}
            {agentProgress.isWorking && (
                <div className="flex-shrink-0 px-3 py-2 bg-blue-50 border-b border-blue-200">
                    <div className="flex items-center gap-3">
                        <div className="flex items-center gap-2">
                            <div className="w-4 h-4 bg-blue-500 rounded-full animate-pulse"></div>
                            <span className="text-sm font-medium text-blue-700">
                                {agentProgress.currentStage}
                            </span>
                        </div>
                        <div className="flex-1">
                            <div className="text-xs text-blue-600">
                                {agentProgress.currentTask}
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* 消息列表 */}
            <div className="flex-1 min-h-0 overflow-y-auto">
                <div className="p-3 space-y-3">
                    {/* 实时评分卡片 */}
                    {(collaborationStatus.currentScore !== undefined || collaborationStatus.riskAlerts?.length) && (
                        <div className="mx-0 mb-3 p-2 bg-gradient-to-r from-blue-50 to-green-50 rounded-lg border border-blue-200">
                            <div className="flex items-center justify-between mb-1">
                                <div className="flex items-center gap-2">
                                    <TrendingUp className="w-3.5 h-3.5 text-blue-600" />
                                    <span className="text-xs font-medium text-gray-700">实时评估</span>
                                </div>
                                {collaborationStatus.currentScore !== undefined && (
                                    <div className="flex items-center gap-1">
                                        <div className="text-sm font-bold text-blue-600">
                                            {collaborationStatus.currentScore}分
                                        </div>
                                        {collaborationStatus.currentGrade && (
                                            <div className="text-xs text-gray-600">
                                                ({collaborationStatus.currentGrade}级)
                                            </div>
                                        )}
                                    </div>
                                )}
                            </div>

                            {/* 进度指示器 */}
                            {(collaborationStatus.hypothesesCount || collaborationStatus.validationProgress) && (
                                <div className="flex items-center gap-3 text-xs text-gray-600 mb-1">
                                    {collaborationStatus.hypothesesCount && (
                                        <span>假设数量: {collaborationStatus.hypothesesCount}</span>
                                    )}
                                    {collaborationStatus.validationProgress && (
                                        <span>验证进度: {Math.round(collaborationStatus.validationProgress * 100)}%</span>
                                    )}
                                </div>
                            )}

                            {/* 风险预警 */}
                            {collaborationStatus.riskAlerts && collaborationStatus.riskAlerts.length > 0 && (
                                <div className="mt-2">
                                    {collaborationStatus.riskAlerts.slice(-2).map((alert, index) => (
                                        <div key={`${alert.timestamp}_${index}`} className={`flex items-center gap-2 text-xs p-2 rounded mb-1 ${alert.level === 'high'
                                            ? 'bg-red-100 text-red-700'
                                            : alert.level === 'medium'
                                                ? 'bg-orange-100 text-orange-700'
                                                : 'bg-yellow-100 text-yellow-700'
                                            }`}>
                                            <AlertTriangle className="w-3 h-3" />
                                            <span>{alert.description}</span>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    )}

                    {/* 欢迎界面 - 仅在没有用户消息时显示 */}
                    {localShowWelcome && !messages.some(msg => msg.type === 'user') && (
                        <div className="flex items-center justify-center h-full">
                            <div className="text-center max-w-2xl mx-auto p-6">
                                <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center mx-auto mb-4">
                                    <Sparkles className="w-8 h-8 text-white" />
                                </div>

                                <h1 className="text-2xl font-bold text-gray-900 mb-3">
                                    {agentType === 'scoring' 
                                        ? '欢迎使用评分智能体' 
                                        : '欢迎使用创业引导智能体'
                                    }
                                </h1>

                                <p className="text-base text-gray-600 mb-6">
                                    {agentType === 'scoring' 
                                        ? '实时评分 · 风险预警 · 数据分析' 
                                        : '智能分析 · 假设验证 · 专业建议'
                                    }
                                </p>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    {agentType === 'scoring' ? (
                                        // 评分智能体功能卡片
                                        <>
                                            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
                                                <div className="flex items-center gap-3 mb-3">
                                                    <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center">
                                                        <TrendingUp className="w-4 h-4 text-purple-600" />
                                                    </div>
                                                    <h3 className="text-base font-semibold text-gray-900">实时评分</h3>
                                                </div>
                                                <p className="text-gray-600 text-sm">
                                                    基于四层假设验证状态，实时生成项目综合评分和等级评定
                                                </p>
                                            </div>

                                            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
                                                <div className="flex items-center gap-3 mb-3">
                                                    <div className="w-8 h-8 bg-red-100 rounded-lg flex items-center justify-center">
                                                        <AlertTriangle className="w-4 h-4 text-red-600" />
                                                    </div>
                                                    <h3 className="text-base font-semibold text-gray-900">风险预警</h3>
                                                </div>
                                                <p className="text-gray-600 text-sm">
                                                    智能识别项目风险点，提供及时的风险预警和应对建议
                                                </p>
                                            </div>

                                            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
                                                <div className="flex items-center gap-3 mb-3">
                                                    <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                                                        <Target className="w-4 h-4 text-blue-600" />
                                                    </div>
                                                    <h3 className="text-base font-semibold text-gray-900">验证追踪</h3>
                                                </div>
                                                <p className="text-gray-600 text-sm">
                                                    追踪需求、市场、商业、执行四层假设的验证进度和完整性
                                                </p>
                                            </div>

                                            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
                                                <div className="flex items-center gap-3 mb-3">
                                                    <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center">
                                                        <Bot className="w-4 h-4 text-green-600" />
                                                    </div>
                                                    <h3 className="text-base font-semibold text-gray-900">数据分析</h3>
                                                </div>
                                                <p className="text-gray-600 text-sm">
                                                    提供详细的数据分析报告，支持数据驱动的决策制定
                                                </p>
                                            </div>
                                        </>
                                    ) : (
                                        // 创业引导智能体功能卡片
                                        <>
                                            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
                                                <div className="flex items-center gap-3 mb-3">
                                                    <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                                                        <TrendingUp className="w-4 h-4 text-blue-600" />
                                                    </div>
                                                    <h3 className="text-base font-semibold text-gray-900">假设验证</h3>
                                                </div>
                                                <p className="text-gray-600 text-sm">
                                                    基于精益创业方法论，引导您完成四层假设的系统性验证
                                                </p>
                                            </div>

                                            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
                                                <div className="flex items-center gap-3 mb-3">
                                                    <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center">
                                                        <Target className="w-4 h-4 text-green-600" />
                                                    </div>
                                                    <h3 className="text-base font-semibold text-gray-900">智能分析</h3>
                                                </div>
                                                <p className="text-gray-600 text-sm">
                                                    多维度项目分析，包括市场潜力、技术可行性、商业模式等评估
                                                </p>
                                            </div>

                                            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
                                                <div className="flex items-center gap-3 mb-3">
                                                    <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center">
                                                        <Bot className="w-4 h-4 text-purple-600" />
                                                    </div>
                                                    <h3 className="text-base font-semibold text-gray-900">专业建议</h3>
                                                </div>
                                                <p className="text-gray-600 text-sm">
                                                    基于分析结果提供具体的改进建议和下一步行动计划
                                                </p>
                                            </div>

                                            <div className="bg-white rounded-lg p-4 shadow-sm border border-gray-100">
                                                <div className="flex items-center gap-3 mb-3">
                                                    <div className="w-8 h-8 bg-orange-100 rounded-lg flex items-center justify-center">
                                                        <Users className="w-4 h-4 text-orange-600" />
                                                    </div>
                                                    <h3 className="text-base font-semibold text-gray-900">资源匹配</h3>
                                                </div>
                                                <p className="text-gray-600 text-sm">
                                                    智能匹配相关政策支持、孵化器资源和投资机会
                                                </p>
                                            </div>
                                        </>
                                    )}
                                </div>

                                {/* 文档上传指南 */}
                                <div className="mt-6">
                                    <DocumentUploadGuide />
                                </div>
                            </div>
                        </div>
                    )}

                    {/* 消息列表 */}
                    {!localShowWelcome && messages.map((message) => (
                        <div key={message.id}>
                            <div className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}>
                                <div className={`max-w-[85%] rounded-xl px-3 py-2 ${message.type === 'user'
                                    ? 'bg-blue-600 text-white'
                                    : message.type === 'system'
                                        ? 'bg-gray-100 text-gray-700 text-sm'
                                        : 'bg-white border border-gray-200 text-gray-800 shadow-sm'
                                    }`}>
                                    {message.id.includes('streaming') || message.id.includes('final') ? (
                                        <StreamingText
                                            content={message.content}
                                            isStreaming={message.id.includes('streaming')}
                                            className="text-sm leading-normal"
                                        />
                                    ) : (
                                        <p className="text-sm leading-normal whitespace-pre-wrap">{message.content}</p>
                                    )}

                                    {/* 澄清问题 */}
                                    {message.metadata?.clarificationQuestions && (
                                        <div className="mt-3 space-y-2">
                                            <p className="text-xs font-medium text-gray-600">请回答以下问题：</p>
                                            {message.metadata.clarificationQuestions.map((q: string, index: number) => (
                                                <button
                                                    key={index}
                                                    onClick={() => handleSendMessage(q)}
                                                    className="block w-full text-left p-2 text-xs bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors"
                                                >
                                                    {q}
                                                </button>
                                            ))}
                                        </div>
                                    )}

                                    <p className="text-xs mt-1 opacity-70">
                                        {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                    </p>
                                </div>
                            </div>
                        </div>
                    ))}

                    {/* 正在输入指示器 */}
                    {isTyping && (
                        <div className="flex justify-start">
                            <div className="bg-white border border-gray-200 rounded-xl px-3 py-2 shadow-sm">
                                <div className="flex items-center space-x-2">
                                    <div className="flex space-x-1">
                                        <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" />
                                        <div className="w-2 h-2 bg-green-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                                        <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                                    </div>
                                    <span className="text-sm text-gray-500">
                                        {agentType === 'scoring' 
                                            ? '评分智能体分析中...'
                                            : agentType === 'guidance'
                                                ? '创业引导智能体分析中...'
                                                : collaborationStatus.guidanceActive && collaborationStatus.scoringActive
                                                    ? 'AI团队协作分析中...'
                                                    : collaborationStatus.guidanceActive
                                                        ? '创业引导分析中...'
                                                        : collaborationStatus.scoringActive
                                                            ? '智能评分中...'
                                                            : '正在启动AI团队...'}
                                    </span>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
                <div ref={messagesEndRef} />
            </div>

            {/* 快捷建议 - 始终显示（除非AI正在工作） */}
            {!collaborationStatus.guidanceActive && !isTyping && (
                <div className="flex-shrink-0 px-3 py-2 border-t border-gray-100">
                    <p className="text-xs text-gray-500 mb-2">
                        {messages.length <= 1 ? '快速开始：' : '快捷指令：'}
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                        {quickSuggestions.map((suggestion, index) => (
                            <button
                                key={`suggestion_${index}_${suggestion.slice(0, 10)}`}
                                onClick={() => handleQuickSuggestionClick(suggestion)}
                                className="px-2.5 py-1 text-xs bg-gradient-to-r from-blue-50 to-purple-50 hover:from-blue-100 hover:to-purple-100 text-gray-700 rounded-full border border-blue-200 transition-colors"
                            >
                                {suggestion}
                            </button>
                        ))}
                    </div>
                </div>
            )}



            {/* 已上传文件显示区域 */}
            {uploadedFiles.length > 0 && (
                <div className="flex-shrink-0 px-3 py-2 border-t border-gray-100 bg-gray-50">
                    <p className="text-xs text-gray-500 mb-2">已上传文档：</p>
                    <div className="flex flex-wrap gap-2">
                        {uploadedFiles.map((file) => (
                            <div
                                key={file.id}
                                className="flex items-center gap-2 px-2 py-1 bg-white border border-gray-200 rounded-lg text-xs"
                            >
                                <FileText className="w-3 h-3 text-blue-500" />
                                <span className="text-gray-700 max-w-32 truncate" title={file.name}>
                                    {file.name}
                                </span>
                                <span className="text-gray-400">
                                    ({(file.size / 1024).toFixed(1)}KB)
                                </span>
                                <button
                                    onClick={() => handleRemoveFile(file.id)}
                                    className="text-gray-400 hover:text-red-500 transition-colors"
                                    title="移除文件"
                                >
                                    <X className="w-3 h-3" />
                                </button>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* 输入区域 - 适配水平布局 */}
            <div className="flex-shrink-0 px-3 py-2 border-t border-gray-200">
                <div className="flex items-end gap-2">
                    <div className="flex-1 relative">
                        <textarea
                            value={inputMessage}
                            onChange={handleInputChange}
                            onKeyDown={handleKeyDown}
                            placeholder="描述您的创业想法，AI团队将为您提供专业分析和实时评估..."
                            className="w-full px-3 py-2 pr-10 border border-gray-300 rounded-xl resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                            rows={1}
                            style={{ minHeight: '40px', maxHeight: '100px' }}
                            disabled={isTyping}
                        />
                        <div className="absolute right-2 bottom-2 flex items-center gap-1">
                            <button
                                onClick={handlePaperclipClick}
                                className="p-1 text-gray-400 hover:text-blue-600 transition-colors"
                                title="上传文档 (支持PDF、Word、TXT、Markdown)"
                            >
                                <Paperclip className="w-3.5 h-3.5" />
                            </button>
                            <button
                                className="p-1 text-gray-400 hover:text-gray-600 transition-colors"
                                title="语音输入"
                            >
                                <Mic className="w-3.5 h-3.5" />
                            </button>
                        </div>
                    </div>
                    <button
                        onClick={() => handleSendMessage()}
                        disabled={!inputMessage.trim() || isTyping}
                        className="w-10 h-10 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white rounded-full flex items-center justify-center transition-colors"
                        title="发送消息"
                    >
                        <Send className="w-4 h-4" />
                    </button>
                </div>
            </div>

            {/* 文件上传模态框 */}
            <FileUploadModal
                isOpen={isUploadModalOpen}
                onClose={() => setIsUploadModalOpen(false)}
                onFileUploaded={handleFileUploaded}
            />
        </div>
    );
});

export default AIAssistant;