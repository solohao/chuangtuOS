import React from 'react';
import { Bot } from 'lucide-react';
import { ProjectOverviewTab } from './tabs/ProjectOverviewTab';
import { AnalysisProgressTab } from './tabs/AnalysisProgressTab';
import { ScoringDashboardTab } from './tabs/ScoringDashboardTab';
import ScoringReportTab from './tabs/ScoringReportTab';
import { DetailedReportTab } from './tabs/DetailedReportTab';
import { ImprovementSuggestionsTab } from './tabs/ImprovementSuggestionsTab';
import CanvasWorkspaceTab from './tabs/CanvasWorkspaceTab';

interface Project {
  id: string;
  name: string;
  status: 'active' | 'paused' | 'completed';
  progress: number;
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
}

// 导入四层假设状态接口
import { type HypothesesState, type HypothesisLayer } from '../../../services/hypothesesService';

interface RealTimeHypothesesData {
  hypotheses: HypothesesState;
  keywords: string[];
  confidence: number;
  completeness: number;
  consistency: number;
  lastUpdated: string;
}

interface AnalysisTabsContainerProps {
  activeTabId: string;
  analysisTabs: AnalysisTab[];
  selectedProject: Project | null;
  currentAnalysis: any;
  isAnalyzing: boolean;
  realTimeHypotheses?: RealTimeHypothesesData | null;
  onStartChat?: (message?: string) => void; // 新增：开始对话的回调
  currentMessages?: any[]; // 新增：当前消息列表
  reportGenerationState?: {
    isGenerating: boolean;
    isReady: boolean;
    error: string | null;
    reportContent: string | null;
    reportData?: any | null; // 结构化报告数据
    progress?: number; // 生成进度 0-100
    warning?: string;
  };
  // 新增：改进建议生成状态
  suggestionsGenerationState?: {
    isGenerating: boolean;
    isReady: boolean;
    error: string | null;
    suggestionsData: any | null;
    progress: number;
    warning?: string;
  };
  onGenerateSuggestions?: () => void;
}

export const AnalysisTabsContainer: React.FC<AnalysisTabsContainerProps> = ({
  activeTabId,
  analysisTabs,
  selectedProject,
  currentAnalysis,
  isAnalyzing,
  realTimeHypotheses,
  onStartChat,
  currentMessages,
  reportGenerationState,
  suggestionsGenerationState,
  onGenerateSuggestions
}) => {
  const renderTabContent = () => {
    switch (activeTabId) {
      case 'overview':
        return (
          <ProjectOverviewTab
            selectedProject={selectedProject}
            currentAnalysis={currentAnalysis}
            onStartChat={onStartChat}
          />
        );
      
      case 'progress':
        return (
          <AnalysisProgressTab
            currentAnalysis={currentAnalysis}
            isAnalyzing={isAnalyzing}
          />
        );
      
      case 'scoring':
        return (
          <ScoringDashboardTab
            currentAnalysis={currentAnalysis}
            selectedProject={selectedProject}
            realTimeHypotheses={realTimeHypotheses}
          />
        );
      
      case 'scoring_report':
        return (
          <ScoringReportTab
            isGenerating={reportGenerationState?.isGenerating || false}
            error={reportGenerationState?.error || null}
            reportContent={reportGenerationState?.reportContent || null}
            reportData={reportGenerationState?.reportData || null}
            warning={reportGenerationState?.warning}
            progress={reportGenerationState?.progress || 0}
          />
        );
      
      case 'report':
        return (
          <DetailedReportTab
            currentAnalysis={currentAnalysis}
            selectedProject={selectedProject}
          />
        );
      
      case 'suggestions':
        return (
          <ImprovementSuggestionsTab
            currentAnalysis={currentAnalysis}
            selectedProject={selectedProject}
            onRequestImprovement={(historyContent) => {
              if (onStartChat) {
                onStartChat(historyContent);
              }
            }}
            // 新增：改进建议生成相关props
            suggestionsData={suggestionsGenerationState?.suggestionsData || null}
            isSuggestionsGenerating={suggestionsGenerationState?.isGenerating || false}
            suggestionsError={suggestionsGenerationState?.error || null}
            suggestionsProgress={suggestionsGenerationState?.progress || 0}
            onGenerateSuggestions={onGenerateSuggestions}
          />
        );
      
      case 'canvas':
        return <CanvasWorkspaceTab />;
      
      default:
        return (
          <div className="flex items-center justify-center h-full text-gray-500">
            <div className="text-center">
              <Bot className="w-16 h-16 mx-auto mb-4 text-gray-300" />
              <h2 className="text-xl font-medium mb-2">选择一个标签页查看内容</h2>
              <p className="text-gray-400">点击上方的标签页来查看不同的分析结果</p>
            </div>
          </div>
        );
    }
  };

  return (
    <div className="h-full bg-gray-50">
      {renderTabContent()}
    </div>
  );
};