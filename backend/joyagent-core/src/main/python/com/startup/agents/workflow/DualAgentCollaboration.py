#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双智能体协作框架
基于现有LangGraph框架的双智能体协作扩展
"""

import asyncio
import time
from typing import Dict, Any, List, Optional, AsyncGenerator
from datetime import datetime
from loguru import logger
from enum import Enum

from .ConversationState import ConversationState, add_stream_event, update_state_timestamp
from ..agents_v2.GuidanceAgentV2 import GuidanceAgentV2
from ..ScoringAgent import ScoringAgent, RiskLevel


class CollaborationMode(Enum):
    """协作模式枚举"""
    SEQUENTIAL = "sequential"      # 顺序执行（兼容现有）
    PARALLEL = "parallel"         # 并行协作（新增）
    INTERACTIVE = "interactive"   # 交互协作（高级）


class CollaborationSignalType(Enum):
    """协作信号类型"""
    # 引导智能体 → 评分智能体
    HYPOTHESIS_FORMED = "hypothesis_formed"
    VALIDATION_STARTED = "validation_started"
    VALIDATION_COMPLETED = "validation_completed"
    USER_CONFUSION_DETECTED = "user_confusion_detected"
    
    # 评分智能体 → 引导智能体
    RISK_ALERT = "risk_alert"
    VALIDATION_GAP_DETECTED = "validation_gap_detected"
    SCORING_DISPLAY_READY = "scoring_display_ready"
    HYPOTHESIS_PRIORITY_UPDATE = "hypothesis_priority_update"


class DualAgentCollaborationFramework:
    """双智能体协作框架"""
    
    def __init__(self):
        # 初始化两个智能体
        self.guidance_agent = GuidanceAgentV2()
        self.scoring_agent = ScoringAgent()
        
        # 协作状态
        self.collaboration_signals = asyncio.Queue()
        self.shared_state = {}
        self.active_collaboration = False
        
        # 协作配置
        self.collaboration_config = {
            "signal_timeout": 5.0,
            "max_parallel_tasks": 3,
            "risk_alert_threshold": 0.6,
            "display_readiness_threshold": 0.4
        }
    
    async def execute_dual_agent_collaboration(
        self,
        state: ConversationState,
        mode: CollaborationMode = CollaborationMode.PARALLEL
    ) -> ConversationState:
        """执行双智能体协作"""
        
        logger.info(f"[{state['request_id']}] 开始双智能体协作 (模式: {mode.value})")
        
        # 更新状态
        state["collaboration_mode"] = mode.value
        state["active_collaboration"] = True
        state["collaboration_signals"] = []
        
        try:
            if mode == CollaborationMode.PARALLEL:
                return await self._execute_parallel_collaboration(state)
            elif mode == CollaborationMode.INTERACTIVE:
                return await self._execute_interactive_collaboration(state)
            else:
                return await self._execute_sequential_collaboration(state)
                
        except Exception as e:
            logger.error(f"双智能体协作失败: {e}")
            state["active_collaboration"] = False
            return state
    
    async def _execute_parallel_collaboration(self, state: ConversationState) -> ConversationState:
        """并行协作模式"""
        
        # 发送协作开始事件
        state = add_stream_event(
            state, "collaboration_start", 
            "🤝 启动双智能体协作模式", 
            "collaboration_coordinator"
        )
        
        # 创建协作任务
        guidance_task = asyncio.create_task(
            self._run_guidance_agent_with_collaboration(state)
        )
        
        scoring_task = asyncio.create_task(
            self._run_scoring_agent_with_collaboration(state)
        )
        
        signal_processor_task = asyncio.create_task(
            self._process_collaboration_signals(state)
        )
        
        try:
            # 等待主要任务完成
            guidance_result, scoring_result = await asyncio.gather(
                guidance_task, scoring_task, return_exceptions=True
            )
            
            # 停止信号处理
            signal_processor_task.cancel()
            
            # 整合结果
            state = self._integrate_collaboration_results(
                state, guidance_result, scoring_result
            )
            
        except Exception as e:
            logger.error(f"并行协作执行失败: {e}")
            # 清理任务
            for task in [guidance_task, scoring_task, signal_processor_task]:
                if not task.done():
                    task.cancel()
        
        state["active_collaboration"] = False
        return state
    
    async def _run_guidance_agent_with_collaboration(self, state: ConversationState) -> Dict[str, Any]:
        """运行创业引导智能体（协作模式）"""
        
        # V2智能体适配：执行对话流
        user_input = state.get("user_query", "") or state.get("query", "")
        session_id = state.get("session_id", f"dual_agent_{int(time.time())}")
        
        result_content = ""
        async for event in self.guidance_agent.chat_stream(user_input, session_id):
            if event.get("type") == "stream_complete":
                result_content = event.get("final_content", "")
                break
        
        # 构造兼容的结果格式
        result = {
            "success": bool(result_content),
            "result": {"content": result_content, "analysis": result_content},
            "agent": self.guidance_agent.name
        }
        
        # 发送协作信号
        if result.get("success"):
            await self._send_collaboration_signal(
                CollaborationSignalType.VALIDATION_COMPLETED,
                {
                    "agent": "guidance",
                    "result": result,
                    "hypotheses": result.get("hypothesis_layers", {}),
                    "startup_type": result.get("startup_type", "unknown")
                }
            )
        
        return result
    
    async def _run_scoring_agent_with_collaboration(self, state: ConversationState) -> Dict[str, Any]:
        """运行评分智能体（协作模式）"""
        
        # 等待引导智能体的假设形成
        hypothesis_signal = await self._wait_for_signal(
            CollaborationSignalType.VALIDATION_COMPLETED,
            timeout=30.0
        )
        
        if not hypothesis_signal:
            logger.warning("评分智能体未收到假设信号，使用默认参数")
            return {"success": False, "error": "未收到协作信号"}
        
        # 构建评分参数
        parameters = {
            "hypothesis_data": hypothesis_signal["data"]["hypotheses"],
            "startup_type": hypothesis_signal["data"]["startup_type"],
            "validation_context": state.get("project_description", ""),
            "collaboration_mode": True
        }
        
        # 执行评分分析
        result = await self.scoring_agent.execute(parameters)
        
        # 检查是否需要风险预警
        if result.get("success") and result.get("critical_risks"):
            await self._send_collaboration_signal(
                CollaborationSignalType.RISK_ALERT,
                {
                    "agent": "scoring",
                    "risks": result["critical_risks"],
                    "urgency": "high"
                }
            )
        
        # 检查评分展示就绪
        if result.get("success") and result.get("display_ready"):
            await self._send_collaboration_signal(
                CollaborationSignalType.SCORING_DISPLAY_READY,
                {
                    "agent": "scoring",
                    "scores": result.get("overall_score", {}),
                    "insights": result.get("key_insights", [])
                }
            )
        
        return result
    
    async def _process_collaboration_signals(self, state: ConversationState):
        """处理协作信号"""
        
        while state.get("active_collaboration", False):
            try:
                # 等待信号
                signal = await asyncio.wait_for(
                    self.collaboration_signals.get(),
                    timeout=1.0
                )
                
                # 处理信号
                await self._handle_collaboration_signal(state, signal)
                
                # 添加信号到状态
                if "collaboration_signals" not in state:
                    state["collaboration_signals"] = []
                state["collaboration_signals"].append(signal)
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"处理协作信号失败: {e}")
    
    async def _send_collaboration_signal(self, signal_type: CollaborationSignalType, data: Dict[str, Any]):
        """发送协作信号"""
        
        signal = {
            "type": signal_type.value,
            "data": data,
            "timestamp": datetime.now().isoformat(),
            "sender": data.get("agent", "unknown")
        }
        
        await self.collaboration_signals.put(signal)
        logger.debug(f"发送协作信号: {signal_type.value}")
    
    async def _wait_for_signal(
        self, 
        signal_type: CollaborationSignalType, 
        timeout: float = 10.0
    ) -> Optional[Dict[str, Any]]:
        """等待特定类型的协作信号"""
        
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            try:
                signal = await asyncio.wait_for(
                    self.collaboration_signals.get(),
                    timeout=1.0
                )
                
                if signal["type"] == signal_type.value:
                    return signal
                else:
                    # 将不匹配的信号放回队列
                    await self.collaboration_signals.put(signal)
                    
            except asyncio.TimeoutError:
                continue
        
        return None
    
    async def _handle_collaboration_signal(self, state: ConversationState, signal: Dict[str, Any]):
        """处理协作信号"""
        
        signal_type = signal["type"]
        data = signal["data"]
        
        if signal_type == CollaborationSignalType.RISK_ALERT.value:
            # 处理风险预警
            state = add_stream_event(
                state, "risk_alert",
                f"⚠️ 风险预警: {data.get('risks', [{}])[0].get('description', '检测到风险')}",
                "scoring_agent"
            )
            
        elif signal_type == CollaborationSignalType.SCORING_DISPLAY_READY.value:
            # 处理评分展示就绪
            state = add_stream_event(
                state, "scoring_ready",
                "📊 评分分析完成，准备展示结果",
                "scoring_agent"
            )
            
        elif signal_type == CollaborationSignalType.VALIDATION_GAP_DETECTED.value:
            # 处理验证缺口检测
            state = add_stream_event(
                state, "validation_gap",
                f"🔍 检测到验证缺口: {data.get('gap_description', '')}",
                "scoring_agent"
            )
    
    def _integrate_collaboration_results(
        self, 
        state: ConversationState, 
        guidance_result: Any, 
        scoring_result: Any
    ) -> ConversationState:
        """整合协作结果"""
        
        # 处理异常结果
        if isinstance(guidance_result, Exception):
            logger.error(f"引导智能体执行异常: {guidance_result}")
            guidance_result = {"success": False, "error": str(guidance_result)}
        
        if isinstance(scoring_result, Exception):
            logger.error(f"评分智能体执行异常: {scoring_result}")
            scoring_result = {"success": False, "error": str(scoring_result)}
        
        # 整合结果到状态
        if isinstance(guidance_result, dict):
            state["agent_results"]["entrepreneurship_guidance"] = guidance_result
        
        if isinstance(scoring_result, dict):
            state["agent_results"]["scoring_analysis"] = scoring_result
        
        # 创建协作摘要
        collaboration_summary = {
            "mode": state.get("collaboration_mode", "parallel"),
            "guidance_success": guidance_result.get("success", False) if isinstance(guidance_result, dict) else False,
            "scoring_success": scoring_result.get("success", False) if isinstance(scoring_result, dict) else False,
            "signals_exchanged": len(state.get("collaboration_signals", [])),
            "collaboration_completed_at": datetime.now().isoformat()
        }
        
        state["collaboration_summary"] = collaboration_summary
        
        # 发送协作完成事件
        state = add_stream_event(
            state, "collaboration_complete",
            "✅ 双智能体协作完成",
            "collaboration_coordinator"
        )
        
        return update_state_timestamp(state)
    
    async def _execute_sequential_collaboration(self, state: ConversationState) -> ConversationState:
        """顺序协作模式（兼容现有框架）"""
        
        # 先执行引导智能体
        guidance_result = await self._run_guidance_agent_with_collaboration(state)
        state["agent_results"]["entrepreneurship_guidance"] = guidance_result
        
        # 再执行评分智能体
        scoring_result = await self._run_scoring_agent_with_collaboration(state)
        state["agent_results"]["scoring_analysis"] = scoring_result
        
        return state
    
    async def _execute_interactive_collaboration(self, state: ConversationState) -> ConversationState:
        """交互协作模式（高级功能）"""
        
        # TODO: 实现更复杂的交互协作逻辑
        # 包括实时对话干预、动态策略调整等
        
        return await self._execute_parallel_collaboration(state)


# 全局协作框架实例
dual_agent_collaboration = DualAgentCollaborationFramework()