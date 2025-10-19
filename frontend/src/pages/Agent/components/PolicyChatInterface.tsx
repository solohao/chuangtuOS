import React, { useState, useEffect, useRef } from 'react';
import {
    Send,
    Paperclip,
    Mic,
    FileText,
    AlertTriangle,
    CheckCircle,
    Info
} from 'lucide-react';
import { Message } from '../../../types/chat.types';
import { policyConsultationService, StreamChunk } from '../../../services/policyConsultationService';
import StreamingText from '../../../components/StreamingText';

// 政策类型定义
export type PolicyType = 'funding' | 'student' | 'lifecycle';

interface PolicyChatInterfaceProps {
    policyType: PolicyType;
    policyTitle: string;
    policyDescription: string;
    examples: string[];
}

const PolicyChatInterface: React.FC<PolicyChatInterfaceProps> = ({
    policyType,
    policyTitle,
    policyDescription,
    examples
}) => {
    const [messages, setMessages] = useState<Message[]>([]);
    const [inputMessage, setInputMessage] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const messagesEndRef = useRef<HTMLDivElement>(null);

    // 根据政策类型生成欢迎消息
    const getWelcomeMessage = (): Message => {
        const welcomeTexts = {
            funding: '👋 您好！我是资金政策咨询助手。我可以为您详细介绍政府资助基金、天使投资对接、银行贷款政策等资金支持相关政策。请告诉我您的具体需求！',
            student: '👋 您好！我是大学生创业政策咨询助手。我可以为您介绍创业扶持计划、学生贷款优惠、导师配对服务等大学生专项创业政策。有什么问题尽管问我！',
            lifecycle: '👋 您好！我是企业全生命周期政策咨询助手。我可以为您介绍初创期政策、成长期支持、成熟期激励等不同发展阶段的政策支持。请描述您企业的现状！'
        };

        return {
            id: 'welcome',
            type: 'ai',
            content: welcomeTexts[policyType],
            timestamp: new Date()
        };
    };

    // 初始化消息
    useEffect(() => {
        setMessages([getWelcomeMessage()]);
    }, [policyType]);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // 处理流式数据块
    const handleStreamChunk = (chunk: StreamChunk, messageId: string) => {
        switch (chunk.type) {
            case 'start':
                // 开始流式输出
                setIsTyping(true);
                break;

            case 'content':
                // 更新流式消息内容
                setMessages(prev => prev.map(msg => 
                    msg.id === messageId 
                        ? { ...msg, content: chunk.accumulated_content || chunk.content || '' }
                        : msg
                ));
                break;

            case 'complete':
                // 流式输出完成
                setMessages(prev => prev.map(msg => 
                    msg.id === messageId 
                        ? { 
                            ...msg, 
                            content: chunk.accumulated_content || chunk.content || '',
                            id: messageId.replace('_streaming', '_final') // 标记为最终消息
                        }
                        : msg
                ));
                setIsTyping(false);
                break;

            case 'error':
                // 处理错误
                setMessages(prev => prev.map(msg => 
                    msg.id === messageId 
                        ? { 
                            ...msg, 
                            content: `❌ 政策咨询出现错误：${chunk.error}`,
                            id: messageId.replace('_streaming', '_error')
                        }
                        : msg
                ));
                setIsTyping(false);
                break;

            default:
                console.log('未处理的chunk类型:', chunk.type);
                break;
        }
    };

    // 发送消息处理
    const handleSendMessage = async (message?: string) => {
        const messageToSend = message || inputMessage.trim();
        if (!messageToSend) return;

        // 添加用户消息
        const userMessage: Message = {
            id: `${Date.now()}_user`,
            type: 'user',
            content: messageToSend,
            timestamp: new Date()
        };
        setMessages(prev => [...prev, userMessage]);
        setInputMessage('');
        setIsTyping(true);

        try {
            // 检查服务可用性
            const isAvailable = await policyConsultationService.isServiceAvailable();
            if (!isAvailable) {
                throw new Error('政策咨询服务暂时不可用');
            }

            // 创建流式消息
            const streamingMessageId = `${Date.now()}_ai_streaming`;
            let streamingMessage: Message = {
                id: streamingMessageId,
                type: 'ai',
                content: '',
                timestamp: new Date()
            };

            // 添加空的流式消息
            setMessages(prev => [...prev, streamingMessage]);

            // 调用RAG服务进行流式政策咨询
            await policyConsultationService.consultPolicyStream(
                {
                    query: messageToSend,
                    policyType: policyType
                },
                (chunk: StreamChunk) => {
                    handleStreamChunk(chunk, streamingMessageId);
                }
            );
        } catch (error) {
            console.error('政策咨询失败:', error);
            
            // 添加错误消息
            const errorMessage: Message = {
                id: `${Date.now()}_error`,
                type: 'ai',
                content: `抱歉，政策咨询服务暂时不可用。请稍后重试。\n\n错误信息：${error}`,
                timestamp: new Date()
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsTyping(false);
        }
    };



    // 快捷建议点击处理
    const handleQuickSuggestionClick = (suggestion: string) => {
        handleSendMessage(suggestion);
    };

    // 键盘事件处理
    const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };

    return (
        <div className="w-full h-full bg-white flex flex-col">
            {/* 对话头部 */}
            <div className="flex-shrink-0 px-3 py-1.5 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-purple-50">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <div className="w-6 h-6 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
                            <FileText className="w-3 h-3 text-white" />
                        </div>
                        <div>
                            <h3 className="font-medium text-gray-900 text-sm">{policyTitle}咨询</h3>
                            <p className="text-xs text-gray-500">专业政策解读 · 精准匹配</p>
                        </div>
                    </div>
                </div>
            </div>

            {/* 消息列表区域 */}
            <div className="flex-1 min-h-0 overflow-y-auto">
                <div className="p-3 space-y-3">
                    {/* 政策信息卡片 */}
                    <div className="mx-0 mb-3 p-3 bg-gradient-to-r from-blue-50 to-green-50 rounded-lg border border-blue-200">
                        <div className="flex items-center gap-2 mb-2">
                            <Info className="w-4 h-4 text-blue-600" />
                            <span className="text-sm font-medium text-gray-700">政策范围</span>
                        </div>
                        <p className="text-xs text-gray-600 mb-2">{policyDescription}</p>
                        <div className="flex flex-wrap gap-1">
                            {examples.slice(0, 2).map((example, index) => (
                                <span key={index} className="text-xs bg-white px-2 py-1 rounded-full text-gray-600 border">
                                    {example}
                                </span>
                            ))}
                        </div>
                    </div>

                    {/* 消息列表 */}
                    {messages.map((message) => (
                        <div key={message.id}>
                            <div className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}>
                                <div className={`max-w-[85%] rounded-xl px-3 py-2 ${
                                    message.type === 'user'
                                        ? 'bg-blue-600 text-white'
                                        : message.type === 'system'
                                            ? 'bg-gray-100 text-gray-700 text-sm'
                                            : 'bg-white border border-gray-200 text-gray-800 shadow-sm'
                                }`}>
                                    {/* 支持流式文本显示 */}
                                    {message.id.includes('streaming') || message.id.includes('final') ? (
                                        <StreamingText
                                            content={message.content}
                                            isStreaming={message.id.includes('streaming')}
                                            className="text-sm leading-normal"
                                        />
                                    ) : (
                                        <p className="text-sm leading-normal whitespace-pre-wrap">{message.content}</p>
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
                                    <span className="text-sm text-gray-500">政策助手正在查询...</span>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
                <div ref={messagesEndRef} />
            </div>
            {/* 快捷建议（仅在开始时显示） */}
            {messages.length <= 1 && (
                <div className="flex-shrink-0 px-3 py-2 border-t border-gray-100">
                    <p className="text-xs text-gray-500 mb-2">常见咨询：</p>
                    <div className="flex flex-wrap gap-1.5">
                        {examples.map((example, index) => (
                            <button
                                key={`example_${index}`}
                                onClick={() => handleQuickSuggestionClick(example)}
                                className="px-2.5 py-1 text-xs bg-gradient-to-r from-blue-50 to-purple-50 hover:from-blue-100 hover:to-purple-100 text-gray-700 rounded-full border border-blue-200 transition-colors"
                            >
                                {example}
                            </button>
                        ))}
                    </div>
                </div>
            )}

            {/* 输入区域 */}
            <div className="flex-shrink-0 px-3 py-2 border-t border-gray-200">
                <div className="flex items-end gap-2">
                    <div className="flex-1 relative">
                        <textarea
                            value={inputMessage}
                            onChange={(e) => setInputMessage(e.target.value)}
                            onKeyDown={handleKeyDown}
                            placeholder={`请描述您关于${policyTitle}的具体问题...`}
                            className="w-full px-3 py-2 pr-10 border border-gray-300 rounded-xl resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                            rows={1}
                            style={{ minHeight: '40px', maxHeight: '100px' }}
                            disabled={isTyping}
                        />
                        <div className="absolute right-2 bottom-2 flex items-center gap-1">
                            <button
                                className="p-1 text-gray-400 hover:text-gray-600 transition-colors"
                                title="附件"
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
        </div>
    );
};

export default PolicyChatInterface;