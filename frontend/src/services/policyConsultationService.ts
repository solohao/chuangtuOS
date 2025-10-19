/**
 * 政策咨询服务 - 基于RAG的政策知识库查询
 */

import { ragService, RAGAnswerRequest } from './ragService';
import { PolicyType } from '../pages/Agent/components/PolicyChatInterface';

export interface PolicyConsultationRequest {
  query: string;
  policyType: PolicyType;
  sessionId?: string;
}

export interface PolicyConsultationResponse {
  answer: string;
  sources: Array<{
    content: string;
    score: number;
    title?: string;
    source?: string;
  }>;
  policyType: PolicyType;
  searchTime?: number;
}

export interface StreamChunk {
  type: 'start' | 'content' | 'complete' | 'error';
  content?: string;
  accumulated_content?: string;
  error?: string;
  metadata?: any;
}

class PolicyConsultationService {
  // 简化版本不再需要分类映射，因为所有政策文件都会被加载到context中
  private readonly categoryDescriptions: Record<PolicyType, string> = {
    funding: '资金政策和创业担保贷款',
    student: '大学生创业政策和扶持计划', 
    lifecycle: '企业全生命周期发展政策'
  };

  /**
   * 政策咨询 - 普通响应
   */
  async consultPolicy(request: PolicyConsultationRequest): Promise<PolicyConsultationResponse> {
    try {
      const categoryDescription = this.categoryDescriptions[request.policyType];
      
      // 构建更精确的查询，包含政策类型上下文
      const enhancedQuery = `关于${categoryDescription}的问题：${request.query}`;
      
      const ragRequest: RAGAnswerRequest = {
        query: enhancedQuery,
        max_tokens: 4000,
        temperature: 1.0,
        top_p: 0.95
      };

      const ragResponse = await ragService.generateAnswer(ragRequest);

      return {
        answer: ragResponse.answer,
        sources: ragResponse.sources.map(source => ({
          content: source.content,
          score: 1.0, // 简化版本不计算相似度分数
          title: source.title,
          source: '杭州市政策知识库'
        })),
        policyType: request.policyType,
        searchTime: ragResponse.search_time_ms
      };
    } catch (error) {
      console.error('政策咨询失败:', error);
      throw new Error(`政策咨询服务暂时不可用: ${error}`);
    }
  }

  /**
   * 政策咨询 - 流式响应
   */
  async consultPolicyStream(
    request: PolicyConsultationRequest,
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      // 发送开始信号
      onChunk({
        type: 'start',
        content: '正在基于政策知识库生成回答...',
        metadata: { policyType: request.policyType }
      });

      const categoryDescription = this.categoryDescriptions[request.policyType];
      
      // 构建更精确的查询，包含政策类型上下文
      const enhancedQuery = `关于${categoryDescription}的问题：${request.query}`;
      
      const ragRequest: RAGAnswerRequest = {
        query: enhancedQuery,
        max_tokens: 4000,
        temperature: 1.0,
        top_p: 0.95
      };

      let accumulatedContent = '';

      await ragService.generateAnswerStream(
        ragRequest,
        // onChunk callback
        (chunk: string) => {
          accumulatedContent += chunk;
          onChunk({
            type: 'content',
            content: chunk,
            accumulated_content: accumulatedContent
          });
        },
        // onComplete callback
        (fullAnswer: string) => {
          onChunk({
            type: 'complete',
            content: fullAnswer,
            accumulated_content: fullAnswer,
            metadata: { 
              policyType: request.policyType,
              query: request.query,
              service: 'MiniMax-M1政策咨询'
            }
          });
        },
        // onError callback
        (error: Error) => {
          onChunk({
            type: 'error',
            error: error.message
          });
        }
      );
    } catch (error) {
      console.error('政策咨询流式响应失败:', error);
      onChunk({
        type: 'error',
        error: `政策咨询服务暂时不可用: ${error}`
      });
    }
  }

  /**
   * 获取政策类型的欢迎消息
   */
  getWelcomeMessage(policyType: PolicyType): string {
    const welcomeMessages = {
      funding: '👋 您好！我是资金政策咨询助手。我可以为您详细介绍政府资助基金、天使投资对接、银行贷款政策等资金支持相关政策。请告诉我您的具体需求！',
      student: '👋 您好！我是大学生创业政策咨询助手。我可以为您介绍创业扶持计划、学生贷款优惠、导师配对服务等大学生专项创业政策。有什么问题尽管问我！',
      lifecycle: '👋 您好！我是企业全生命周期政策咨询助手。我可以为您介绍初创期政策、成长期支持、成熟期激励等不同发展阶段的政策支持。请描述您企业的现状！'
    };

    return welcomeMessages[policyType];
  }

  /**
   * 获取政策类型的快捷建议
   */
  getQuickSuggestions(policyType: PolicyType): string[] {
    const suggestions = {
      funding: [
        '创业担保贷款的申请条件是什么？',
        '创业担保贷款额度与贴息标准有哪些？',
        '“专精特新贷”贴息如何申请？',
        '企业吸纳就业创业担保贷款需要满足哪些要求？',
        '人工智能项目贷款贴息支持有哪些？'
      ],
      student: [
        '大学生创业有哪些扶持和补贴？',
        '大学生创业生活补贴与租房补贴怎么申请？',
        '大学生创业担保贷款政策是什么？',
        '入围大学生创业大赛可以申请哪些资助？',
        '大学生创业园区入驻有什么支持？'
      ],
      lifecycle: [
        '初创企业可享受哪些税收优惠？',
        '科技型中小企业（专精特新/小巨人）认定条件？',
        '高新技术企业认定条件有哪些？',
        '在孵企业毕业需要满足哪些条件？',
        '企业获得股权融资支持有哪些政策？'
      ]
    };

    return suggestions[policyType];
  }

  /**
   * 分析查询意图（简化版本）
   */
  async analyzeQueryIntent(query: string): Promise<any> {
    try {
      // 简化版本：基于关键词进行基础分类
      const fundingKeywords = ['贷款', '资金', '投资', '融资', '担保', '贴息'];
      const studentKeywords = ['大学生', '学生', '毕业', '校园', '青年'];
      const lifecycleKeywords = ['企业', '初创', '成长', '发展', '认定', '高新'];

      const queryLower = query.toLowerCase();
      
      let suggestedType: PolicyType = 'lifecycle'; // 默认
      
      if (fundingKeywords.some(keyword => queryLower.includes(keyword))) {
        suggestedType = 'funding';
      } else if (studentKeywords.some(keyword => queryLower.includes(keyword))) {
        suggestedType = 'student';
      }

      return {
        intent: 'policy_consultation',
        suggested_policy_type: suggestedType,
        confidence: 0.8,
        keywords_matched: true
      };
    } catch (error) {
      console.log('查询意图分析失败:', error);
      return null;
    }
  }

  /**
   * 检查服务可用性
   */
  async isServiceAvailable(): Promise<boolean> {
    try {
      return await ragService.healthCheck();
    } catch (error) {
      console.error('政策咨询服务不可用:', error);
      return false;
    }
  }
}

// 导出单例实例
export const policyConsultationService = new PolicyConsultationService();
export default policyConsultationService;