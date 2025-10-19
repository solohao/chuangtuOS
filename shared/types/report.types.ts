/**
 * 创业项目评分报告数据结构
 * 用于前端模板渲染的标准化数据格式
 */

export interface ReportData {
  /** 项目基本信息 */
  projectInfo: {
    name: string;
    description: string;
    industry: string;
    stage: string;
  };

  /** 四层假设评分数据 */
  scores: {
    demand: number;      // 需求假设评分 (0-10)
    market: number;      // 市场假设评分 (0-10)
    business: number;    // 商业假设评分 (0-10)
    execution: number;   // 执行假设评分 (0-10)
  };

  /** 四层假设详细分析 */
  analysis: {
    demand: {
      score: number;
      strengths: string[];
      weaknesses: string[];
      recommendations: string[];
    };
    market: {
      score: number;
      strengths: string[];
      weaknesses: string[];
      recommendations: string[];
    };
    business: {
      score: number;
      strengths: string[];
      weaknesses: string[];
      recommendations: string[];
    };
    execution: {
      score: number;
      strengths: string[];
      weaknesses: string[];
      recommendations: string[];
    };
  };

  /** 综合评估 */
  overall: {
    averageScore: number;
    grade: 'A' | 'B' | 'C' | 'D';
    summary: string;
    keyFindings: string[];
  };

  /** 改进建议 */
  recommendations: {
    immediate: string[];    // 立即行动建议
    shortTerm: string[];   // 短期建议 (1-3个月)
    longTerm: string[];    // 长期建议 (6-12个月)
  };

  /** 风险评估 */
  risks: {
    high: Array<{
      title: string;
      description: string;
      mitigation: string;
    }>;
    medium: Array<{
      title: string;
      description: string;
      mitigation: string;
    }>;
    low: Array<{
      title: string;
      description: string;
      mitigation: string;
    }>;
  };

  /** 元数据 */
  metadata: {
    generatedAt: string;
    version: string;
    sessionId: string;
  };
}

/** 报告生成状态 */
export interface ReportGenerationState {
  status: 'idle' | 'extracting' | 'rendering' | 'completed' | 'error';
  progress: number;
  message: string;
  data?: ReportData;
  error?: string;
}

/** LLM输出的原始数据结构 */
export interface LLMReportOutput {
  success: boolean;
  data: ReportData;
  rawAnalysis: string;  // 保留原始分析文本用于调试
}
