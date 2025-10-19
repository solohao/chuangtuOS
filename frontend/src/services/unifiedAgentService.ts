interface StreamEvent {
  type: 'start' | 'progress' | 'tool_complete' | 'scoring_complete' | 'complete' | 'clarification' | 'error';
  message?: string;
  tool_name?: string;
  total_score?: number;
  grade?: string;
  content?: string;
  clarification_questions?: any[];
  error?: string;
  stage?: string;
  node?: string;
  state?: any;
  timestamp?: string;
  scoring?: {
    total_score: number;
    grade: string;
    risk_level: string;
    success_probability: number;
    dimension_scores: Record<string, any>;
  };
  next_steps?: string[];
}

interface UnifiedAnalysisResult {
  success: boolean;
  type: string;
  content: string;
  scoring?: {
    total_score: number;
    grade: string;
    risk_level: string;
    success_probability: number;
    dimension_scores: Record<string, any>;
  };
  next_steps?: string[];
  tool_results?: any;
  conversation_stage?: string;
}

class UnifiedAgentService {
  private baseUrl = '/api/unified-agent';
  
  async analyzeProject(projectData: {
    description: string;
    context: any;
  }): Promise<UnifiedAnalysisResult> {
    
    const response = await fetch(`${this.baseUrl}/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_input: projectData.description,
        context: projectData.context
      })
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  }
  
  async analyzeProjectStream(
    projectData: { description: string; context: any },
    onProgress: (event: StreamEvent) => void
  ): Promise<void> {
    
    // 模拟流式分析过程
    await this.simulateAnalysisStream(projectData, onProgress);
  }
  
  private async simulateAnalysisStream(
    projectData: { description: string; context: any },
    onProgress: (event: StreamEvent) => void
  ): Promise<void> {
    
    // 开始分析
    onProgress({
      type: 'start',
      message: '正在分析您的项目...',
      stage: 'initializing'
    });
    
    await this.delay(1000);
    
    // 进度更新
    onProgress({
      type: 'progress',
      message: '正在理解您的需求...',
      stage: 'intent_analysis'
    });
    
    await this.delay(1500);
    
    onProgress({
      type: 'progress',
      message: '正在执行需求分析...',
      stage: 'requirement_analysis'
    });
    
    await this.delay(2000);
    
    // 工具完成
    onProgress({
      type: 'tool_complete',
      tool_name: '需求分析',
      message: '需求分析完成'
    });
    
    await this.delay(1000);
    
    onProgress({
      type: 'progress',
      message: '正在进行SWOT分析...',
      stage: 'swot_analysis'
    });
    
    await this.delay(2000);
    
    onProgress({
      type: 'tool_complete',
      tool_name: 'SWOT分析',
      message: 'SWOT分析完成'
    });
    
    await this.delay(1000);
    
    onProgress({
      type: 'progress',
      message: '正在分析商业模式...',
      stage: 'business_canvas'
    });
    
    await this.delay(2000);
    
    onProgress({
      type: 'tool_complete',
      tool_name: '商业模式分析',
      message: '商业模式分析完成'
    });
    
    await this.delay(1000);
    
    onProgress({
      type: 'progress',
      message: '正在计算综合评分...',
      stage: 'scoring'
    });
    
    await this.delay(1500);
    
    // 评分完成
    onProgress({
      type: 'scoring_complete',
      total_score: 78,
      grade: 'B',
      message: '评分计算完成'
    });
    
    await this.delay(1000);
    
    // 分析完成
    onProgress({
      type: 'complete',
      content: `✨ 分析完成！基于您的${projectData.description.includes('AI') ? 'AI' : ''}项目，我为您生成了详细的分析报告。

📊 **项目亮点：**
• 目标市场明确，用户需求强烈
• ${projectData.description.includes('AI') ? 'AI技术应用场景合适' : '技术方案可行性较高'}
• 商业模式相对清晰

⚠️ **需要关注：**
• 竞争环境较为激烈
• 团队经验需要加强
• 资金需求量较大

💡 **建议优先改进团队建设和技术方案细化**`,
      scoring: {
        total_score: 78,
        grade: 'B',
        risk_level: '中等',
        success_probability: 72,
        dimension_scores: {
          market_potential: { score: 85, weight: 0.25, description: '市场潜力' },
          technical_feasibility: { score: 72, weight: 0.20, description: '技术可行性' },
          business_viability: { score: 75, weight: 0.20, description: '商业可行性' },
          team_capability: { score: 68, weight: 0.15, description: '团队能力' },
          competitive_advantage: { score: 70, weight: 0.10, description: '竞争优势' },
          resource_accessibility: { score: 80, weight: 0.10, description: '资源可获得性' }
        }
      },
      next_steps: [
        '加强团队建设，招募有经验的技术和市场人员',
        '完善商业计划，细化收入模式和成本结构',
        '进行市场验证，开展用户调研和MVP测试'
      ]
    });
  }
  
  private delay(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
  
  // 检查是否需要澄清
  async checkClarification(query: string): Promise<{
    needsClarification: boolean;
    questions?: string[];
  }> {
    // 简单的规则检查
    const shortQuery = query.trim().length < 20;
    const vague = /^(我想|想做|做个|创业)/.test(query.trim());
    
    if (shortQuery || vague) {
      return {
        needsClarification: true,
        questions: [
          '您的项目主要解决什么问题？',
          '您的目标用户群体是谁？',
          '您计划如何盈利？',
          '您的团队规模和背景如何？'
        ]
      };
    }
    
    return { needsClarification: false };
  }
}

export const unifiedAgentService = new UnifiedAgentService();
export type { StreamEvent, UnifiedAnalysisResult };