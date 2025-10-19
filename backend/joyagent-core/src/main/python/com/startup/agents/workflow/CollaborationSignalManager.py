#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
协作信号管理器
处理双智能体间的实时协作信号传递
"""

import asyncio
from typing import Dict, Any, List, Callable, Optional
from loguru import logger
from datetime import datetime
from enum import Enum

from .ConversationState import (
    ConversationState,
    add_collaboration_signal,
    get_unprocessed_signals,
    mark_signal_processed
)


class SignalType(Enum):
    """协作信号类型枚举"""
    # 引导智能体 → 评分智能体的信号
    HYPOTHESIS_FORMED = "hypothesis_formed"
    VALIDATION_STARTED = "validation_started"
    VALIDATION_COMPLETED = "validation_completed"
    LEARNING_EXTRACTED = "learning_extracted"
    CYCLE_COMPLETED = "cycle_completed"
    USER_CONFUSION_DETECTED = "user_confusion_detected"
    TOPIC_JUMP_OCCURRED = "topic_jump_occurred"
    
    # 评分智能体 → 引导智能体的信号
    RISK_ALERT = "risk_alert"
    VALIDATION_GAP_DETECTED = "validation_gap_detected"
    SCORING_DISPLAY_READY = "scoring_display_ready"
    HYPOTHESIS_PRIORITY_UPDATE = "hypothesis_priority_update"
    VALIDATION_METHOD_SUGGESTION = "validation_method_suggestion"
    CYCLE_COMPLETION_READY = "cycle_completion_ready"
    
    # 双向协调信号
    STATE_SYNC_REQUEST = "state_sync_request"
    COLLABORATION_MODE_CHANGE = "collaboration_mode_change"
    DISPLAY_COORDINATION = "display_coordination"


class CollaborationSignalManager:
    """协作信号管理器"""
    
    def __init__(self):
        self.signal_queue = asyncio.Queue()
        self.signal_handlers: Dict[str, Callable] = {}
        self.active_listeners: Dict[str, bool] = {}
        self.signal_history: List[Dict[str, Any]] = []
        
        # 注册默认信号处理器
        self._register_default_handlers()
    
    def _register_default_handlers(self):
        """注册默认信号处理器"""
        self.signal_handlers.update({
            SignalType.HYPOTHESIS_FORMED.value: self._handle_hypothesis_formed,
            SignalType.VALIDATION_STARTED.value: self._handle_validation_started,
            SignalType.VALIDATION_COMPLETED.value: self._handle_validation_completed,
            SignalType.RISK_ALERT.value: self._handle_risk_alert,
            SignalType.SCORING_DISPLAY_READY.value: self._handle_scoring_ready,
            SignalType.USER_CONFUSION_DETECTED.value: self._handle_user_confusion,
            SignalType.LEARNING_EXTRACTED.value: self._handle_learning_extracted,
            SignalType.STATE_SYNC_REQUEST.value: self._handle_state_sync_request,
            SignalType.DISPLAY_COORDINATION.value: self._handle_display_coordination
        })
    
    async def send_signal(
        self,
        state: ConversationState,
        signal_type: SignalType,
        data: Dict[str, Any],
        source_agent: str,
        target_agent: str = "",
        priority: str = "normal"
    ) -> ConversationState:
        """发送协作信号"""
        try:
            signal = {
                "type": signal_type.value,
                "data": data,
                "source": source_agent,
                "target": target_agent,
                "priority": priority,
                "timestamp": datetime.now().isoformat(),
                "processed": False,
                "retry_count": 0
            }
            
            # 添加到状态中
            state = add_collaboration_signal(
                state, signal_type.value, data, source_agent, target_agent
            )
            
            # 添加到队列中进行异步处理
            await self.signal_queue.put(signal)
            
            # 记录信号历史
            self.signal_history.append(signal)
            
            logger.info(f"发送协作信号: {signal_type.value} from {source_agent} to {target_agent}")
            
            return state
            
        except Exception as e:
            logger.error(f"发送协作信号失败: {e}")
            return state
    
    async def process_signals(self, state: ConversationState) -> ConversationState:
        """处理协作信号队列"""
        processed_count = 0
        
        try:
            # 处理队列中的信号
            while not self.signal_queue.empty():
                try:
                    signal = await asyncio.wait_for(self.signal_queue.get(), timeout=0.1)
                    state = await self._process_single_signal(state, signal)
                    processed_count += 1
                    
                except asyncio.TimeoutError:
                    break
                except Exception as e:
                    logger.error(f"处理单个信号失败: {e}")
            
            # 处理状态中未处理的信号
            unprocessed_signals = get_unprocessed_signals(state)
            for signal in unprocessed_signals:
                try:
                    state = await self._process_single_signal(state, signal)
                    state = mark_signal_processed(state, signal["timestamp"])
                    processed_count += 1
                except Exception as e:
                    logger.error(f"处理状态信号失败: {e}")
            
            if processed_count > 0:
                logger.info(f"处理了 {processed_count} 个协作信号")
            
        except Exception as e:
            logger.error(f"处理协作信号队列失败: {e}")
        
        return state
    
    async def _process_single_signal(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理单个协作信号"""
        signal_type = signal["type"]
        handler = self.signal_handlers.get(signal_type)
        
        if handler:
            try:
                state = await handler(state, signal)
                logger.debug(f"成功处理信号: {signal_type}")
            except Exception as e:
                logger.error(f"信号处理器执行失败 {signal_type}: {e}")
                # 增加重试计数
                signal["retry_count"] = signal.get("retry_count", 0) + 1
                if signal["retry_count"] < 3:
                    # 重新加入队列进行重试
                    await self.signal_queue.put(signal)
        else:
            logger.warning(f"未找到信号处理器: {signal_type}")
        
        return state
    
    def register_handler(self, signal_type: SignalType, handler: Callable):
        """注册自定义信号处理器"""
        self.signal_handlers[signal_type.value] = handler
        logger.info(f"注册信号处理器: {signal_type.value}")
    
    def get_signal_statistics(self) -> Dict[str, Any]:
        """获取信号统计信息"""
        total_signals = len(self.signal_history)
        
        if total_signals == 0:
            return {
                "total_signals": 0,
                "signal_types": {},
                "success_rate": 0.0,
                "average_processing_time": 0.0
            }
        
        # 统计信号类型分布
        signal_types = {}
        for signal in self.signal_history:
            signal_type = signal["type"]
            signal_types[signal_type] = signal_types.get(signal_type, 0) + 1
        
        # 计算成功率
        successful_signals = sum(1 for s in self.signal_history if s.get("processed", False))
        success_rate = successful_signals / total_signals
        
        return {
            "total_signals": total_signals,
            "signal_types": signal_types,
            "success_rate": success_rate,
            "queue_size": self.signal_queue.qsize(),
            "recent_signals": self.signal_history[-10:]  # 最近10个信号
        }
    
    # ==================== 默认信号处理器 ====================
    
    async def _handle_hypothesis_formed(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理假设形成信号"""
        hypothesis_data = signal["data"]
        
        # 更新引导智能体状态
        if "hypotheses" not in state["guidance_state"]:
            state["guidance_state"]["hypotheses"] = {}
        
        hypothesis_id = hypothesis_data.get("hypothesis_id", f"hyp_{datetime.now().timestamp()}")
        state["guidance_state"]["hypotheses"][hypothesis_id] = {
            **hypothesis_data,
            "created_at": signal["timestamp"],
            "status": "formed"
        }
        
        # 通知评分智能体
        await self.send_signal(
            state,
            SignalType.VALIDATION_GAP_DETECTED,
            {
                "hypothesis_id": hypothesis_id,
                "needs_scoring": True,
                "hypothesis_data": hypothesis_data
            },
            "collaboration_coordinator",
            "scoring_agent"
        )
        
        return state
    
    async def _handle_validation_started(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理验证开始信号"""
        validation_data = signal["data"]
        hypothesis_id = validation_data.get("hypothesis_id", "")
        
        # 更新假设状态
        if hypothesis_id and "hypotheses" in state["guidance_state"]:
            if hypothesis_id in state["guidance_state"]["hypotheses"]:
                state["guidance_state"]["hypotheses"][hypothesis_id]["status"] = "validating"
                state["guidance_state"]["hypotheses"][hypothesis_id]["validation_started_at"] = signal["timestamp"]
        
        return state
    
    async def _handle_validation_completed(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理验证完成信号"""
        validation_result = signal["data"]
        hypothesis_id = validation_result.get("hypothesis_id", "")
        
        # 更新假设状态
        if hypothesis_id and "hypotheses" in state["guidance_state"]:
            if hypothesis_id in state["guidance_state"]["hypotheses"]:
                state["guidance_state"]["hypotheses"][hypothesis_id].update({
                    "status": "validated",
                    "validation_result": validation_result.get("result", {}),
                    "validation_completed_at": signal["timestamp"]
                })
        
        # 触发评分更新
        await self.send_signal(
            state,
            SignalType.SCORING_DISPLAY_READY,
            {
                "hypothesis_id": hypothesis_id,
                "validation_result": validation_result,
                "trigger": "validation_completed"
            },
            "collaboration_coordinator",
            "scoring_agent"
        )
        
        return state
    
    async def _handle_risk_alert(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理风险预警信号"""
        risk_data = signal["data"]
        
        # 添加到风险预警列表
        if "risk_alerts" not in state:
            state["risk_alerts"] = []
        
        risk_alert = {
            **risk_data,
            "detected_at": signal["timestamp"],
            "source": signal["source"],
            "status": "active"
        }
        
        state["risk_alerts"].append(risk_alert)
        
        # 如果是高风险，立即通知引导智能体调整策略
        if risk_data.get("level") == "high":
            await self.send_signal(
                state,
                SignalType.VALIDATION_METHOD_SUGGESTION,
                {
                    "risk_type": risk_data.get("risk_type", ""),
                    "suggested_action": risk_data.get("mitigation", ""),
                    "urgency": "high"
                },
                "scoring_agent",
                "entrepreneurship_guidance_agent",
                priority="high"
            )
        
        return state
    
    async def _handle_scoring_ready(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理评分展示就绪信号"""
        scoring_data = signal["data"]
        
        # 更新评分状态
        state["scoring_state"]["display_readiness"] = True
        state["scoring_state"]["last_scoring_update"] = signal["timestamp"]
        
        if "scores" in scoring_data:
            state["scoring_state"]["hypothesis_scores"] = scoring_data["scores"]
        
        return state
    
    async def _handle_user_confusion(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理用户困惑信号"""
        confusion_data = signal["data"]
        
        # 记录用户困惑事件
        if "user_feedback" not in state["metadata"]:
            state["metadata"]["user_feedback"] = []
        
        state["metadata"]["user_feedback"].append({
            "type": "confusion",
            "context": confusion_data.get("context", ""),
            "detected_at": signal["timestamp"]
        })
        
        return state
    
    async def _handle_learning_extracted(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理学习提取信号"""
        learning_data = signal["data"]
        
        # 更新协作摘要
        if "collaboration_summary" not in state:
            state["collaboration_summary"] = {}
        
        state["collaboration_summary"].update({
            "learning_insights": learning_data.get("insights", []),
            "validated_hypotheses": learning_data.get("validated", []),
            "invalidated_hypotheses": learning_data.get("invalidated", []),
            "learning_extracted_at": signal["timestamp"]
        })
        
        return state
    
    async def _handle_state_sync_request(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理状态同步请求信号"""
        sync_request = signal["data"]
        
        # 执行状态同步逻辑
        # 这里可以添加具体的同步逻辑
        
        return state
    
    async def _handle_display_coordination(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理展示协调信号"""
        coordination_data = signal["data"]
        
        # 更新展示协调状态
        if "display_coordination" not in state:
            state["display_coordination"] = {}
        
        state["display_coordination"].update({
            "strategy": coordination_data.get("strategy", ""),
            "timing": coordination_data.get("timing", ""),
            "last_coordination": signal["timestamp"]
        })
        
        return state


# 创建全局信号管理器实例
collaboration_signal_manager = CollaborationSignalManager()