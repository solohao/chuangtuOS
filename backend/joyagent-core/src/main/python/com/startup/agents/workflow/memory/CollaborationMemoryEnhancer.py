#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双智能体协作记忆增强器
专门处理创业引导智能体和评分智能体的协作记忆
"""

import asyncio
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from loguru import logger

from ..ConversationState import (
    ConversationState,
    remember_collaboration_outcome,
    remember_hypothesis_validation,
    remember_user_preference,
    add_to_working_memory,
    add_to_short_term_memory,
    update_state_timestamp
)


class CollaborationMemoryEnhancer:
    """双智能体协作记忆增强器"""
    
    def __init__(self):
        # 协作效果评估权重
        self.collaboration_weights = {
            "user_satisfaction": 0.3,      # 用户满意度
            "hypothesis_coverage": 0.25,   # 假设覆盖度
            "validation_quality": 0.2,     # 验证质量
            "learning_efficiency": 0.15,   # 学习效率
            "time_efficiency": 0.1         # 时间效率
        }
        
        # 假设验证质量评估标准
        self.validation_quality_criteria = {
            "evidence_strength": 0.3,      # 证据强度
            "method_rigor": 0.25,          # 方法严谨性
            "sample_adequacy": 0.2,        # 样本充分性
            "bias_control": 0.15,          # 偏见控制
            "reproducibility": 0.1         # 可重现性
        }
    
    async def enhance_collaboration_memory(self, state: ConversationState) -> ConversationState:
        """增强协作记忆"""
        logger.info(f"[{state['session_id']}] 开始协作记忆增强")
        
        try:
            # 1. 记忆协作模式和效果
            state = await self._remember_collaboration_patterns(state)
            
            # 2. 记忆假设验证历史
            state = await self._remember_hypothesis_validation_history(state)
            
            # 3. 记忆用户指导偏好
            state = await self._remember_user_guidance_preferences(state)
            
            # 4. 记忆智能体协作信号模式
            state = await self._remember_collaboration_signal_patterns(state)
            
            # 5. 记忆展示时机偏好
            state = await self._remember_display_timing_preferences(state)
            
            logger.info(f"[{state['session_id']}] 协作记忆增强完成")
            
        except Exception as e:
            logger.error(f"协作记忆增强失败: {e}")
        
        return update_state_timestamp(state)
    
    async def _remember_collaboration_patterns(self, state: ConversationState) -> ConversationState:
        """记忆协作模式和效果"""
        collaboration_mode = state.get("collaboration_mode", "sequential")
        project_type = state.get("project_type", "unknown")
        
        # 评估协作效果
        collaboration_effectiveness = await self._evaluate_collaboration_effectiveness(state)
        
        # 构建协作结果数据
        outcome_metrics = {
            "success": collaboration_effectiveness["overall_score"] > 0.6,
            "effectiveness_score": collaboration_effectiveness["overall_score"],
            "user_satisfaction": collaboration_effectiveness.get("user_satisfaction", 0.5),
            "hypothesis_coverage": collaboration_effectiveness.get("hypothesis_coverage", 0.5),
            "validation_quality": collaboration_effectiveness.get("validation_quality", 0.5),
            "learning_efficiency": collaboration_effectiveness.get("learning_efficiency", 0.5),
            "time_efficiency": collaboration_effectiveness.get("time_efficiency", 0.5),
            "session_duration": self._calculate_session_duration(state),
            "signals_processed": len(state.get("collaboration_signals", [])),
            "timestamp": datetime.now().isoformat()
        }
        
        # 记忆协作结果
        state = remember_collaboration_outcome(
            state, collaboration_mode, project_type, outcome_metrics
        )
        
        # 添加到工作记忆以便后续分析
        state = add_to_working_memory(
            state,
            f"collaboration_outcome_{state['session_id']}",
            {
                "collaboration_outcome": outcome_metrics,
                "collaboration_mode": collaboration_mode,
                "project_type": project_type
            },
            priority="high"
        )
        
        return state
    
    async def _evaluate_collaboration_effectiveness(self, state: ConversationState) -> Dict[str, float]:
        """评估协作效果"""
        effectiveness = {}
        weights = self.collaboration_weights
        
        # 用户满意度评估
        user_satisfaction = await self._assess_user_satisfaction(state)
        effectiveness["user_satisfaction"] = user_satisfaction
        
        # 假设覆盖度评估
        hypothesis_coverage = await self._assess_hypothesis_coverage(state)
        effectiveness["hypothesis_coverage"] = hypothesis_coverage
        
        # 验证质量评估
        validation_quality = await self._assess_validation_quality(state)
        effectiveness["validation_quality"] = validation_quality
        
        # 学习效率评估
        learning_efficiency = await self._assess_learning_efficiency(state)
        effectiveness["learning_efficiency"] = learning_efficiency
        
        # 时间效率评估
        time_efficiency = await self._assess_time_efficiency(state)
        effectiveness["time_efficiency"] = time_efficiency
        
        # 计算综合评分
        overall_score = sum(
            effectiveness[metric] * weight 
            for metric, weight in weights.items()
        )
        effectiveness["overall_score"] = overall_score
        
        return effectiveness
    
    async def _assess_user_satisfaction(self, state: ConversationState) -> float:
        """评估用户满意度"""
        # 基于用户交互模式评估
        conversation_history = state.get("conversation_history", [])
        
        if not conversation_history:
            return 0.5  # 默认中等满意度
        
        # 分析用户消息的情感倾向和参与度
        user_messages = [
            msg for msg in conversation_history 
            if msg.get("role") == "user"
        ]
        
        if not user_messages:
            return 0.5
        
        # 简单的启发式评估
        satisfaction_indicators = 0
        total_indicators = 0
        
        for msg in user_messages:
            content = msg.get("content", "").lower()
            total_indicators += 1
            
            # 积极指标
            positive_keywords = ["好", "不错", "有用", "帮助", "谢谢", "明白", "清楚"]
            negative_keywords = ["不好", "没用", "不明白", "困惑", "复杂", "难懂"]
            
            if any(keyword in content for keyword in positive_keywords):
                satisfaction_indicators += 1
            elif any(keyword in content for keyword in negative_keywords):
                satisfaction_indicators -= 0.5
        
        # 基于消息长度评估参与度
        avg_message_length = sum(len(msg.get("content", "")) for msg in user_messages) / len(user_messages)
        engagement_score = min(1.0, avg_message_length / 100)  # 100字符为满分
        
        # 综合评分
        if total_indicators > 0:
            sentiment_score = max(0.0, min(1.0, 0.5 + (satisfaction_indicators / total_indicators)))
        else:
            sentiment_score = 0.5
        
        return (sentiment_score * 0.7 + engagement_score * 0.3)
    
    async def _assess_hypothesis_coverage(self, state: ConversationState) -> float:
        """评估假设覆盖度"""
        guidance_state = state.get("guidance_state", {})
        hypotheses = guidance_state.get("hypotheses", {})
        
        if not hypotheses:
            return 0.0
        
        # 检查四个层次的假设覆盖
        expected_layers = ["need", "market", "business", "execution"]
        covered_layers = set()
        
        for hypothesis_id, hypothesis_data in hypotheses.items():
            hypothesis_type = hypothesis_data.get("hypothesis_type", "")
            if hypothesis_type in expected_layers:
                covered_layers.add(hypothesis_type)
        
        coverage_ratio = len(covered_layers) / len(expected_layers)
        
        # 检查每层假设的深度
        depth_scores = []
        for layer in covered_layers:
            layer_hypotheses = [
                h for h in hypotheses.values() 
                if h.get("hypothesis_type") == layer
            ]
            # 每层至少2个假设为满分
            depth_score = min(1.0, len(layer_hypotheses) / 2)
            depth_scores.append(depth_score)
        
        avg_depth = sum(depth_scores) / len(depth_scores) if depth_scores else 0.0
        
        return (coverage_ratio * 0.6 + avg_depth * 0.4)
    
    async def _assess_validation_quality(self, state: ConversationState) -> float:
        """评估验证质量"""
        hypothesis_memory = state.get("hypothesis_memory", {})
        validation_history = hypothesis_memory.get("validation_history", {})
        
        if not validation_history:
            return 0.5  # 默认中等质量
        
        quality_scores = []
        criteria = self.validation_quality_criteria
        
        for validation_key, validation_data in validation_history.items():
            instances = validation_data.get("instances", [])
            
            for instance in instances:
                if instance.get("session_id") == state["session_id"]:
                    # 评估该验证实例的质量
                    result = instance.get("result", {})
                    
                    quality_score = 0.0
                    
                    # 证据强度
                    evidence_strength = result.get("evidence_strength", 0.5)
                    quality_score += evidence_strength * criteria["evidence_strength"]
                    
                    # 方法严谨性
                    method_rigor = result.get("method_rigor", 0.5)
                    quality_score += method_rigor * criteria["method_rigor"]
                    
                    # 样本充分性
                    sample_adequacy = result.get("sample_adequacy", 0.5)
                    quality_score += sample_adequacy * criteria["sample_adequacy"]
                    
                    # 偏见控制
                    bias_control = result.get("bias_control", 0.5)
                    quality_score += bias_control * criteria["bias_control"]
                    
                    # 可重现性
                    reproducibility = result.get("reproducibility", 0.5)
                    quality_score += reproducibility * criteria["reproducibility"]
                    
                    quality_scores.append(quality_score)
        
        return sum(quality_scores) / len(quality_scores) if quality_scores else 0.5
    
    async def _assess_learning_efficiency(self, state: ConversationState) -> float:
        """评估学习效率"""
        learning_memory = state.get("learning_memory", {})
        
        # 检查是否有学习洞察
        insights_count = len(learning_memory.get("insights", []))
        validated_hypotheses = len(learning_memory.get("validated_hypotheses", []))
        invalidated_hypotheses = len(learning_memory.get("invalidated_hypotheses", []))
        
        # 基于学习成果数量评估
        total_learning_outcomes = insights_count + validated_hypotheses + invalidated_hypotheses
        
        # 基于会话时长评估效率
        session_duration = self._calculate_session_duration(state)
        if session_duration > 0:
            learning_rate = total_learning_outcomes / (session_duration / 60)  # 每分钟学习成果
            efficiency_score = min(1.0, learning_rate / 2)  # 每分钟2个学习成果为满分
        else:
            efficiency_score = 0.5
        
        return efficiency_score
    
    async def _assess_time_efficiency(self, state: ConversationState) -> float:
        """评估时间效率"""
        session_duration = self._calculate_session_duration(state)
        
        # 基于完成的任务数量评估时间效率
        completed_agents = len(state.get("completed_agents", []))
        processed_signals = len(state.get("collaboration_signals", []))
        
        if session_duration > 0:
            # 每分钟完成的任务数
            task_rate = (completed_agents + processed_signals / 5) / (session_duration / 60)
            efficiency_score = min(1.0, task_rate / 3)  # 每分钟3个任务为满分
        else:
            efficiency_score = 0.5
        
        return efficiency_score
    
    def _calculate_session_duration(self, state: ConversationState) -> float:
        """计算会话持续时间（分钟）"""
        created_at = state.get("created_at", "")
        updated_at = state.get("updated_at", "")
        
        if not created_at or not updated_at:
            return 0.0
        
        try:
            start_time = datetime.fromisoformat(created_at)
            end_time = datetime.fromisoformat(updated_at)
            duration = (end_time - start_time).total_seconds() / 60
            return max(0.0, duration)
        except:
            return 0.0    
  
  async def _remember_hypothesis_validation_history(self, state: ConversationState) -> ConversationState:
        """记忆假设验证历史"""
        guidance_state = state.get("guidance_state", {})
        scoring_state = state.get("scoring_state", {})
        
        hypotheses = guidance_state.get("hypotheses", {})
        hypothesis_scores = scoring_state.get("hypothesis_scores", {})
        
        # 记忆每个假设的验证过程
        for hypothesis_id, hypothesis_data in hypotheses.items():
            if hypothesis_data.get("status") == "validated":
                hypothesis_type = hypothesis_data.get("hypothesis_type", "unknown")
                validation_method = hypothesis_data.get("validation_method", "unknown")
                
                # 构建验证结果
                validation_result = {
                    "success": hypothesis_data.get("validation_result", {}).get("success", False),
                    "quality_score": hypothesis_data.get("validation_result", {}).get("quality_score", 0.5),
                    "evidence_strength": hypothesis_data.get("validation_result", {}).get("evidence_strength", 0.5),
                    "method_rigor": self._assess_method_rigor(validation_method),
                    "sample_adequacy": hypothesis_data.get("validation_result", {}).get("sample_adequacy", 0.5),
                    "bias_control": hypothesis_data.get("validation_result", {}).get("bias_control", 0.5),
                    "reproducibility": hypothesis_data.get("validation_result", {}).get("reproducibility", 0.5),
                    "validation_method": validation_method,
                    "hypothesis_type": hypothesis_type
                }
                
                # 记忆验证历史
                state = remember_hypothesis_validation(
                    state, hypothesis_id, hypothesis_type, validation_method, validation_result
                )
        
        return state
    
    def _assess_method_rigor(self, validation_method: str) -> float:
        """评估验证方法的严谨性"""
        rigor_scores = {
            "用户访谈": 0.9,
            "付费测试": 0.95,
            "原型测试": 0.85,
            "市场调研": 0.8,
            "专家评估": 0.75,
            "问卷调研": 0.7,
            "竞品分析": 0.7,
            "假设验证实验": 0.6
        }
        return rigor_scores.get(validation_method, 0.5)
    
    async def _remember_user_guidance_preferences(self, state: ConversationState) -> ConversationState:
        """记忆用户指导偏好"""
        # 分析用户对不同指导方式的反应
        conversation_history = state.get("conversation_history", [])
        
        # 识别指导方式和用户反应
        guidance_interactions = []
        
        for i, msg in enumerate(conversation_history):
            if msg.get("agent") in ["entrepreneurship_guidance_agent", "scoring_agent"]:
                # 查找用户的后续反应
                user_responses = []
                for j in range(i + 1, min(i + 4, len(conversation_history))):
                    if conversation_history[j].get("role") == "user":
                        user_responses.append(conversation_history[j])
                
                if user_responses:
                    guidance_style = self._identify_guidance_style(msg.get("content", ""))
                    user_reaction = self._analyze_user_reaction(user_responses)
                    
                    guidance_interactions.append({
                        "guidance_style": guidance_style,
                        "satisfaction_score": user_reaction["satisfaction"],
                        "engagement_level": user_reaction["engagement"],
                        "timestamp": msg.get("timestamp", "")
                    })
        
        # 记忆指导偏好
        if guidance_interactions:
            # 添加到工作记忆
            state = add_to_working_memory(
                state,
                f"user_guidance_interactions_{state['session_id']}",
                {"user_interaction": guidance_interactions[-1]},  # 最新的交互
                priority="normal"
            )
            
            # 分析偏好模式
            style_preferences = {}
            for interaction in guidance_interactions:
                style = interaction["guidance_style"]
                if style not in style_preferences:
                    style_preferences[style] = []
                style_preferences[style].append(interaction["satisfaction_score"])
            
            # 记忆最佳指导方式
            for style, scores in style_preferences.items():
                avg_satisfaction = sum(scores) / len(scores)
                state = remember_user_preference(
                    state,
                    f"guidance_style_{style}",
                    avg_satisfaction,
                    confidence=min(0.9, 0.5 + len(scores) * 0.1)
                )
        
        return state
    
    def _identify_guidance_style(self, content: str) -> str:
        """识别指导方式"""
        content_lower = content.lower()
        
        if any(keyword in content_lower for keyword in ["问题", "思考", "考虑"]):
            return "questioning"
        elif any(keyword in content_lower for keyword in ["建议", "推荐", "应该"]):
            return "advisory"
        elif any(keyword in content_lower for keyword in ["分析", "评估", "数据"]):
            return "analytical"
        elif any(keyword in content_lower for keyword in ["步骤", "方法", "如何"]):
            return "instructional"
        elif any(keyword in content_lower for keyword in ["风险", "注意", "警告"]):
            return "cautionary"
        else:
            return "general"
    
    def _analyze_user_reaction(self, user_responses: List[Dict[str, Any]]) -> Dict[str, float]:
        """分析用户反应"""
        if not user_responses:
            return {"satisfaction": 0.5, "engagement": 0.5}
        
        # 分析满意度
        satisfaction_indicators = 0
        total_messages = len(user_responses)
        
        for response in user_responses:
            content = response.get("content", "").lower()
            
            # 积极反应
            if any(keyword in content for keyword in ["好", "有用", "明白", "清楚", "谢谢"]):
                satisfaction_indicators += 1
            # 消极反应
            elif any(keyword in content for keyword in ["不好", "困惑", "不明白", "复杂"]):
                satisfaction_indicators -= 1
        
        satisfaction = max(0.0, min(1.0, 0.5 + satisfaction_indicators / (total_messages * 2)))
        
        # 分析参与度
        total_length = sum(len(response.get("content", "")) for response in user_responses)
        avg_length = total_length / total_messages if total_messages > 0 else 0
        engagement = min(1.0, avg_length / 100)  # 100字符为满分
        
        return {"satisfaction": satisfaction, "engagement": engagement}
    
    async def _remember_collaboration_signal_patterns(self, state: ConversationState) -> ConversationState:
        """记忆智能体协作信号模式"""
        collaboration_signals = state.get("collaboration_signals", [])
        
        if not collaboration_signals:
            return state
        
        # 分析信号模式
        signal_patterns = {}
        
        for signal in collaboration_signals:
            signal_type = signal.get("type", "unknown")
            source = signal.get("source", "unknown")
            target = signal.get("target", "unknown")
            processed = signal.get("processed", False)
            
            pattern_key = f"{source}_to_{target}_{signal_type}"
            
            if pattern_key not in signal_patterns:
                signal_patterns[pattern_key] = {
                    "total_count": 0,
                    "processed_count": 0,
                    "success_rate": 0.0
                }
            
            pattern = signal_patterns[pattern_key]
            pattern["total_count"] += 1
            if processed:
                pattern["processed_count"] += 1
            
            pattern["success_rate"] = pattern["processed_count"] / pattern["total_count"]
        
        # 记忆信号模式
        for pattern_key, pattern_data in signal_patterns.items():
            if pattern_data["total_count"] >= 2:  # 至少2次信号
                state = add_to_short_term_memory(
                    state,
                    {
                        "type": "collaboration_signal_pattern",
                        "pattern_key": pattern_key,
                        "pattern_data": pattern_data,
                        "session_id": state["session_id"]
                    }
                )
        
        return state
    
    async def _remember_display_timing_preferences(self, state: ConversationState) -> ConversationState:
        """记忆展示时机偏好"""
        stream_events = state.get("stream_events", [])
        
        # 查找评分展示事件
        display_events = [
            event for event in stream_events 
            if event.get("type") in ["scoring_display", "display_coordination"]
        ]
        
        if not display_events:
            return state
        
        # 分析展示时机和用户反应
        for event in display_events:
            display_timing = event.get("content", {}).get("timing", "unknown")
            display_strategy = event.get("content", {}).get("strategy", "unknown")
            
            # 查找用户后续反应
            event_time = event.get("timestamp", "")
            user_reaction = self._find_user_reaction_after_display(
                state, event_time
            )
            
            if user_reaction:
                # 记忆展示时机偏好
                preference_key = f"display_timing_{display_timing}_{display_strategy}"
                state = remember_user_preference(
                    state,
                    preference_key,
                    user_reaction["satisfaction"],
                    confidence=0.7
                )
        
        return state
    
    def _find_user_reaction_after_display(
        self, 
        state: ConversationState, 
        display_time: str
    ) -> Optional[Dict[str, float]]:
        """查找展示后的用户反应"""
        if not display_time:
            return None
        
        try:
            display_datetime = datetime.fromisoformat(display_time)
        except:
            return None
        
        conversation_history = state.get("conversation_history", [])
        
        # 查找展示后5分钟内的用户消息
        user_reactions = []
        for msg in conversation_history:
            if msg.get("role") == "user":
                try:
                    msg_time = datetime.fromisoformat(msg.get("timestamp", ""))
                    if display_datetime < msg_time < display_datetime + timedelta(minutes=5):
                        user_reactions.append(msg)
                except:
                    continue
        
        if user_reactions:
            return self._analyze_user_reaction(user_reactions)
        
        return None
    
    async def get_collaboration_insights(self, state: ConversationState) -> Dict[str, Any]:
        """获取协作洞察"""
        collaboration_memory = state.get("collaboration_memory", {})
        hypothesis_memory = state.get("hypothesis_memory", {})
        user_preferences = state.get("user_preferences", {})
        
        insights = {
            "collaboration_effectiveness": {},
            "validation_patterns": {},
            "user_preferences": {},
            "recommendations": []
        }
        
        # 协作效果洞察
        collaboration_outcomes = collaboration_memory.get("collaboration_outcomes", {})
        for outcome_key, outcome_data in collaboration_outcomes.items():
            if outcome_data["total_sessions"] >= 2:
                insights["collaboration_effectiveness"][outcome_key] = {
                    "success_rate": outcome_data["success_rate"],
                    "average_effectiveness": outcome_data["average_metrics"].get("effectiveness_score", 0.5),
                    "sample_size": outcome_data["total_sessions"],
                    "recommendation": "recommended" if outcome_data["success_rate"] > 0.7 else "needs_improvement"
                }
        
        # 验证模式洞察
        validation_history = hypothesis_memory.get("validation_history", {})
        for validation_key, validation_data in validation_history.items():
            if validation_data["total_validations"] >= 2:
                insights["validation_patterns"][validation_key] = {
                    "success_rate": validation_data["success_rate"],
                    "average_quality": validation_data["average_quality"],
                    "sample_size": validation_data["total_validations"],
                    "recommendation": self._get_validation_recommendation(
                        validation_data["success_rate"], 
                        validation_data["average_quality"]
                    )
                }
        
        # 用户偏好洞察
        for pref_key, pref_data in user_preferences.items():
            if pref_data["confidence"] > 0.6:
                insights["user_preferences"][pref_key] = {
                    "preference_value": pref_data["value"],
                    "confidence": pref_data["confidence"],
                    "evidence_count": pref_data["evidence_count"]
                }
        
        # 生成推荐
        insights["recommendations"] = await self._generate_collaboration_recommendations(insights)
        
        return insights
    
    def _get_validation_recommendation(self, success_rate: float, avg_quality: float) -> str:
        """获取验证方法推荐"""
        if success_rate > 0.8 and avg_quality > 0.7:
            return "highly_recommended"
        elif success_rate > 0.6 and avg_quality > 0.5:
            return "recommended"
        elif success_rate > 0.4:
            return "conditionally_recommended"
        else:
            return "not_recommended"
    
    async def _generate_collaboration_recommendations(self, insights: Dict[str, Any]) -> List[str]:
        """生成协作推荐"""
        recommendations = []
        
        # 基于协作效果推荐
        collaboration_effectiveness = insights.get("collaboration_effectiveness", {})
        best_collaboration = None
        best_score = 0.0
        
        for outcome_key, data in collaboration_effectiveness.items():
            if data["success_rate"] > best_score:
                best_score = data["success_rate"]
                best_collaboration = outcome_key
        
        if best_collaboration and best_score > 0.7:
            mode, project_type = best_collaboration.split("_", 1)
            recommendations.append(
                f"对于{project_type}类型项目，推荐使用{mode}协作模式（成功率：{best_score:.1%}）"
            )
        
        # 基于验证模式推荐
        validation_patterns = insights.get("validation_patterns", {})
        highly_recommended_methods = [
            key for key, data in validation_patterns.items()
            if data["recommendation"] == "highly_recommended"
        ]
        
        if highly_recommended_methods:
            recommendations.append(
                f"推荐使用以下验证方法：{', '.join(highly_recommended_methods[:3])}"
            )
        
        # 基于用户偏好推荐
        user_preferences = insights.get("user_preferences", {})
        preferred_guidance_styles = [
            key.replace("guidance_style_", "") for key, data in user_preferences.items()
            if key.startswith("guidance_style_") and data["preference_value"] > 0.7
        ]
        
        if preferred_guidance_styles:
            recommendations.append(
                f"用户偏好的指导方式：{', '.join(preferred_guidance_styles)}"
            )
        
        return recommendations