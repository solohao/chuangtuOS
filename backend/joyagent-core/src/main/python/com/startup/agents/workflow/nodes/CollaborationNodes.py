#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双智能体协作节点实现
支持创业引导智能体和评分智能体的协作
"""

import asyncio
import time
from typing import Dict, Any, List, Optional
from loguru import logger
from datetime import datetime

from ..ConversationState import (
    ConversationState, 
    add_collaboration_signal, 
    get_unprocessed_signals,
    mark_signal_processed,
    update_agent_state,
    mark_agent_completed,
    update_state_timestamp,
    add_stream_event
)


class CollaborationNodes:
    """双智能体协作节点集合"""
    
    def __init__(self):
        # 协作信号处理器映射
        self.signal_handlers = {
            "hypothesis_formed": self._handle_hypothesis_formed,
            "validation_started": self._handle_validation_started,
            "validation_completed": self._handle_validation_completed,
            "risk_alert": self._handle_risk_alert,
            "scoring_display_ready": self._handle_scoring_ready,
            "user_confusion_detected": self._handle_user_confusion,
            "learning_extracted": self._handle_learning_extracted
        }
        
        # 协作模式配置
        self.collaboration_modes = {
            "sequential": self._sequential_collaboration,
            "parallel": self._parallel_collaboration,
            "interactive": self._interactive_collaboration
        }
    
    async def entrepreneurship_guidance_node(self, state: ConversationState) -> ConversationState:
        """创业引导智能体节点"""
        logger.info(f"[{state['request_id']}] 执行创业引导智能体")
        
        state["current_agent"] = "entrepreneurship_guidance_agent"
        
        try:
            # 导入创业引导智能体V2
            from ...agents_v2.GuidanceAgentV2 import GuidanceAgentV2
            
            # 创建智能体实例
            guidance_agent = GuidanceAgentV2()
            
            # V2智能体适配：从状态中提取用户输入
            user_input = state.get("user_query", "") or state.get("query", "")
            session_id = state.get("session_id", f"workflow_{int(time.time())}")
            
            # 执行V2智能体（收集流式结果）
            result_content = ""
            async for event in guidance_agent.chat_stream(user_input, session_id):
                if event.get("type") == "stream_complete":
                    result_content = event.get("final_content", "")
                    break
            
            # 构造兼容的结果格式
            result = {
                "success": bool(result_content),
                "result": {"content": result_content, "analysis": result_content},
                "agent": guidance_agent.name
            }
            
            # 更新状态
            state["agent_results"]["entrepreneurship_guidance_agent"] = result
            state = update_agent_state(state, "entrepreneurship_guidance_agent", result)
            
            # 将智能体标记为已完成
            state = mark_agent_completed(state, "entrepreneurship_guidance")
            
            # 发送协作信号
            if result.get("success"):
                state = add_collaboration_signal(
                    state, "validation_completed", 
                    {"hypotheses": result.get("hypothesis_layers", {}), "startup_type": result.get("startup_type")},
                    "entrepreneurship_guidance_agent", "scoring_agent"
                )
            
            logger.info(f"[{state['request_id']}] 创业引导智能体执行完成")
            
        except Exception as e:
            logger.error(f"[{state['request_id']}] 创业引导智能体执行失败: {e}")
            state["agent_results"]["entrepreneurship_guidance_agent"] = {
                "success": False,
                "error": str(e)
            }
        
        return update_state_timestamp(state)
    
    async def scoring_analysis_node(self, state: ConversationState) -> ConversationState:
        """评分智能体节点"""
        logger.info(f"[{state['request_id']}] 执行评分智能体")
        
        state["current_agent"] = "scoring_agent"
        
        try:
            # 导入评分智能体
            from ...ScoringAgent import ScoringAgent
            
            # 创建智能体实例
            scoring_agent = ScoringAgent()
            
            # 从状态中提取参数
            parameters = scoring_agent.extract_parameters_from_state(state)
            
            # 执行智能体
            result = await scoring_agent.execute(parameters)
            
            # 更新状态
            state["agent_results"]["scoring_agent"] = result
            state = update_agent_state(state, "scoring_agent", result)
            
            # 将智能体标记为已完成
            state = mark_agent_completed(state, "scoring_analysis")
            
            # 发送协作信号
            if result.get("success") and result.get("critical_risks"):
                state = add_collaboration_signal(
                    state, "risk_alert",
                    {"risks": result["critical_risks"], "urgency": "high"},
                    "scoring_agent", "entrepreneurship_guidance_agent"
                )
            
            logger.info(f"[{state['request_id']}] 评分智能体执行完成")
            
        except Exception as e:
            logger.error(f"[{state['request_id']}] 评分智能体执行失败: {e}")
            state["agent_results"]["scoring_agent"] = {
                "success": False,
                "error": str(e)
            }
        
        return update_state_timestamp(state)
    
    async def collaboration_coordinator_node(self, state: ConversationState) -> ConversationState:
        """协作协调器节点"""
        logger.info(f"[{state['request_id']}] 执行协作协调")
        
        state["current_agent"] = "collaboration_coordinator"
        
        try:
            # 处理未处理的协作信号
            unprocessed_signals = get_unprocessed_signals(state)
            
            for signal in unprocessed_signals:
                await self._process_collaboration_signal(state, signal)
                state = mark_signal_processed(state, signal["timestamp"])
            
            # 生成协作摘要
            collaboration_summary = self._generate_collaboration_summary(state)
            state["collaboration_summary"] = collaboration_summary
            
            # 发送协作完成事件
            state = add_stream_event(
                state, "collaboration_complete",
                "✅ 双智能体协作完成",
                "collaboration_coordinator"
            )
            
            logger.info(f"[{state['request_id']}] 协作协调完成")
            
        except Exception as e:
            logger.error(f"[{state['request_id']}] 协作协调失败: {e}")
            state = add_stream_event(
                state, "error",
                f"协作协调失败: {str(e)}",
                "collaboration_coordinator"
            )
        
        return update_state_timestamp(state)

    async def dual_agent_collaboration_node(self, state: ConversationState) -> ConversationState:
        """双智能体协作执行节点"""
        logger.info(f"[{state['request_id']}] 开始双智能体协作")
        
        state["current_agent"] = "dual_agent_collaboration"
        state["workflow_stage"] = "collaboration"
        
        # 发送协作开始事件
        if state["is_streaming"]:
            state = add_stream_event(
                state, 
                "collaboration_start", 
                "🤝 启动双智能体协作模式", 
                "collaboration_coordinator"
            )
        
        try:
            # 根据协作模式执行不同的协作策略
            collaboration_mode = state.get("collaboration_mode", "parallel")
            collaboration_handler = self.collaboration_modes.get(
                collaboration_mode, 
                self._parallel_collaboration
            )
            
            # 执行协作
            state = await collaboration_handler(state)
            
            logger.info(f"[{state['request_id']}] 双智能体协作完成")
            
        except Exception as e:
            logger.error(f"[{state['request_id']}] 双智能体协作失败: {e}")
            state = add_stream_event(
                state, 
                "collaboration_error", 
                f"协作过程中出现错误: {str(e)}", 
                "collaboration_coordinator"
            )
        
        return update_state_timestamp(state)

    
    # ==================== 协作模式实现 ====================
    
    async def _sequential_collaboration(self, state: ConversationState) -> ConversationState:
        """顺序协作模式"""
        logger.info("执行顺序协作模式")
        
        # 先执行创业引导智能体
        state = add_stream_event(
            state, 
            "progress", 
            "🎯 创业引导智能体分析中...", 
            "entrepreneurship_guidance_agent"
        )
        
        # 模拟创业引导智能体执行
        guidance_result = await self._execute_guidance_agent(state)
        state = update_agent_state(state, "entrepreneurship_guidance_agent", guidance_result)
        
        # 发送完成信号给评分智能体
        state = add_collaboration_signal(
            state,
            "validation_completed",
            guidance_result,
            "entrepreneurship_guidance_agent",
            "scoring_agent"
        )
        
        # 再执行评分智能体
        state = add_stream_event(
            state, 
            "progress", 
            "📊 评分智能体分析中...", 
            "scoring_agent"
        )
        
        scoring_result = await self._execute_scoring_agent(state)
        state = update_agent_state(state, "scoring_agent", scoring_result)
        
        return state
    
    async def _parallel_collaboration(self, state: ConversationState) -> ConversationState:
        """并行协作模式"""
        logger.info("执行并行协作模式")
        
        # 发送并行执行开始事件
        state = add_stream_event(
            state,
            "progress",
            "🔄 双智能体并行分析中...",
            "collaboration_coordinator"
        )
        
        # 创建并行任务
        guidance_task = asyncio.create_task(self._execute_guidance_agent(state))
        scoring_task = asyncio.create_task(self._execute_scoring_agent(state))
        
        # 等待两个智能体完成
        guidance_result, scoring_result = await asyncio.gather(
            guidance_task, 
            scoring_task,
            return_exceptions=True
        )
        
        # 处理结果
        if not isinstance(guidance_result, Exception):
            state = update_agent_state(state, "entrepreneurship_guidance_agent", guidance_result)
        else:
            logger.error(f"创业引导智能体执行失败: {guidance_result}")
        
        if not isinstance(scoring_result, Exception):
            state = update_agent_state(state, "scoring_agent", scoring_result)
        else:
            logger.error(f"评分智能体执行失败: {scoring_result}")
        
        return state
    
    async def _interactive_collaboration(self, state: ConversationState) -> ConversationState:
        """交互协作模式"""
        logger.info("执行交互协作模式")
        
        # 启动创业引导智能体
        guidance_task = asyncio.create_task(self._execute_guidance_agent_interactive(state))
        
        # 启动评分智能体监控
        scoring_task = asyncio.create_task(self._execute_scoring_agent_monitor(state))
        
        # 处理实时协作信号
        coordination_task = asyncio.create_task(self._handle_real_time_coordination(state))
        
        # 等待协作完成
        await asyncio.gather(guidance_task, scoring_task, coordination_task)
        
        return state
    
    # ==================== 智能体执行方法 ====================
    
    async def _execute_guidance_agent(self, state: ConversationState) -> Dict[str, Any]:
        """执行创业引导智能体"""
        try:
            # 导入创业引导智能体V2
            from ...agents_v2.GuidanceAgentV2 import GuidanceAgentV2
            
            guidance_agent = GuidanceAgentV2()
            
            # V2智能体适配：执行对话流
            user_input = state.get("user_query", "") or state.get("query", "")
            session_id = state.get("session_id", f"workflow_{int(time.time())}")
            
            result_content = ""
            async for event in guidance_agent.chat_stream(user_input, session_id):
                if event.get("type") == "stream_complete":
                    result_content = event.get("final_content", "")
                    break
            
            # 构造兼容的结果格式
            agent_result = {
                "success": bool(result_content),
                "result": {"content": result_content, "analysis": result_content}
            }
            
            if agent_result.get("success", False):
                return {
                    "status": "completed",
                    "result": agent_result.get("result", {}),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "error": agent_result.get("error", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
            
        except Exception as e:
            logger.error(f"创业引导智能体执行失败: {e}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _execute_scoring_agent(self, state: ConversationState) -> Dict[str, Any]:
        """执行评分智能体"""
        try:
            # 导入评分智能体
            from ...ScoringAgent import ScoringAgent
            
            scoring_agent = ScoringAgent()
            
            # 执行智能体节点
            updated_state = await scoring_agent.execute_node(state)
            
            # 提取结果
            agent_result = updated_state.get("agent_results", {}).get("scoring_agent", {})
            
            if agent_result.get("success", False):
                return {
                    "status": "completed",
                    "result": agent_result.get("result", {}),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "error": agent_result.get("error", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
            
        except Exception as e:
            logger.error(f"评分智能体执行失败: {e}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _execute_guidance_agent_interactive(self, state: ConversationState) -> Dict[str, Any]:
        """交互模式下执行创业引导智能体"""
        # 实现交互式执行逻辑
        return await self._execute_guidance_agent(state)
    
    async def _execute_scoring_agent_monitor(self, state: ConversationState) -> Dict[str, Any]:
        """监控模式下执行评分智能体"""
        # 实现监控式执行逻辑
        return await self._execute_scoring_agent(state)
    
    async def _handle_real_time_coordination(self, state: ConversationState):
        """处理实时协作协调"""
        # 实现实时协调逻辑
        pass
    
    # ==================== 协作信号处理方法 ====================
    
    async def _process_collaboration_signals(self, state: ConversationState) -> ConversationState:
        """处理协作信号"""
        unprocessed_signals = get_unprocessed_signals(state)
        
        for signal in unprocessed_signals:
            try:
                signal_type = signal["type"]
                handler = self.signal_handlers.get(signal_type)
                
                if handler:
                    state = await handler(state, signal)
                    state = mark_signal_processed(state, signal["timestamp"])
                    
                    logger.info(f"处理协作信号: {signal_type}")
                else:
                    logger.warning(f"未找到信号处理器: {signal_type}")
                    
            except Exception as e:
                logger.error(f"处理协作信号失败: {e}")
        
        return state
    
    async def _handle_hypothesis_formed(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理假设形成信号"""
        hypothesis_data = signal["data"]
        
        # 通知评分智能体新假设已形成
        state = add_stream_event(
            state,
            "hypothesis_notification",
            f"新假设已形成: {hypothesis_data.get('hypothesis_type', '未知类型')}",
            "scoring_agent"
        )
        
        # 更新协作状态
        if "hypotheses" not in state["guidance_state"]:
            state["guidance_state"]["hypotheses"] = {}
        
        hypothesis_id = hypothesis_data.get("hypothesis_id", "")
        if hypothesis_id:
            state["guidance_state"]["hypotheses"][hypothesis_id] = hypothesis_data
        
        return state
    
    async def _handle_validation_started(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理验证开始信号"""
        validation_data = signal["data"]
        
        # 通知评分智能体验证已开始
        state = add_stream_event(
            state,
            "validation_start_notification",
            f"开始验证: {validation_data.get('hypothesis_id', '未知假设')}",
            "scoring_agent"
        )
        
        return state
    
    async def _handle_validation_completed(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理验证完成信号"""
        validation_result = signal["data"]
        
        # 通知评分智能体验证已完成
        state = add_stream_event(
            state,
            "validation_complete_notification",
            {
                "hypothesis_id": validation_result.get("hypothesis_id", ""),
                "validation_result": validation_result.get("result", {}),
                "quality_score": validation_result.get("quality_score", 0)
            },
            "scoring_agent"
        )
        
        return state
    
    async def _handle_risk_alert(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理风险预警信号"""
        risk_data = signal["data"]
        
        # 向用户发送风险预警
        state = add_stream_event(
            state,
            "risk_alert",
            {
                "risk_type": risk_data.get("risk_type", "未知风险"),
                "level": risk_data.get("level", "medium"),
                "description": risk_data.get("description", ""),
                "mitigation": risk_data.get("mitigation", "")
            },
            "collaboration_coordinator"
        )
        
        # 通知创业引导智能体调整策略
        state = add_collaboration_signal(
            state,
            "strategy_adjustment_needed",
            risk_data,
            "scoring_agent",
            "entrepreneurship_guidance_agent"
        )
        
        return state
    
    async def _handle_scoring_ready(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理评分展示就绪信号"""
        scoring_data = signal["data"]
        
        # 检查展示时机
        display_decision = await self._determine_display_timing(state)
        
        if display_decision["should_display"]:
            state = add_stream_event(
                state,
                "scoring_display",
                {
                    "scores": scoring_data.get("scores", {}),
                    "overall_score": scoring_data.get("overall_score", 0),
                    "confidence": scoring_data.get("confidence", "medium"),
                    "recommendations": scoring_data.get("recommendations", [])
                },
                "scoring_agent"
            )
        
        return state
    
    async def _handle_user_confusion(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理用户困惑信号"""
        confusion_data = signal["data"]
        
        # 调整对话策略
        state = add_stream_event(
            state,
            "strategy_adjustment",
            {
                "reason": "user_confusion_detected",
                "adjustment": "simplify_explanation",
                "context": confusion_data.get("context", "")
            },
            "entrepreneurship_guidance_agent"
        )
        
        return state
    
    async def _handle_learning_extracted(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理学习提取信号"""
        learning_data = signal["data"]
        
        # 更新协作摘要
        if "collaboration_summary" not in state:
            state["collaboration_summary"] = {}
        
        state["collaboration_summary"]["learning_insights"] = learning_data.get("insights", [])
        state["collaboration_summary"]["validated_hypotheses"] = learning_data.get("validated", [])
        state["collaboration_summary"]["invalidated_hypotheses"] = learning_data.get("invalidated", [])
        
        return state
    
    # ==================== 状态同步和展示协调 ====================
    
    async def _sync_agent_states(self, state: ConversationState) -> ConversationState:
        """同步智能体状态"""
        try:
            guidance_state = state.get("guidance_state", {})
            scoring_state = state.get("scoring_state", {})
            
            # 检测状态冲突
            conflicts = self._detect_state_conflicts(guidance_state, scoring_state)
            
            if conflicts:
                logger.warning(f"检测到状态冲突: {len(conflicts)}个")
                state = await self._resolve_state_conflicts(state, conflicts)
            
            # 同步假设状态
            if "hypotheses" in guidance_state and "hypothesis_scores" in scoring_state:
                state = self._sync_hypothesis_states(state, guidance_state["hypotheses"], scoring_state["hypothesis_scores"])
            
        except Exception as e:
            logger.error(f"状态同步失败: {e}")
        
        return state
    
    def _detect_state_conflicts(self, guidance_state: Dict[str, Any], scoring_state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """检测状态冲突"""
        conflicts = []
        
        # 检查假设版本冲突
        guidance_hypotheses = guidance_state.get("hypotheses", {})
        scoring_hypotheses = scoring_state.get("hypothesis_scores", {})
        
        for hypothesis_id in guidance_hypotheses:
            if hypothesis_id in scoring_hypotheses:
                guidance_version = guidance_hypotheses[hypothesis_id].get("version", 0)
                scoring_version = scoring_hypotheses[hypothesis_id].get("version", 0)
                
                if guidance_version != scoring_version:
                    conflicts.append({
                        "type": "version_conflict",
                        "hypothesis_id": hypothesis_id,
                        "guidance_version": guidance_version,
                        "scoring_version": scoring_version
                    })
        
        return conflicts
    
    async def _resolve_state_conflicts(self, state: ConversationState, conflicts: List[Dict[str, Any]]) -> ConversationState:
        """解决状态冲突"""
        for conflict in conflicts:
            if conflict["type"] == "version_conflict":
                # 使用最新版本解决冲突
                hypothesis_id = conflict["hypothesis_id"]
                guidance_version = conflict["guidance_version"]
                scoring_version = conflict["scoring_version"]
                
                if guidance_version > scoring_version:
                    # 更新评分智能体状态
                    guidance_hypothesis = state["guidance_state"]["hypotheses"][hypothesis_id]
                    state["scoring_state"]["hypothesis_scores"][hypothesis_id] = {
                        "version": guidance_version,
                        "needs_rescoring": True,
                        "source": "guidance_agent"
                    }
                else:
                    # 更新创业引导智能体状态
                    scoring_hypothesis = state["scoring_state"]["hypothesis_scores"][hypothesis_id]
                    state["guidance_state"]["hypotheses"][hypothesis_id].update({
                        "version": scoring_version,
                        "score_data": scoring_hypothesis
                    })
        
        return state
    
    def _sync_hypothesis_states(self, state: ConversationState, guidance_hypotheses: Dict[str, Any], scoring_hypotheses: Dict[str, Any]) -> ConversationState:
        """同步假设状态"""
        # 确保两个智能体的假设状态保持一致
        for hypothesis_id, hypothesis_data in guidance_hypotheses.items():
            if hypothesis_id not in scoring_hypotheses:
                # 评分智能体缺少该假设，添加待评分标记
                scoring_hypotheses[hypothesis_id] = {
                    "needs_scoring": True,
                    "hypothesis_data": hypothesis_data,
                    "version": hypothesis_data.get("version", 1)
                }
        
        return state
    
    async def _determine_display_timing(self, state: ConversationState) -> Dict[str, Any]:
        """确定展示时机"""
        try:
            # 评估评分就绪度
            scoring_readiness = self._assess_scoring_readiness(state)
            
            # 评估用户接受度
            user_readiness = self._assess_user_readiness(state)
            
            # 协作决策
            if (scoring_readiness["completeness"] > 0.4 and 
                user_readiness["receptive"] and
                not user_readiness["in_deep_exploration"]):
                
                return {
                    "should_display": True,
                    "display_strategy": "comprehensive_scoring",
                    "timing": "immediate",
                    "content": {
                        "scores": state.get("scoring_state", {}).get("hypothesis_scores", {}),
                        "overall_assessment": scoring_readiness["overall_score"]
                    }
                }
            
            elif scoring_readiness.get("has_critical_risks", False):
                return {
                    "should_display": True,
                    "display_strategy": "risk_alert",
                    "timing": "immediate",
                    "content": {
                        "risks": state.get("scoring_state", {}).get("risk_alerts", [])
                    }
                }
            
            return {
                "should_display": False,
                "reason": "waiting_for_better_timing",
                "next_check_trigger": "validation_milestone"
            }
            
        except Exception as e:
            logger.error(f"展示时机判断失败: {e}")
            return {
                "should_display": False,
                "reason": "error_in_assessment",
                "error": str(e)
            }
    
    def _assess_scoring_readiness(self, state: ConversationState) -> Dict[str, Any]:
        """评估评分就绪度"""
        scoring_state = state.get("scoring_state", {})
        hypothesis_scores = scoring_state.get("hypothesis_scores", {})
        
        if not hypothesis_scores:
            return {
                "completeness": 0.0,
                "overall_score": 0,
                "has_critical_risks": False
            }
        
        # 计算完整度
        total_hypotheses = len(hypothesis_scores)
        scored_hypotheses = sum(1 for h in hypothesis_scores.values() if "score" in h)
        completeness = scored_hypotheses / total_hypotheses if total_hypotheses > 0 else 0.0
        
        # 计算总体评分
        scores = [h.get("score", 0) for h in hypothesis_scores.values() if "score" in h]
        overall_score = sum(scores) / len(scores) if scores else 0
        
        # 检查关键风险
        risk_alerts = scoring_state.get("risk_alerts", [])
        has_critical_risks = any(alert.get("level") == "high" for alert in risk_alerts)
        
        return {
            "completeness": completeness,
            "overall_score": overall_score,
            "has_critical_risks": has_critical_risks,
            "scored_count": scored_hypotheses,
            "total_count": total_hypotheses
        }
    
    def _assess_user_readiness(self, state: ConversationState) -> Dict[str, Any]:
        """评估用户接受度"""
        # 基于对话历史和当前状态评估用户是否准备接收反馈
        conversation_history = state.get("conversation_history", [])
        
        # 简单的启发式规则
        recent_messages = conversation_history[-3:] if len(conversation_history) >= 3 else conversation_history
        
        # 检查用户是否在深度探索中
        in_deep_exploration = any(
            len(msg.get("content", "")) > 200 
            for msg in recent_messages 
            if msg.get("role") == "user"
        )
        
        # 检查用户是否表现出接受反馈的意愿
        receptive_keywords = ["评估", "分析", "建议", "意见", "反馈", "评分"]
        receptive = any(
            any(keyword in msg.get("content", "") for keyword in receptive_keywords)
            for msg in recent_messages
            if msg.get("role") == "user"
        )
        
        return {
            "receptive": receptive,
            "in_deep_exploration": in_deep_exploration,
            "recent_activity": len(recent_messages)
        }
    
    def _generate_collaboration_summary(self, state: ConversationState) -> Dict[str, Any]:
        """生成协作摘要"""
        agent_results = state.get("agent_results", {})
        collaboration_signals = state.get("collaboration_signals", [])
        
        guidance_result = agent_results.get("entrepreneurship_guidance_agent", {})
        scoring_result = agent_results.get("scoring_agent", {})
        
        summary = {
            "collaboration_mode": state.get("collaboration_mode", "sequential"),
            "guidance_success": guidance_result.get("success", False),
            "scoring_success": scoring_result.get("success", False),
            "signals_exchanged": len(collaboration_signals),
            "collaboration_completed_at": datetime.now().isoformat(),
            "key_insights": [],
            "next_steps": []
        }
        
        # 提取关键洞察
        if guidance_result.get("success"):
            summary["key_insights"].extend(guidance_result.get("key_insights", []))
        
        if scoring_result.get("success"):
            recommendations = scoring_result.get("recommendations", [])
            summary["key_insights"].extend([rec.get("title", "") for rec in recommendations[:3]])
        
        # 提取下一步建议
        if guidance_result.get("next_steps"):
            summary["next_steps"].extend(guidance_result["next_steps"])
        
        return summary
    
    async def _process_collaboration_signal(self, state: ConversationState, signal: Dict[str, Any]) -> ConversationState:
        """处理单个协作信号"""
        signal_type = signal.get("signal_type", signal.get("type", ""))
        
        if signal_type in self.signal_handlers:
            handler = self.signal_handlers[signal_type]
            try:
                state = await handler(state, signal)
                logger.debug(f"成功处理协作信号: {signal_type}")
            except Exception as e:
                logger.error(f"处理协作信号失败 {signal_type}: {e}")
        else:
            logger.warning(f"未找到信号处理器: {signal_type}")
        
        return state