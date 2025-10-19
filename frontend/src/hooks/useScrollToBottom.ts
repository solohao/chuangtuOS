import { useCallback, useEffect, useRef, useState } from 'react';

/**
 * 高级滚动到底部Hook，提供智能滚动行为
 * 
 * 特性:
 * 1. 默认自动滚动到底部
 * 2. 用户手动滚动时暂停自动滚动
 * 3. 提供手动滚动到底部的方法
 * 4. 使用RAF和防抖确保平滑滚动
 * 
 * @param content 当此内容变化时触发滚动检查
 * @param containerRef 滚动容器的引用
 * @param autoScrollEnabled 是否启用自动滚动（默认为true）
 */
export const useScrollToBottom = (
  content?: unknown,
  containerRef?: React.RefObject<HTMLDivElement>,
  autoScrollEnabled: boolean = true
) => {
  // 底部标记元素的引用
  const bottomRef = useRef<HTMLDivElement>(null);
  
  // 跟踪用户是否在底部
  const [isAtBottom, setIsAtBottom] = useState(true);
  
  // 跟踪用户是否手动滚动过
  const [userHasScrolled, setUserHasScrolled] = useState(false);
  
  // 使用ref存储状态，以便在异步回调中访问
  const isAtBottomRef = useRef(true);
  const userHasScrolledRef = useRef(false);
  const lastContentRef = useRef<any>(content);
  const scrollTimeoutRef = useRef<any>(null);
  
  // 当状态变化时更新ref
  useEffect(() => {
    isAtBottomRef.current = isAtBottom;
  }, [isAtBottom]);
  
  useEffect(() => {
    userHasScrolledRef.current = userHasScrolled;
  }, [userHasScrolled]);
  
  // 检查用户是否在底部附近
  const checkIfUserAtBottom = () => {
    if (!containerRef?.current) return true;
    
    const { scrollTop, scrollHeight, clientHeight } = containerRef.current;
    // 如果用户在底部30px范围内，认为是在底部
    return Math.abs(scrollTop + clientHeight - scrollHeight) < 30;
  };
  
  // 监听滚动事件，更新状态
  useEffect(() => {
    if (!containerRef?.current) return;
    
    const container = containerRef.current;
    
    const handleScroll = () => {
      // 检测是否是用户主动滚动
      if (lastContentRef.current === content) {
        setUserHasScrolled(true);
      }
      
      setIsAtBottom(checkIfUserAtBottom());
    };
    
    container.addEventListener('scroll', handleScroll);
    // 初始检查
    handleScroll();
    
    return () => container.removeEventListener('scroll', handleScroll);
  }, [containerRef, checkIfUserAtBottom, content]);
  
  // 当内容变化时，根据条件自动滚动到底部
  useEffect(() => {
    if (content === lastContentRef.current) return;
    lastContentRef.current = content;
    
    if (!containerRef?.current) return;
    
    // 如果启用了自动滚动且用户没有手动滚动，或者用户在底部，则滚动到底部
    const shouldAutoScroll = autoScrollEnabled && (!userHasScrolledRef.current || isAtBottomRef.current);
    
    if (shouldAutoScroll) {
      // 清除之前的滚动计时器
      if (scrollTimeoutRef.current) {
        clearTimeout(scrollTimeoutRef.current);
      }
      
      // 使用requestAnimationFrame和setTimeout组合，确保DOM更新后再滚动
      requestAnimationFrame(() => {
        scrollTimeoutRef.current = setTimeout(() => {
          try {
            // 使用scrollTo而不是scrollIntoView，避免可能的震荡
            const container = containerRef.current;
            if (container) {
              // 使用平滑滚动
              container.scrollTo({
                top: container.scrollHeight,
                behavior: 'smooth'
              });
            }
          } catch (e) {
            console.error('自动滚动失败:', e);
          }
        }, 30);
      });
    }
  }, [content, containerRef, autoScrollEnabled]);
  
  // 手动滚动到底部的方法
  const scrollToBottom = useCallback(() => {
    if (!containerRef?.current) return;
    
    try {
      const container = containerRef.current;
      container.scrollTo({
        top: container.scrollHeight,
        behavior: 'smooth'
      });
      
      // 重置用户滚动状态
      setUserHasScrolled(false);
    } catch (e) {
      console.error('手动滚动失败:', e);
      // 备用滚动方法
      bottomRef.current?.scrollIntoView({ 
        behavior: 'smooth',
        block: 'end'
      });
    }
  }, [containerRef]);
  
  // 重置用户滚动状态的方法
  const resetUserScrollState = useCallback(() => {
    setUserHasScrolled(false);
  }, []);
  
  return { 
    bottomRef,           // 底部标记元素的ref
    isAtBottom,          // 用户是否在底部
    userHasScrolled,     // 用户是否手动滚动过
    scrollToBottom,      // 手动滚动到底部的方法
    resetUserScrollState // 重置用户滚动状态的方法
  };
};

export default useScrollToBottom; 