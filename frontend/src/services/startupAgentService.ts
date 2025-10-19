/**
 * 创业智能体服务
 * 连接前端AI Assistant和后端需求分析智能体
 */

// 流式数据块类型
export type StreamChunk = {
  type: 'error' | 'progress' | 'result' | 'start' | 'content' | 'stream' | 'stream_complete' | 
        'complete' | 'collaboration_start' | 'collaboration_complete' | 
        'guidance_start' | 'guidance_stream' | 'guidance_complete' | 
        'scoring_start' | 'scoring_stream' | 'scoring_complete' |
        'report_start' | 'report_stream' | 'report_complete' | 'report_progress' |
        'suggestions_start' | 'suggestions_stream' | 'suggestions_complete' | 'suggestions_progress' |
        'ping';
  message?: string;
  error?: string;
  warning?: string;
  content?: string;
  final_content?: string;
  data?: any; // 结构化报告数据或建议数据
  progress?: number;
  session_id?: string;
  timestamp?: string;
  [key: string]: any;
};

export interface RequirementAnalysisRequest {
  query: string;
  project_description?: string;
  analysis_type?: string;
  project_type?: string;
  location?: string;
  project_stage?: string;
  industry?: string;
  project_info?: string;
  business_idea?: string;
  session_id?: string; // Added for V2 scoring
}

export interface RequirementAnalysisResult {
  success: boolean;
  data?: any;
  message?: string;
  error?: string;
}

class StartupAgentService {
  private baseUrl = '/api/startup-agents';

  /**
   * 创业引导分析 - 流式版本（使用V2智能体）
   */
  async analyzeEntrepreneurshipGuidanceStream(
    request: RequirementAnalysisRequest,
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      // 调用创业引导智能体V2的流式API
      const response = await fetch('/api/v2/guidance/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream',
        },
        body: JSON.stringify({
          query: request.query,
          project_type: request.project_type || 'startup_guidance',
          session_id: request.session_id || ''
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6).trim();
              
              if (data === '[DONE]') {
                // 发送最终完成事件
                onChunk({
                  type: 'complete',
                  message: '创业引导分析完成',
                  timestamp: new Date().toISOString()
                });
                return;
              }

              if (data) {
                try {
                  const chunk = JSON.parse(data);
                  // 直接传递后端的流式数据，保持真实的LLM输出
                  onChunk({
                    ...chunk,
                    timestamp: chunk.timestamp || new Date().toISOString()
                  });
                } catch (e) {
                  console.warn('解析SSE数据失败:', data, e);
                }
              }
            }
          }
        }
      } finally {
        reader.releaseLock();
      }
    } catch (error) {
      console.error('流式创业引导分析失败:', error);
      onChunk({
        type: 'error',
        error: error instanceof Error ? error.message : '未知错误',
        timestamp: new Date().toISOString()
      });
    }
  }

  /**
   * 需求分析 - 流式版本（保持向后兼容）
   */
  async analyzeRequirementStream(
    request: RequirementAnalysisRequest,
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      // 调用真实的后端流式API
      const response = await fetch(`${this.baseUrl}/requirement-analysis-stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream',
        },
        body: JSON.stringify({
          query: request.query,
          project_description: request.project_description || request.query,
          analysis_type: request.analysis_type || 'comprehensive'
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6).trim();
              
              if (data === '[DONE]') {
                // 发送最终完成事件
                onChunk({
                  type: 'complete',
                  message: '分析完成',
                  timestamp: new Date().toISOString()
                });
                return;
              }

              if (data) {
                try {
                  const chunk = JSON.parse(data);
                  // 直接传递后端的流式数据，保持真实的LLM输出
                  onChunk({
                    ...chunk,
                    timestamp: chunk.timestamp || new Date().toISOString()
                  });
                } catch (e) {
                  console.warn('解析SSE数据失败:', data, e);
                }
              }
            }
          }
        }
      } finally {
        reader.releaseLock();
      }
    } catch (error) {
      console.error('流式需求分析失败:', error);
      onChunk({
        type: 'error',
        error: error instanceof Error ? error.message : '未知错误',
        timestamp: new Date().toISOString()
      });
    }
  }

  /**
   * 创业引导分析 - 非流式版本（使用V2智能体）
   */
  async analyzeEntrepreneurshipGuidance(request: RequirementAnalysisRequest): Promise<RequirementAnalysisResult> {
    try {
      const response = await fetch('/api/v2/guidance/chat-simple', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: request.query,
          project_type: request.project_type || 'startup_guidance',
          session_id: request.session_id || ''
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('创业引导分析失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 需求分析 - 非流式版本（保持向后兼容）
   */
  async analyzeRequirement(request: RequirementAnalysisRequest): Promise<RequirementAnalysisResult> {
    try {
      const response = await fetch(`${this.baseUrl}/requirement-analysis`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('需求分析失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * SWOT分析 - 流式版本
   */
  async analyzeSWOTStream(
    request: RequirementAnalysisRequest,
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      const response = await fetch(`${this.baseUrl}/swot-analysis-stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream',
        },
        body: JSON.stringify(request)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6);
              
              if (data === '[DONE]') {
                return;
              }

              try {
                const chunk = JSON.parse(data);
                onChunk({
                  ...chunk,
                  timestamp: new Date().toISOString()
                });
              } catch (e) {
                console.warn('解析SSE数据失败:', data);
              }
            }
          }
        }
      } finally {
        reader.releaseLock();
      }
    } catch (error) {
      console.error('流式SWOT分析失败:', error);
      onChunk({
        type: 'error',
        error: error instanceof Error ? error.message : '未知错误',
        timestamp: new Date().toISOString()
      });
    }
  }

  /**
   * 商业模式画布分析 - 流式版本
   */
  async analyzeBusinessCanvasStream(
    request: RequirementAnalysisRequest,
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      const response = await fetch(`${this.baseUrl}/business-canvas-stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream',
        },
        body: JSON.stringify(request)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6);
              
              if (data === '[DONE]') {
                return;
              }

              try {
                const chunk = JSON.parse(data);
                onChunk({
                  ...chunk,
                  timestamp: new Date().toISOString()
                });
              } catch (e) {
                console.warn('解析SSE数据失败:', data);
              }
            }
          }
        }
      } finally {
        reader.releaseLock();
      }
    } catch (error) {
      console.error('流式商业模式画布分析失败:', error);
      onChunk({
        type: 'error',
        error: error instanceof Error ? error.message : '未知错误',
        timestamp: new Date().toISOString()
      });
    }
  }

  /**
   * 健康检查
   */
  async healthCheck(): Promise<{ status: string; service: string }> {
    try {
      const response = await fetch(`${this.baseUrl}/health`);
      return await response.json();
    } catch (error) {
      console.error('健康检查失败:', error);
      return { status: 'error', service: 'startup-agents' };
    }
  }

  /**
   * 评分分析 - 流式版本
   */
  async analyzeScoringStream(
    request: RequirementAnalysisRequest,
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      const response = await fetch(`${this.baseUrl}/scoring-stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream',
        },
        body: JSON.stringify({
          user_query: request.query,
          project_info: {
            description: request.project_description || request.query,
            type: request.project_type || '',
            stage: request.project_stage || 'idea',
            industry: request.industry || '',
            location: request.location || ''
          }
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6).trim();
              
              if (data === '[DONE]') {
                onChunk({
                  type: 'complete',
                  message: '评分分析完成',
                  timestamp: new Date().toISOString()
                });
                return;
              }

              if (data) {
                try {
                  const chunk = JSON.parse(data);
                  onChunk({
                    ...chunk,
                    timestamp: chunk.timestamp || new Date().toISOString()
                  });
                } catch (e) {
                  console.warn('解析SSE数据失败:', data, e);
                }
              }
            }
          }
        }
      } finally {
        reader.releaseLock();
      }
    } catch (error) {
      console.error('流式评分分析失败:', error);
      onChunk({
        type: 'error',
        error: error instanceof Error ? error.message : '未知错误',
        timestamp: new Date().toISOString()
      });
    }
  }

  /**
   * 评分分析 - 非流式版本
   */
  async analyzeScoring(request: RequirementAnalysisRequest): Promise<RequirementAnalysisResult> {
    try {
      const response = await fetch(`${this.baseUrl}/scoring`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_query: request.query,
          project_info: {
            description: request.project_description || request.query,
            type: request.project_type || '',
            stage: request.project_stage || 'idea',
            industry: request.industry || '',
            location: request.location || ''
          }
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('评分分析失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 测试LLM服务
   */
  async testLLM(): Promise<any> {
    try {
      const response = await fetch(`${this.baseUrl}/test-llm`);
      return await response.json();
    } catch (error) {
      console.error('LLM测试失败:', error);
      return { status: 'error', message: error instanceof Error ? error.message : '未知错误' };
    }
  }

  // ==================== 双智能体协作接口 ====================

  /**
   * 双智能体协作分析 - 流式版本
   */
  async analyzeDualAgentCollaborationStream(
    request: RequirementAnalysisRequest & {
      collaboration_mode?: 'dual_agent' | 'guidance_only' | 'scoring_only';
      session_id?: string;
      user_id?: string;
    },
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      const response = await fetch('/api/dual-agent/collaboration/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: request.query,
          project_description: request.project_description || '',
          project_type: request.project_type || '',
          collaboration_mode: request.collaboration_mode || 'dual_agent',
          session_id: request.session_id,
          user_id: request.user_id,
          streaming: true
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              try {
                const jsonStr = line.slice(6);
                if (jsonStr.trim()) {
                  const chunk = JSON.parse(jsonStr) as StreamChunk;
                  onChunk(chunk);
                }
              } catch (parseError) {
                console.warn('解析SSE数据失败:', parseError, 'Line:', line);
              }
            }
          }
        }
      } finally {
        reader.releaseLock();
      }
    } catch (error) {
      console.error('双智能体协作流式分析失败:', error);
      onChunk({
        type: 'error',
        error: error instanceof Error ? error.message : '未知错误'
      });
    }
  }

  /**
   * 双智能体协作分析 - 非流式版本
   */
  async analyzeDualAgentCollaboration(
    request: RequirementAnalysisRequest & {
      collaboration_mode?: 'dual_agent' | 'guidance_only' | 'scoring_only';
      session_id?: string;
      user_id?: string;
    }
  ): Promise<RequirementAnalysisResult> {
    try {
      const response = await fetch('/api/dual-agent/collaboration', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: request.query,
          project_description: request.project_description || '',
          project_type: request.project_type || '',
          collaboration_mode: request.collaboration_mode || 'dual_agent',
          session_id: request.session_id,
          user_id: request.user_id,
          streaming: false
        }),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || `HTTP error! status: ${response.status}`);
      }

      return {
        success: result.success,
        data: {
          session_id: result.session_id,
          request_id: result.request_id,
          collaboration_mode: result.collaboration_mode,
          guidance_result: result.guidance_result,
          scoring_result: result.scoring_result,
          collaboration_summary: result.collaboration_summary
        },
        message: '双智能体协作分析完成'
      };
    } catch (error) {
      console.error('双智能体协作分析失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 获取协作状态
   */
  async getCollaborationStatus(sessionId: string): Promise<any> {
    try {
      const response = await fetch(`/api/dual-agent/collaboration/status/${sessionId}`);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('获取协作状态失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 获取协作历史
   */
  async getCollaborationHistory(sessionId: string): Promise<any> {
    try {
      const response = await fetch(`/api/dual-agent/collaboration/history/${sessionId}`);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('获取协作历史失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 清除协作会话
   */
  async clearCollaborationSession(sessionId: string): Promise<any> {
    try {
      const response = await fetch(`/api/dual-agent/collaboration/${sessionId}`, {
        method: 'DELETE'
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('清除协作会话失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 获取会话的实时假设状态
   */
  async getHypothesesState(sessionId: string): Promise<{
    success: boolean;
    data?: any;
    error?: string;
  }> {
    try {
      const response = await fetch(`/api/hypotheses/state/${sessionId}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      return result;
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
    existingHypotheses?: any
  ): Promise<{
    success: boolean;
    data?: any;
    error?: string;
  }> {
    try {
      const response = await fetch('/api/hypotheses/process', {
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

      const result = await response.json();
      return result;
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
    data?: any;
    error?: string;
  }> {
    try {
      const response = await fetch(`/api/hypotheses/history/${sessionId}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      return result;
    } catch (error) {
      console.error('获取假设历史失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  // ==================== 创业引导智能体V2接口 ====================

  /**
   * 创业引导智能体V2 - 流式版本
   */
  // 此函数已在前面定义，删除重复实现
  
  /**
   * 创业引导智能体V2 - 非流式版本
   */
  // 此函数已在前面定义，删除重复实现
  
  // ==================== 评分智能体V2接口 ====================
  
  /**
   * 评分智能体V2 - 流式版本
   */
  async analyzeScoringV2Stream(
    request: RequirementAnalysisRequest,
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      // 调用评分智能体V2的流式API
      const response = await fetch('/api/v2/scoring/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream',
        },
        body: JSON.stringify({
          query: request.query,
          session_id: request.session_id,
          project_type: request.project_type || 'startup_scoring'
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6).trim();
              
              if (data === '[DONE]') {
                // 发送最终完成事件
                onChunk({
                  type: 'complete',
                  message: '评分分析完成',
                  timestamp: new Date().toISOString()
                });
                return;
              }

              if (data) {
                try {
                  const chunk = JSON.parse(data);
                  // 直接传递后端的流式数据，保持真实的LLM输出
                  onChunk({
                    ...chunk,
                    timestamp: chunk.timestamp || new Date().toISOString()
                  });
                } catch (e) {
                  console.warn('解析SSE数据失败:', data, e);
                }
              }
            }
          }
        }
      } finally {
        reader.releaseLock();
      }
    } catch (error) {
      console.error('流式评分分析失败:', error);
      onChunk({
        type: 'error',
        error: error instanceof Error ? error.message : '未知错误',
        timestamp: new Date().toISOString()
      });
    }
  }

  /**
   * 评分智能体V2 - 非流式版本
   */
  async analyzeScoringV2(request: RequirementAnalysisRequest): Promise<RequirementAnalysisResult> {
    try {
      const response = await fetch('/api/v2/scoring/chat-simple', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: request.query,
          session_id: request.session_id,
          project_type: request.project_type || 'startup_scoring'
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('评分分析失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }
  
  /**
   * 评分报告生成 - 流式版本
   */
  async generateScoringReportStream(
    sessionId: string,
    reportFormat: string = 'html',
    onChunk: (chunk: StreamChunk) => void
  ): Promise<void> {
    try {
      const response = await fetch(`/api/v2/scoring/report`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          report_format: reportFormat
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // 设置连接超时检测
      let lastEventTime = Date.now();
      const timeoutCheck = setInterval(() => {
        const currentTime = Date.now();
        // 如果超过30秒没有收到事件，认为连接已断开
        if (currentTime - lastEventTime > 30000) {
          console.error('报告生成流式连接超时');
          clearInterval(timeoutCheck);
          onChunk({
            type: 'error',
            error: '连接超时，请重试',
            session_id: sessionId
          });
        }
      }, 5000);

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            console.log('流式读取完成');
            break;
          }

          // 更新最后事件时间
          lastEventTime = Date.now();
          
          // 解码并添加到缓冲区
          buffer += decoder.decode(value, { stream: true });
          
          // 处理缓冲区中的所有完整事件
          const lines = buffer.split('\n\n');
          buffer = lines.pop() || ''; // 保留最后一个可能不完整的事件
          
          for (const line of lines) {
            if (!line.trim()) continue;
            
            if (line.includes('data: [DONE]')) {
              console.log('收到DONE信号');
              continue;
            }
            
            try {
              const dataMatch = line.match(/^data: (.+)$/m);
              if (!dataMatch) continue;
              
              const data = JSON.parse(dataMatch[1]);
              
              // 处理心跳信号
              if (data.type === 'ping') {
                console.log('收到心跳信号');
                continue;
              }
              
              // 处理正常数据
              onChunk(data);
            } catch (parseError) {
              console.error('解析事件数据失败:', line, parseError);
            }
          }
        }
      } catch (streamError) {
        console.error('流式读取错误:', streamError);
        onChunk({
          type: 'error',
          error: `流式读取错误: ${streamError instanceof Error ? streamError.message : String(streamError)}`,
          session_id: sessionId
        });
      } finally {
        clearInterval(timeoutCheck);
        try {
          reader.releaseLock();
        } catch (e) {
          console.warn('释放读取器锁失败:', e);
        }
      }
    } catch (error) {
      console.error('评分报告生成流式请求失败:', error);
      onChunk({
        type: 'error',
        error: `请求失败: ${error instanceof Error ? error.message : String(error)}`,
        session_id: sessionId
      });
    }
  }

  /**
   * 检查评分报告准备状态
   */
  async checkScoringReportReadiness(sessionId: string): Promise<any> {
    try {
      const response = await fetch(`/api/v2/scoring/report/check/${sessionId}`);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      return await response.json();
    } catch (error) {
      console.error('检查评分报告准备状态失败:', error);
      return {
        success: false,
        ready: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }

  /**
   * 生成改进建议 - 流式版本
   */
  async generateImprovementSuggestions(
    sessionId: string,
    onChunk: (chunk: StreamChunk) => void,
    conversationHistory: any[] = []
  ): Promise<void> {
    try {
      console.log('开始生成改进建议，会话ID:', sessionId);
      
      const response = await fetch('/api/v2/guidance/suggestions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream',
        },
        body: JSON.stringify({
          session_id: sessionId,
          conversation_history: conversationHistory
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      // 设置超时检查
      const timeoutCheck = setTimeout(() => {
        console.warn('改进建议生成超时，可能存在网络问题');
        onChunk({
          type: 'error',
          error: '请求超时，请检查网络连接',
          session_id: sessionId
        });
      }, 120000); // 2分钟超时

      try {
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
          const { done, value } = await reader.read();
          
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          
          // 保留最后一行，可能是不完整的
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const dataStr = line.slice(6).trim();
              
              if (dataStr === '[DONE]') {
                console.log('改进建议生成完成');
                break;
              }

              try {
                const data = JSON.parse(dataStr);
                console.log('收到改进建议流式数据:', data);
                
                // 处理心跳包
                if (data.type === 'ping') {
                  continue;
                }
                
                // 处理正常数据
                onChunk(data);
              } catch (parseError) {
                console.error('解析建议事件数据失败:', line, parseError);
              }
            }
          }
        }
      } catch (streamError) {
        console.error('建议流式读取错误:', streamError);
        onChunk({
          type: 'error',
          error: `流式读取错误: ${streamError instanceof Error ? streamError.message : String(streamError)}`,
          session_id: sessionId
        });
      } finally {
        clearTimeout(timeoutCheck);
        try {
          reader.releaseLock();
        } catch (e) {
          console.warn('释放读取器锁失败:', e);
        }
      }
    } catch (error) {
      console.error('改进建议生成流式请求失败:', error);
      onChunk({
        type: 'error',
        error: `请求失败: ${error instanceof Error ? error.message : String(error)}`,
        session_id: sessionId
      });
    }
  }

  /**
   * 生成改进建议 - 非流式版本（用于测试）
   */
  async generateImprovementSuggestionsSimple(sessionId: string, conversationHistory: any[] = []): Promise<any> {
    try {
      const response = await fetch('/api/v2/guidance/suggestions-simple', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          conversation_history: conversationHistory
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('简单改进建议生成失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '未知错误'
      };
    }
  }
}

export const startupAgentService = new StartupAgentService();