import React, { useState, useEffect } from 'react';

interface StreamingTextProps {
  content: string;
  isStreaming?: boolean;
  className?: string;
  onStreamComplete?: () => void;
}

const StreamingText: React.FC<StreamingTextProps> = ({
  content,
  isStreaming = false,
  className = '',
  onStreamComplete
}) => {
  const [displayedContent, setDisplayedContent] = useState('');
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    if (isStreaming && content) {
      // 流式显示模式：逐字符显示
      if (currentIndex < content.length) {
        const timer = setTimeout(() => {
          setDisplayedContent(content.slice(0, currentIndex + 1));
          setCurrentIndex(currentIndex + 1);
        }, 20); // 20ms per character for smooth streaming effect

        return () => clearTimeout(timer);
      } else if (currentIndex >= content.length && onStreamComplete) {
        onStreamComplete();
      }
    } else {
      // 非流式模式：直接显示完整内容
      setDisplayedContent(content);
      setCurrentIndex(content.length);
    }
  }, [content, currentIndex, isStreaming, onStreamComplete]);

  useEffect(() => {
    // 当content变化时重置状态
    if (!isStreaming) {
      setDisplayedContent(content);
      setCurrentIndex(content.length);
    } else {
      // 流式模式下，如果内容变化，继续从当前位置显示
      if (content.length > displayedContent.length) {
        setCurrentIndex(displayedContent.length);
      }
    }
  }, [content, isStreaming]);

  return (
    <div className={`streaming-text ${className}`}>
      <span className="whitespace-pre-wrap">{displayedContent}</span>
      {isStreaming && currentIndex < content.length && (
        <span className="inline-block w-2 h-5 bg-blue-500 animate-pulse ml-1" />
      )}
    </div>
  );
};

export default StreamingText;