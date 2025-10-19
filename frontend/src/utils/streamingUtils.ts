/**
 * 流式输出处理工具
 * 用于处理后端LLM的真实流式输出
 */

export interface StreamEvent {
  type: 'start' | 'progress' | 'stream' | 'stream_complete' | 'result' | 'complete' | 'error';
  message?: string;
  content?: string;
  accumulated_content?: string;
  final_content?: string;
  data?: any;
  error?: string;
  agent?: string;
  timestamp?: string;
  chunk_index?: number;
  total_chunks?: number;
  stage?: string;
}

export class StreamingProcessor {
  private currentContent: string = '';
  private isStreaming: boolean = false;
  private onUpdate: (content: string, isStreaming: boolean) => void;
  private onComplete: (finalContent: string) => void;
  private onError: (error: string) => void;

  constructor(
    onUpdate: (content: string, isStreaming: boolean) => void,
    onComplete: (finalContent: string) => void,
    onError: (error: string) => void
  ) {
    this.onUpdate = onUpdate;
    this.onComplete = onComplete;
    this.onError = onError;
  }

  processEvent(event: StreamEvent): void {
    switch (event.type) {
      case 'start':
        this.isStreaming = true;
        this.currentContent = '';
        this.onUpdate('', true);
        break;

      case 'progress':
        // 进度事件不影响内容显示
        break;

      case 'stream':
        this.isStreaming = true;
        // 优先使用accumulated_content，确保内容完整性
        if (event.accumulated_content !== undefined) {
          this.currentContent = event.accumulated_content;
        } else if (event.content) {
          this.currentContent += event.content;
        }
        this.onUpdate(this.currentContent, true);
        break;

      case 'stream_complete':
        // 流式输出完成，使用最终内容
        if (event.final_content !== undefined) {
          this.currentContent = event.final_content;
        }
        this.isStreaming = false;
        this.onUpdate(this.currentContent, false);
        break;

      case 'result':
        // 结构化结果，通常用于非流式内容
        if (event.data && typeof event.data === 'object') {
          // 处理结构化数据
          this.currentContent = this.formatStructuredData(event.data);
        }
        this.isStreaming = false;
        this.onUpdate(this.currentContent, false);
        break;

      case 'complete':
        this.isStreaming = false;
        this.onComplete(this.currentContent);
        break;

      case 'error':
        this.isStreaming = false;
        this.onError(event.error || '未知错误');
        break;
    }
  }

  private formatStructuredData(data: any): string {
    if (typeof data === 'string') {
      return data;
    }

    if (data.formatted_content) {
      return data.formatted_content;
    }

    if (data.content) {
      return data.content;
    }

    // 尝试格式化为可读的文本
    try {
      return JSON.stringify(data, null, 2);
    } catch {
      return String(data);
    }
  }

  getCurrentContent(): string {
    return this.currentContent;
  }

  getIsStreaming(): boolean {
    return this.isStreaming;
  }

  reset(): void {
    this.currentContent = '';
    this.isStreaming = false;
  }
}

/**
 * 创建标准化的流式事件处理器
 */
export function createStreamHandler(
  onContentUpdate: (content: string, isStreaming: boolean) => void,
  onStreamComplete: (finalContent: string) => void,
  onError: (error: string) => void,
  onProgress?: (message: string) => void
) {
  const processor = new StreamingProcessor(onContentUpdate, onStreamComplete, onError);

  return (event: StreamEvent) => {
    // 处理进度事件
    if (event.type === 'progress' && onProgress && event.message) {
      onProgress(event.message);
    }

    // 处理主要内容
    processor.processEvent(event);
  };
}

/**
 * 验证流式事件的有效性
 */
export function validateStreamEvent(event: any): event is StreamEvent {
  return (
    event &&
    typeof event === 'object' &&
    typeof event.type === 'string' &&
    ['start', 'progress', 'stream', 'stream_complete', 'result', 'complete', 'error'].includes(event.type)
  );
}

/**
 * 格式化流式内容为Markdown
 */
export function formatStreamContent(content: string): string {
  // 基本的Markdown格式化
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>');
}