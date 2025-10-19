/**
 * 创业改进建议数据结构
 * 用于前端模板渲染的标准化数据格式
 */

export interface SuggestionItem {
  id: string;
  title: string;
  description: string;
  category: string;
  priority: 'high' | 'medium' | 'low';
  impact: 'high' | 'medium' | 'low';
  effort: 'high' | 'medium' | 'low';
  timeline: string;
  actionItems: string[];
  expectedOutcome: string;
  successMetrics: string[];
  resources: {
    tools?: string[];
    links?: string[];
    contacts?: string[];
  };
}

export interface Milestone {
  id: string;
  title: string;
  description: string;
  targetDate: string;
  status: 'pending' | 'in_progress' | 'completed';
  dependencies: string[];
  deliverables: string[];
}

export interface ProjectStageAnalysis {
  currentStage: 'ideation' | 'validation' | 'development' | 'launch' | 'growth';
  stageProgress: number; // 0-100
  completedTasks: string[];
  upcomingTasks: string[];
  blockers: string[];
}

export interface SuggestionsData {
  /** 项目基本信息分析 */
  projectAnalysis: {
    stage: ProjectStageAnalysis;
    strengths: string[];
    weaknesses: string[];
    opportunities: string[];
    threats: string[];
    mainChallenges: string[];
    currentFocus: string;
  };

  /** 分类建议 */
  suggestions: {
    immediate: SuggestionItem[];     // 立即行动 (1-2周)
    shortTerm: SuggestionItem[];    // 短期计划 (1-3个月)
    longTerm: SuggestionItem[];     // 长期规划 (3-12个月)
  };

  /** 发展路线图 */
  roadmap: {
    currentPhase: string;
    nextPhase: string;
    milestones: Milestone[];
    criticalPath: string[];
    estimatedTimeline: string;
  };

  /** 资源推荐 */
  resources: {
    tools: Array<{
      name: string;
      category: string;
      description: string;
      url?: string;
      cost: 'free' | 'paid' | 'freemium';
    }>;
    learning: Array<{
      title: string;
      type: 'course' | 'book' | 'article' | 'video';
      description: string;
      url?: string;
      difficulty: 'beginner' | 'intermediate' | 'advanced';
    }>;
    networking: Array<{
      type: string;
      description: string;
      suggestions: string[];
    }>;
  };

  /** 风险预警 */
  risks: {
    high: Array<{
      title: string;
      description: string;
      probability: number; // 0-100
      impact: number; // 0-100
      mitigation: string[];
    }>;
    medium: Array<{
      title: string;
      description: string;
      probability: number;
      impact: number;
      mitigation: string[];
    }>;
    low: Array<{
      title: string;
      description: string;
      probability: number;
      impact: number;
      mitigation: string[];
    }>;
  };

  /** 成功指标 */
  successMetrics: {
    shortTerm: Array<{
      metric: string;
      target: string;
      timeframe: string;
      measurement: string;
    }>;
    longTerm: Array<{
      metric: string;
      target: string;
      timeframe: string;
      measurement: string;
    }>;
  };

  /** 元数据 */
  metadata: {
    generatedAt: string;
    version: string;
    sessionId: string;
    confidenceScore: number; // 建议可信度 0-100
    dataQuality: 'high' | 'medium' | 'low';
  };
}

/** 建议生成状态 */
export interface SuggestionsGenerationState {
  status: 'idle' | 'analyzing' | 'generating' | 'completed' | 'error';
  progress: number;
  message: string;
  data?: SuggestionsData;
  error?: string;
}

/** LLM输出的原始建议数据结构 */
export interface LLMSuggestionsOutput {
  success: boolean;
  data: SuggestionsData;
  rawAnalysis: string; // 保留原始分析文本用于调试
}
