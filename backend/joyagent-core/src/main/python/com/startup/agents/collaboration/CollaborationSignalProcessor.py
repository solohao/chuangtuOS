#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
协作信号处理器
处理双智能体间的协作信号传递
"""

import asyncio
import json
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
from enum import Enum

# 尝试导入loguru，如果失败则使用标准logging
try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger(__name__)


class SignalType(Enum):
    """协作信号类型"""
    RISK_ALERT = "risk_alert"                    # 风险预警
    SCORE_UPDATE = "score_update"                # 评分更新
    VALIDATION_QUALITY = "validation_quality"    # 验证质量评估
    GUIDANCE_REQUEST = "guidance_request"        # 引导请求
    STATE_SYNC = "state_sync"                   # 状态同步
    DISPLAY_READY = "display_ready"             # 展示就绪


class SignalPriority(Enum):
    """信号优先级"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class CollaborationSignal:
    """协作信号"""
    
    def __init__(
        self,
        signal_type: SignalType,
        source_agent: str,
        target_agent: str,
        data: Dict[str, Any],
        priority: SignalPriority = SignalPriority.MEDIUM
    ):
        self.signal_id = f"{signal_type.value}_{int(datetime.now().timestamp() * 1000)}"
        self.signal_type = signal_type
        self.source_agent = source_agent
        self.target_agent = target_agent
        self.data = data
        self.priority = priority
        self.created_at = datetime.now()
        self.processed = False
        self.retry_count = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "signal_id": self.signal_id,
            "signal_type": self.signal_type.value,
            "source_agent": self.source_agent,
            "target_agent": self.target_agent,
            "data": self.data,
            "priority": self.priority.value,
            "created_at": self.created_at.isoformat(),
            "processed": self.processed,
            "retry_count": self.retry_count
        }


class CollaborationSignalProcessor:
    """协作信号处理器"""
    
    def __init__(self):
        self.signal_queue = asyncio.Queue()
        self.signal_handlers: Dict[SignalType, List[Callable]] = {}
        self.processing_task = None
        self.is_running = False
        
        # 处理配置
        self.config = {
            "max_retry_count": 3,
            "retry_delay": 1.0,
            "batch_size": 10,
            "processing_timeout": 30.0
        }
        
        # 信号统计
        self.stats = {
            "total_signals": 0,
            "processed_signals": 0,
            "failed_signals": 0,
            "retry_signals": 0
        }
    
    def start(self):
        """启动信号处理器"""
        if not self.is_running:
            self.is_running = True
            self.processing_task = asyncio.create_task(self._process_signals())
            logger.info("[协作系统] 信号处理器已启动")
    
    def stop(self):
        """停止信号处理器"""
        if self.is_running:
            self.is_running = False
            if self.processing_task:
                self.processing_task.cancel()
            logger.info("[协作系统] 信号处理器已停止")
    
    def register_handler(self, signal_type: SignalType, handler: Callable):
        """注册信号处理器"""
        if signal_type not in self.signal_handlers:
            self.signal_handlers[signal_type] = []
        self.signal_handlers[signal_type].append(handler)
        logger.info(f"[协作系统] 注册信号处理器: {signal_type.value}")
    
    async def send_signal(self, signal: CollaborationSignal):
        """发送协作信号"""
        await self.signal_queue.put(signal)
        self.stats["total_signals"] += 1
        logger.debug(f"发送协作信号: {signal.signal_type.value} from {signal.source_agent} to {signal.target_agent}")
    
    async def send_risk_alert(
        self,
        source_agent: str,
        target_agent: str,
        risk_data: Dict[str, Any],
        priority: SignalPriority = SignalPriority.HIGH
    ):
        """发送风险预警信号"""
        signal = CollaborationSignal(
            SignalType.RISK_ALERT,
            source_agent,
            target_agent,
            risk_data,
            priority
        )
        await self.send_signal(signal)
    
    async def send_score_update(
        self,
        source_agent: str,
        target_agent: str,
        score_data: Dict[str, Any],
        priority: SignalPriority = SignalPriority.MEDIUM
    ):
        """发送评分更新信号"""
        signal = CollaborationSignal(
            SignalType.SCORE_UPDATE,
            source_agent,
            target_agent,
            score_data,
            priority
        )
        await self.send_signal(signal)    

    async def send_validation_quality(
        self,
        source_agent: str,
        target_agent: str,
        quality_data: Dict[str, Any],
        priority: SignalPriority = SignalPriority.MEDIUM
    ):
        """发送验证质量评估信号"""
        signal = CollaborationSignal(
            SignalType.VALIDATION_QUALITY,
            source_agent,
            target_agent,
            quality_data,
            priority
        )
        await self.send_signal(signal)
    
    async def send_state_sync(
        self,
        source_agent: str,
        target_agent: str,
        state_data: Dict[str, Any],
        priority: SignalPriority = SignalPriority.HIGH
    ):
        """发送状态同步信号"""
        signal = CollaborationSignal(
            SignalType.STATE_SYNC,
            source_agent,
            target_agent,
            state_data,
            priority
        )
        await self.send_signal(signal)
    
    async def send_display_ready(
        self,
        source_agent: str,
        target_agent: str,
        display_data: Dict[str, Any],
        priority: SignalPriority = SignalPriority.MEDIUM
    ):
        """发送展示就绪信号"""
        signal = CollaborationSignal(
            SignalType.DISPLAY_READY,
            source_agent,
            target_agent,
            display_data,
            priority
        )
        await self.send_signal(signal)
    
    async def _process_signals(self):
        """处理信号队列"""
        while self.is_running:
            try:
                # 批量获取信号
                signals = []
                try:
                    # 获取第一个信号（阻塞等待）
                    signal = await asyncio.wait_for(
                        self.signal_queue.get(),
                        timeout=1.0
                    )
                    signals.append(signal)
                    
                    # 尝试获取更多信号（非阻塞）
                    for _ in range(self.config["batch_size"] - 1):
                        try:
                            signal = self.signal_queue.get_nowait()
                            signals.append(signal)
                        except asyncio.QueueEmpty:
                            break
                
                except asyncio.TimeoutError:
                    continue
                
                # 按优先级排序
                signals.sort(key=lambda s: s.priority.value, reverse=True)
                
                # 处理信号
                for signal in signals:
                    await self._process_single_signal(signal)
                
            except Exception as e:
                logger.error(f"信号处理循环异常: {e}")
                await asyncio.sleep(1.0)
    
    async def _process_single_signal(self, signal: CollaborationSignal):
        """处理单个信号"""
        try:
            # 检查是否有对应的处理器
            handlers = self.signal_handlers.get(signal.signal_type, [])
            if not handlers:
                logger.warning(f"没有找到信号处理器: {signal.signal_type.value}")
                return
            
            # 执行所有处理器
            for handler in handlers:
                try:
                    await asyncio.wait_for(
                        handler(signal),
                        timeout=self.config["processing_timeout"]
                    )
                except asyncio.TimeoutError:
                    logger.error(f"信号处理超时: {signal.signal_id}")
                except Exception as e:
                    logger.error(f"信号处理器异常: {e}")
                    
                    # 重试逻辑
                    if signal.retry_count < self.config["max_retry_count"]:
                        signal.retry_count += 1
                        self.stats["retry_signals"] += 1
                        
                        # 延迟重试
                        await asyncio.sleep(self.config["retry_delay"] * signal.retry_count)
                        await self.signal_queue.put(signal)
                        logger.info(f"信号重试: {signal.signal_id}, 第{signal.retry_count}次")
                        return
                    else:
                        self.stats["failed_signals"] += 1
                        logger.error(f"信号处理最终失败: {signal.signal_id}")
                        return
            
            # 标记为已处理
            signal.processed = True
            self.stats["processed_signals"] += 1
            logger.debug(f"信号处理完成: {signal.signal_id}")
            
        except Exception as e:
            logger.error(f"处理信号异常: {signal.signal_id}, {e}")
            self.stats["failed_signals"] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """获取处理统计"""
        return {
            **self.stats,
            "queue_size": self.signal_queue.qsize(),
            "is_running": self.is_running,
            "success_rate": (
                self.stats["processed_signals"] / max(1, self.stats["total_signals"])
            ) * 100
        }
    
    def clear_stats(self):
        """清除统计数据"""
        self.stats = {
            "total_signals": 0,
            "processed_signals": 0,
            "failed_signals": 0,
            "retry_signals": 0
        }


# 全局信号处理器实例
collaboration_signal_processor = CollaborationSignalProcessor()