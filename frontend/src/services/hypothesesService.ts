/**
 * 四层假设状态服务
 * 处理与后端假设驱动系统的交互
 */

// 四层假设状态接口
interface HypothesisLayer {
  [key: string]: {
    score: number;
    keywords: string[];
    evidence: string[];
    confidence?: number;
  };
}

interface HypothesesState {
  需求假设: HypothesisLayer;
  市场假设: HypothesisLayer;
  商业假设: HypothesisLayer;
  执行假设: HypothesisLayer;
}

interface HypothesesResponse {
  success: boolean;
  data?: {
    updated_hypotheses: HypothesesState;
    extracted_keywords: string[];
    confidence_scores: {
      extraction_confidence: number;
      hypothesis_completeness: number;
      consistency_score: number;
    };
    processing_timestamp: string;
  };
  error?: string;
}

class HypothesesService {
  private baseUrl: string;

  constructor() {
    this.baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080';
  }

  /**
   * 获取会话的实时假设状态
   */
  async getHypothesesState(sessionId: string): Promise<HypothesesResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/hypotheses/state/${sessionId}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return {
        success: true,
        data: data
      };
    } catch (error) {
      console.error('获取假设状态失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 处理对话并更新假设状态
   */
  async processConversationForHypotheses(
    sessionId: string, 
    userInput: string,
    existingHypotheses?: HypothesesState
  ): Promise<HypothesesResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/hypotheses/process`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          user_input: userInput,
          existing_hypotheses: existingHypotheses || {}
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return {
        success: true,
        data: data
      };
    } catch (error) {
      console.error('处理对话假设失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 获取假设演进历史
   */
  async getHypothesesHistory(sessionId: string): Promise<{
    success: boolean;
    data?: Array<{
      timestamp: string;
      hypotheses: HypothesesState;
      trigger_message: string;
      confidence_scores: any;
    }>;
    error?: string;
  }> {
    try {
      const response = await fetch(`${this.baseUrl}/api/hypotheses/history/${sessionId}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return {
        success: true,
        data: data.history || []
      };
    } catch (error) {
      console.error('获取假设历史失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 重置会话的假设状态
   */
  async resetHypothesesState(sessionId: string): Promise<HypothesesResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/hypotheses/reset/${sessionId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return {
        success: true,
        data: data
      };
    } catch (error) {
      console.error('重置假设状态失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }
}

// 导出单例实例
export const hypothesesService = new HypothesesService();
export type { HypothesesState, HypothesisLayer, HypothesesResponse };