/**
 * 简化RAG服务 - 直接调用MiniMax-M1 API (魔搭平台)
 */

import { knowledgeLoaderService, type KnowledgeFile } from './knowledgeLoaderService';

export interface RAGAnswerRequest {
    query: string;
    category_filter?: string;
    max_tokens?: number;
    temperature?: number;
    top_p?: number;
}

export interface RAGAnswerResponse {
    query: string;
    answer: string;
    sources: Array<{
        content: string;
        title: string;
    }>;
    search_time_ms?: number;
}

export interface StreamChunk {
    type: 'start' | 'content' | 'complete' | 'error';
    content?: string;
    accumulated_content?: string;
    error?: string;
    metadata?: any;
}

// 政策知识库内容缓存
interface PolicyKnowledge {
    [key: string]: string;
}

let policyKnowledgeCache: PolicyKnowledge | null = null;

class RAGService {
    private modelScopeBaseUrl = 'https://api-inference.modelscope.cn/v1';
    private modelScopeToken: string;

    constructor() {
        // 使用已配置的MODELSCOPE_ACCESS_TOKEN（统一变量名）
        this.modelScopeToken = import.meta.env.MODELSCOPE_ACCESS_TOKEN || '';
        if (!this.modelScopeToken) {
            console.warn('⚠️ 未配置MODELSCOPE_ACCESS_TOKEN，RAG服务可能无法正常工作');
        }
    }

    /**
     * 加载政策知识库文件内容
     */
    private async loadPolicyKnowledge(): Promise<PolicyKnowledge> {
        if (policyKnowledgeCache) {
            return policyKnowledgeCache;
        }

        try {
            // 使用知识加载服务获取政策文件内容
            const knowledgeResponse = await knowledgeLoaderService.loadKnowledgeFiles();
            
            const knowledge: PolicyKnowledge = {};
            
            // 将加载的文件转换为知识库格式
            knowledgeResponse.files.forEach((file: KnowledgeFile) => {
                knowledge[file.title] = file.content;
            });

            policyKnowledgeCache = knowledge;
            
            console.log(`✅ 成功加载 ${knowledgeResponse.files.length} 个政策文件，总大小：${knowledgeResponse.totalSize} 字符`);
            
            return knowledge;
        } catch (error) {
            console.error('加载政策知识库失败:', error);
            
            // 返回默认内容
            const defaultKnowledge = {
                '杭州市企业全生命周期政策': '杭州市企业全生命周期政策相关内容...',
                '杭州市政策汇编': '杭州市政策汇编相关内容...',
                '资金类政策': '资金类政策相关内容...'
            };
            
            policyKnowledgeCache = defaultKnowledge;
            return defaultKnowledge;
        }
    }

    /**
     * 构建系统提示词
     */
    private buildSystemPrompt(knowledge: PolicyKnowledge): string {
        const contextText = Object.entries(knowledge)
            .map(([title, content]) => `## ${title}\n\n${content}`)
            .join('\n\n' + '='.repeat(80) + '\n\n');

        return `你是一个专业的创业政策咨询助手。基于提供的杭州市创业政策文件，为用户提供准确、详细的政策解读和建议。

请注意：
1. 只基于提供的政策文件内容回答
2. 如果问题超出政策文件范围，请明确说明
3. 提供具体的政策条款和申请流程
4. 答案要实用、可操作

以下是完整的杭州市创业政策文件：

${contextText}`;
    }

    /**
     * 调用MiniMax-M1 API生成答案 (使用OpenAI客户端格式)
     */
    private async callMiniMaxAPI(
        prompt: string, 
        systemPrompt: string,
        options: {
            max_tokens?: number;
            temperature?: number;
            top_p?: number;
            stream?: boolean;
        } = {}
    ): Promise<any> {
        const {
            max_tokens = 4000,
            temperature = 1.0,
            top_p = 0.95,
            stream = false
        } = options;

        // 按照你提供的示例代码格式构建请求
        const requestBody = {
            model: 'MiniMax/MiniMax-M1-80k', // ModelScope Model-Id
            messages: [
                {
                    role: 'system',
                    content: systemPrompt
                },
                {
                    role: 'user',
                    content: prompt
                }
            ],
            max_tokens,
            temperature,
            top_p,
            stream
        };

        const response = await fetch(`${this.modelScopeBaseUrl}/chat/completions`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${this.modelScopeToken}`, // ModelScope Token
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestBody),
        });

        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`MiniMax API调用失败: ${response.status} ${response.statusText} - ${errorText}`);
        }

        return response;
    }

    /**
     * 生成基于知识库的答案
     */
    async generateAnswer(request: RAGAnswerRequest): Promise<RAGAnswerResponse> {
        const startTime = Date.now();

        try {
            // 1. 加载政策知识库
            const knowledge = await this.loadPolicyKnowledge();

            // 2. 构建系统提示词
            const systemPrompt = this.buildSystemPrompt(knowledge);

            // 3. 构建用户查询
            const userPrompt = `用户问题：${request.query}\n\n请基于上述政策文件，提供详细的解答。`;

            // 4. 调用MiniMax-M1 API
            const response = await this.callMiniMaxAPI(userPrompt, systemPrompt, {
                max_tokens: request.max_tokens,
                temperature: request.temperature,
                top_p: request.top_p,
                stream: false
            });

            const result = await response.json();
            const answer = result.choices?.[0]?.message?.content || 'API调用失败，无法生成答案';

            // 5. 构建响应
            const sources = Object.entries(knowledge).map(([title, content]) => ({
                content: content.substring(0, 200) + '...',
                title
            }));

            return {
                query: request.query,
                answer,
                sources,
                search_time_ms: Date.now() - startTime
            };

        } catch (error) {
            console.error('RAG答案生成错误:', error);
            throw new Error(`政策咨询服务暂时不可用: ${error}`);
        }
    }

    /**
     * 流式生成答案 - 用于实时对话
     */
    async generateAnswerStream(
        request: RAGAnswerRequest,
        onChunk: (chunk: string) => void,
        onComplete: (fullAnswer: string) => void,
        onError: (error: Error) => void
    ): Promise<void> {
        try {
            // 1. 加载政策知识库
            const knowledge = await this.loadPolicyKnowledge();

            // 2. 构建系统提示词
            const systemPrompt = this.buildSystemPrompt(knowledge);

            // 3. 构建用户查询
            const userPrompt = `用户问题：${request.query}\n\n请基于上述政策文件，提供详细的解答。`;

            // 4. 调用MiniMax-M1 API（流式）
            const response = await this.callMiniMaxAPI(userPrompt, systemPrompt, {
                max_tokens: request.max_tokens,
                temperature: request.temperature,
                top_p: request.top_p,
                stream: true
            });

            // 5. 处理流式响应
            if (response.body) {
                const reader = response.body.getReader();
                const decoder = new TextDecoder();
                let buffer = '';
                let fullAnswer = '';

                try {
                    while (true) {
                        const { done, value } = await reader.read();

                        if (done) break;

                        buffer += decoder.decode(value, { stream: true });
                        const lines = buffer.split('\n');
                        buffer = lines.pop() || '';

                        for (const line of lines) {
                            if (line.startsWith('data: ')) {
                                const data = line.slice(6).trim();

                                if (data === '[DONE]') {
                                    onComplete(fullAnswer);
                                    return;
                                }

                                if (data) {
                                    try {
                                        const chunk = JSON.parse(data);
                                        const content = chunk.choices?.[0]?.delta?.content || '';

                                        if (content) {
                                            onChunk(content);
                                            fullAnswer += content;
                                        }
                                    } catch (parseError) {
                                        console.warn('解析流式数据失败:', data, parseError);
                                    }
                                }
                            }
                        }
                    }

                    onComplete(fullAnswer);
                } catch (streamError) {
                    onError(streamError as Error);
                }
            } else {
                // 如果不支持流式，回退到普通响应
                const result = await response.json();
                const answer = result.choices?.[0]?.message?.content || '';

                // 模拟流式输出
                this.simulateStreamOutput(answer, onChunk, onComplete);
            }
        } catch (error) {
            console.error('RAG流式答案生成错误:', error);
            onError(error as Error);
        }
    }

    /**
     * 模拟流式输出效果
     */
    private simulateStreamOutput(
        text: string,
        onChunk: (chunk: string) => void,
        onComplete: (fullAnswer: string) => void
    ): void {
        let index = 0;
        const chunkSize = 3; // 每次输出3个字符
        const delay = 30; // 30ms延迟

        const outputChunk = () => {
            if (index < text.length) {
                const chunk = text.slice(index, index + chunkSize);
                onChunk(chunk);
                index += chunkSize;
                setTimeout(outputChunk, delay);
            } else {
                onComplete(text);
            }
        };

        setTimeout(outputChunk, 100); // 初始延迟
    }

    /**
     * 获取服务状态
     */
    async getStatus(): Promise<any> {
        try {
            const knowledge = await this.loadPolicyKnowledge();
            return {
                service: '简化RAG服务',
                mode: 'MiniMax-M1直接调用',
                knowledge_files: Object.keys(knowledge),
                knowledge_count: Object.keys(knowledge).length,
                model: 'MiniMax/MiniMax-M1-80k',
                ready: !!this.modelScopeToken
            };
        } catch (error) {
            console.error('获取RAG状态错误:', error);
            return {
                service: '简化RAG服务',
                ready: false,
                error: error.message
            };
        }
    }

    /**
     * 健康检查
     */
    async healthCheck(): Promise<boolean> {
        try {
            // 检查Token配置
            if (!this.modelScopeToken) {
                return false;
            }

            // 尝试加载知识库
            await this.loadPolicyKnowledge();
            return true;
        } catch (error) {
            console.error('RAG健康检查失败:', error);
            return false;
        }
    }
}

// 导出单例实例
export const ragService = new RAGService();
export default ragService;