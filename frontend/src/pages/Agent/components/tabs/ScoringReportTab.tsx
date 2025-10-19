import React, { useRef, useState, useEffect } from 'react';
import { Loader2, AlertTriangle, ChevronDown, PauseCircle, PlayCircle } from 'lucide-react';
import useScrollToBottom from '../../../../hooks/useScrollToBottom';
import ReportTemplate from '../../../../components/specialized/ReportTemplate';
import { ReportData } from '../../../../../shared/types/report.types';

interface ScoringReportTabProps {
  reportContent: string | null;
  reportData: ReportData | null;
  isGenerating: boolean;
  error: string | null;
  warning?: string;
  progress?: number;
}

const ScoringReportTab: React.FC<ScoringReportTabProps> = ({ 
  reportContent, 
  reportData,
  isGenerating, 
  error,
  warning,
  progress = 0
}) => {
  const reportContainerRef = useRef<HTMLDivElement>(null);
  const [autoScroll, setAutoScroll] = useState(true);
  const [contentHeight, setContentHeight] = useState(0);
  const contentRef = useRef<HTMLDivElement>(null);
  
  // 使用增强的滚动hook
  const { 
    bottomRef, 
    isAtBottom, 
    userHasScrolled, 
    scrollToBottom, 
    resetUserScrollState 
  } = useScrollToBottom(
    reportContent,
    reportContainerRef,
    autoScroll
  );

  // 监控内容高度变化，防止震荡
  useEffect(() => {
    if (contentRef.current) {
      const observer = new ResizeObserver((entries) => {
        for (const entry of entries) {
          // 获取内容高度
          const newHeight = entry.contentRect.height;
          
          // 如果内容高度变化不大，不更新状态（防止微小变化导致的震荡）
          if (Math.abs(newHeight - contentHeight) > 5) {
            setContentHeight(newHeight);
          }
        }
      });
      
      observer.observe(contentRef.current);
      return () => observer.disconnect();
    }
  }, [contentHeight]);

  // 切换自动滚动状态
  const toggleAutoScroll = () => {
    setAutoScroll(prev => {
      if (!prev) {
        // 如果重新启用自动滚动，立即滚动到底部并重置用户滚动状态
        scrollToBottom();
        resetUserScrollState();
      }
      return !prev;
    });
  };

  // 如果有错误，显示错误信息
  if (error) {
    return (
      <div className="h-full flex items-center justify-center bg-white">
        <div className="text-center p-6 max-w-md">
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
            <h3 className="text-lg font-medium text-red-800 mb-2">生成报告失败</h3>
            <p className="text-red-600">{error}</p>
          </div>
          <p className="text-gray-600">
            请确保您已经与智能体进行了足够的对话，以便生成有意义的评分报告。
          </p>
        </div>
      </div>
    );
  }

  // 如果正在生成报告
  if (isGenerating) {
    return (
      <div className="h-full flex flex-col">
        {/* 生成状态提示 */}
        <div className="flex-shrink-0 p-4 border-b border-gray-200 bg-blue-50">
          <div className="flex items-center justify-center space-x-3">
            <Loader2 className="h-5 w-5 animate-spin text-blue-500" />
            <h3 className="text-lg font-medium text-blue-900">正在生成评分报告...</h3>
          </div>
          <p className="text-sm text-blue-600 text-center mt-2">
            系统正在分析您的项目对话内容，生成详细的评分报告，这可能需要一点时间。
          </p>
          
          {/* 进度条 */}
          {progress > 0 && (
            <div className="mt-3 w-full bg-blue-200 rounded-full h-2">
              <div 
                className="bg-blue-500 h-2 rounded-full transition-all duration-300 ease-out"
                style={{ width: `${progress}%` }}
              ></div>
            </div>
          )}
        </div>
        
        {/* 生成中的内容预览 */}
        <div 
          ref={reportContainerRef}
          className="flex-1 overflow-y-auto bg-gray-50 relative p-6"
        >
          {reportData ? (
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="text-center text-gray-600 mb-4">
                <div className="w-8 h-8 border-2 border-blue-200 border-t-blue-500 rounded-full animate-spin mx-auto mb-2"></div>
                <p className="text-sm">正在渲染报告模板...</p>
              </div>
              <ReportTemplate data={reportData} className="opacity-50" />
            </div>
          ) : (
            <div className="text-center text-gray-500 py-12">
              <div className="w-12 h-12 border-2 border-blue-200 border-t-blue-500 rounded-full animate-spin mx-auto mb-4"></div>
              <p className="text-lg mb-2">正在分析对话内容...</p>
              <p className="text-sm text-gray-400">提取项目信息、评估四层假设、生成评分报告</p>
            </div>
          )}
        </div>
      </div>
    );
  }

  // 显示报告内容
  return (
    <div 
      ref={reportContainerRef}
      className="h-full overflow-y-auto bg-gray-50"
      style={{
        scrollBehavior: 'smooth',
        overscrollBehavior: 'contain'
      }}
    >
      {/* 警告信息条 */}
      {warning && (
        <div className="bg-amber-50 border-b border-amber-200 p-3">
          <div className="flex items-center space-x-2 text-amber-800">
            <AlertTriangle className="h-4 w-4" />
            <p className="text-sm">{warning}</p>
          </div>
        </div>
      )}
      
      {/* 报告内容 */}
      <div className="p-6">
        {reportData ? (
          <div ref={contentRef}>
            <ReportTemplate data={reportData} />
            <div ref={bottomRef} className="h-1" />
          </div>
        ) : reportContent ? (
          // 兼容旧版HTML格式
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div 
              ref={contentRef}
              className="prose prose-blue max-w-none"
              dangerouslySetInnerHTML={{ __html: reportContent }}
            />
            <div ref={bottomRef} className="h-1" />
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow-sm p-12 text-center">
            <div className="text-gray-500">
              <p className="text-lg mb-2">暂无报告数据</p>
              <p className="text-sm">请先生成评分报告</p>
            </div>
          </div>
        )}
      </div>
      
      {/* 控制按钮组 */}
      <div className="fixed bottom-4 right-4 flex flex-col space-y-2">
        {/* 自动滚动切换按钮 */}
        <button
          onClick={toggleAutoScroll}
          className={`rounded-full p-2 shadow-lg transition-all ${
            autoScroll ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-600'
          }`}
          aria-label={autoScroll ? "暂停自动滚动" : "启用自动滚动"}
          title={autoScroll ? "暂停自动滚动" : "启用自动滚动"}
        >
          {autoScroll ? <PauseCircle className="h-5 w-5" /> : <PlayCircle className="h-5 w-5" />}
        </button>
        
        {/* 滚动到底部按钮 - 仅当不在底部且内容存在时显示 */}
        {!isAtBottom && reportContent && (
          <button
            onClick={scrollToBottom}
            className="bg-blue-500 text-white rounded-full p-2 shadow-lg hover:bg-blue-600 transition-all"
            aria-label="滚动到底部"
            title="滚动到底部"
          >
            <ChevronDown className="h-5 w-5" />
          </button>
        )}
      </div>
    </div>
  );
};

export default ScoringReportTab; 