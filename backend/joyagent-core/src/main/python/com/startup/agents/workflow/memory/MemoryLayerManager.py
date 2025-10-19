#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
记忆层级管理器
管理多层次记忆系统的数据流转和优化
"""

import asyncio
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from loguru import logger

from ..ConversationState import (
    ConversationState,
    add_to_working_memory,
    get_from_working_memory,
    add_to_short_term_memory,
    promote_to_medium_term_memory,
    consolidate_to_long_term_memory,
    update_state_timestamp
)


class MemoryLayerManager:
    """记忆层级管理器"""
    
    def __init__(self):
        # 记忆策略配置
        self.memory_policies = self._init_memory_policies()
        
        # 重要性评估权重
        self.importance_weights = {
            "user_engagement": 0.3,      # 用户参与度
            "validation_success": 0.25,  # 验证成功率
            "collaboration_effect": 0.2, # 协作效果
            "learning_value": 0.15,      # 学习价值
            "frequency": 0.1             # 访问频率
        }
        
        # 记忆容量限制
        self.memory_limits = {
            "working_memory": 20,        # 工作记忆项目数
            "short_term_memory": 50,     # 短期记忆项目数
            "medium_term_sessions": 10,  # 中期记忆会话数
            "long_term_patterns": 100    # 长期记忆模式数
        }
    
    def _init_memory_policies(self) -> Dict[str, Dict[str, Any]]:
        """初始化记忆策略"""
        return {
            "promotion_to_medium": {
                "min_importance_score": 0.6,
                "min_session_interactions": 3,
                "collaboration_success_bonus": 0.2
            },
            "consolidation_to_long": {
                "min_confidence_score": 0.7,
                "min_evidence_count": 3,
                "pattern_stability_threshold": 0.8
            },
            "memory_cleanup": {
                "working_memory_ttl_hours": 2,
                "short_term_memory_ttl_days": 7,
                "medium_term_memory_ttl_days": 30
            }
        }
    
    async def manage_memory_flow(self, state: ConversationState) -> ConversationState:
        """管理记忆流转"""
        logger.info(f"[{state['session_id']}] 开始记忆流转管理")
        
        try:
            # 1. 清理过期记忆
            state = await self._cleanup_expired_memories(state)
            
            # 2. 评估工作记忆重要性
            state = await self._evaluate_working_memory_importance(state)
            
            # 3. 提升重要记忆到中期记忆
            state = await self._promote_to_medium_term(state)
            
            # 4. 识别模式并整合到长期记忆
            state = await self._consolidate_patterns_to_long_term(state)
            
            # 5. 优化记忆结构
            state = await self._optimize_memory_structure(state)
            
            logger.info(f"[{state['session_id']}] 记忆流转管理完成")
            
        except Exception as e:
            logger.error(f"记忆流转管理失败: {e}")
        
        return update_state_timestamp(state)
    
    async def _cleanup_expired_memories(self, state: ConversationState) -> ConversationState:
        """清理过期记忆"""
        now = datetime.now()
        cleanup_policies = self.memory_policies["memory_cleanup"]
        
        # 清理过期的工作记忆
        working_memory = state.get("working_memory", {})
        expired_keys = []
        
        for key, memory_item in working_memory.items():
            if "timestamp" in memory_item:
                memory_time = datetime.fromisoformat(memory_item["timestamp"])
                if now - memory_time > timedelta(hours=cleanup_policies["working_memory_ttl_hours"]):
                    expired_keys.append(key)
        
        for key in expired_keys:
            del working_memory[key]
        
        if expired_keys:
            logger.info(f"清理了 {len(expired_keys)} 个过期工作记忆项")
        
        # 清理过期的短期记忆
        short_term_memory = state.get("short_term_memory", [])
        ttl_days = cleanup_policies["short_term_memory_ttl_days"]
        
        valid_memories = []
        for memory_item in short_term_memory:
            if "timestamp" in memory_item:
                memory_time = datetime.fromisoformat(memory_item["timestamp"])
                if now - memory_time <= timedelta(days=ttl_days):
                    valid_memories.append(memory_item)
        
        if len(valid_memories) < len(short_term_memory):
            state["short_term_memory"] = valid_memories
            logger.info(f"清理了 {len(short_term_memory) - len(valid_memories)} 个过期短期记忆项")
        
        return state
    
    async def _evaluate_working_memory_importance(self, state: ConversationState) -> ConversationState:
        """评估工作记忆重要性"""
        working_memory = state.get("working_memory", {})
        
        for key, memory_item in working_memory.items():
            if "importance_score" not in memory_item:
                importance_score = await self._calculate_importance_score(
                    memory_item, state
                )
                memory_item["importance_score"] = importance_score
        
        return state
    
    async def _calculate_importance_score(
        self, 
        memory_item: Dict[str, Any], 
        state: ConversationState
    ) -> float:
        """计算记忆项的重要性评分"""
        score = 0.0
        weights = self.importance_weights
        
        # 用户参与度评分
        access_count = memory_item.get("access_count", 0)
        engagement_score = min(1.0, access_count / 5)  # 访问5次以上为满分
        score += engagement_score * weights["user_engagement"]
        
        # 验证成功率评分
        if "validation_result" in memory_item.get("data", {}):
            validation_success = memory_item["data"]["validation_result"].get("success", False)
            success_score = 1.0 if validation_success else 0.3
            score += success_score * weights["validation_success"]
        
        # 协作效果评分
        if "collaboration_outcome" in memory_item.get("data", {}):
            collaboration_score = memory_item["data"]["collaboration_outcome"].get("effectiveness", 0.5)
            score += collaboration_score * weights["collaboration_effect"]
        
        # 学习价值评分
        if "learning_insights" in memory_item.get("data", {}):
            insights_count = len(memory_item["data"]["learning_insights"])
            learning_score = min(1.0, insights_count / 3)  # 3个洞察为满分
            score += learning_score * weights["learning_value"]
        
        # 访问频率评分
        frequency_score = min(1.0, access_count / 10)  # 访问10次以上为满分
        score += frequency_score * weights["frequency"]
        
        return min(1.0, score)
    
    async def _promote_to_medium_term(self, state: ConversationState) -> ConversationState:
        """提升重要记忆到中期记忆"""
        working_memory = state.get("working_memory", {})
        promotion_policy = self.memory_policies["promotion_to_medium"]
        
        promoted_count = 0
        
        for key, memory_item in working_memory.items():
            importance_score = memory_item.get("importance_score", 0.0)
            access_count = memory_item.get("access_count", 0)
            
            # 检查提升条件
            should_promote = (
                importance_score >= promotion_policy["min_importance_score"] and
                access_count >= promotion_policy["min_session_interactions"]
            )
            
            # 协作成功奖励
            if "collaboration_outcome" in memory_item.get("data", {}):
                if memory_item["data"]["collaboration_outcome"].get("success", False):
                    importance_score += promotion_policy["collaboration_success_bonus"]
                    should_promote = True
            
            if should_promote:
                # 提升到中期记忆
                state = promote_to_medium_term_memory(
                    state, 
                    key, 
                    memory_item["data"], 
                    importance_score
                )
                promoted_count += 1
        
        if promoted_count > 0:
            logger.info(f"提升了 {promoted_count} 个记忆项到中期记忆")
        
        return state
    
    async def _consolidate_patterns_to_long_term(self, state: ConversationState) -> ConversationState:
        """识别模式并整合到长期记忆"""
        medium_term_memory = state.get("medium_term_memory", {})
        consolidation_policy = self.memory_policies["consolidation_to_long"]
        
        # 分析协作模式
        collaboration_patterns = await self._analyze_collaboration_patterns(medium_term_memory)
        for pattern_key, pattern_data in collaboration_patterns.items():
            if pattern_data["confidence"] >= consolidation_policy["min_confidence_score"]:
                state = consolidate_to_long_term_memory(
                    state, 
                    f"collaboration_{pattern_key}", 
                    pattern_data, 
                    pattern_data["confidence"]
                )
        
        # 分析验证模式
        validation_patterns = await self._analyze_validation_patterns(medium_term_memory)
        for pattern_key, pattern_data in validation_patterns.items():
            if pattern_data["confidence"] >= consolidation_policy["min_confidence_score"]:
                state = consolidate_to_long_term_memory(
                    state, 
                    f"validation_{pattern_key}", 
                    pattern_data, 
                    pattern_data["confidence"]
                )
        
        # 分析用户偏好模式
        preference_patterns = await self._analyze_preference_patterns(medium_term_memory)
        for pattern_key, pattern_data in preference_patterns.items():
            if pattern_data["confidence"] >= consolidation_policy["min_confidence_score"]:
                state = consolidate_to_long_term_memory(
                    state, 
                    f"preference_{pattern_key}", 
                    pattern_data, 
                    pattern_data["confidence"]
                )
        
        return state
    
    async def _analyze_collaboration_patterns(
        self, 
        medium_term_memory: Dict[str, Any]
    ) -> Dict[str, Dict[str, Any]]:
        """分析协作模式"""
        patterns = {}
        
        # 收集协作相关的记忆
        collaboration_memories = []
        for key, memory_data in medium_term_memory.items():
            if "collaboration" in key.lower():
                for session in memory_data.get("sessions", []):
                    if "collaboration_outcome" in session.get("data", {}):
                        collaboration_memories.append(session["data"])
        
        if len(collaboration_memories) < 2:
            return patterns
        
        # 分析协作模式成功率
        mode_success_rates = {}
        for memory in collaboration_memories:
            outcome = memory["collaboration_outcome"]
            mode = outcome.get("collaboration_mode", "unknown")
            project_type = outcome.get("project_type", "unknown")
            success = outcome.get("success", False)
            
            pattern_key = f"{mode}_{project_type}"
            if pattern_key not in mode_success_rates:
                mode_success_rates[pattern_key] = {"total": 0, "success": 0}
            
            mode_success_rates[pattern_key]["total"] += 1
            if success:
                mode_success_rates[pattern_key]["success"] += 1
        
        # 生成模式
        for pattern_key, stats in mode_success_rates.items():
            if stats["total"] >= 2:  # 至少2次数据
                success_rate = stats["success"] / stats["total"]
                patterns[pattern_key] = {
                    "type": "collaboration_effectiveness",
                    "success_rate": success_rate,
                    "sample_size": stats["total"],
                    "confidence": min(0.9, 0.5 + (stats["total"] * 0.1)),
                    "recommendation": "high_effectiveness" if success_rate > 0.7 else "moderate_effectiveness"
                }
        
        return patterns    
    as
ync def _analyze_validation_patterns(
        self, 
        medium_term_memory: Dict[str, Any]
    ) -> Dict[str, Dict[str, Any]]:
        """分析验证模式"""
        patterns = {}
        
        # 收集验证相关的记忆
        validation_memories = []
        for key, memory_data in medium_term_memory.items():
            if "validation" in key.lower() or "hypothesis" in key.lower():
                for session in memory_data.get("sessions", []):
                    if "validation_result" in session.get("data", {}):
                        validation_memories.append(session["data"])
        
        if len(validation_memories) < 2:
            return patterns
        
        # 分析验证方法效果
        method_effectiveness = {}
        for memory in validation_memories:
            validation = memory["validation_result"]
            method = validation.get("validation_method", "unknown")
            hypothesis_type = validation.get("hypothesis_type", "unknown")
            success = validation.get("success", False)
            quality = validation.get("quality_score", 0.5)
            
            pattern_key = f"{hypothesis_type}_{method}"
            if pattern_key not in method_effectiveness:
                method_effectiveness[pattern_key] = {
                    "total": 0, "success": 0, "quality_sum": 0.0
                }
            
            stats = method_effectiveness[pattern_key]
            stats["total"] += 1
            stats["quality_sum"] += quality
            if success:
                stats["success"] += 1
        
        # 生成验证模式
        for pattern_key, stats in method_effectiveness.items():
            if stats["total"] >= 2:
                success_rate = stats["success"] / stats["total"]
                avg_quality = stats["quality_sum"] / stats["total"]
                
                patterns[pattern_key] = {
                    "type": "validation_method_effectiveness",
                    "success_rate": success_rate,
                    "average_quality": avg_quality,
                    "sample_size": stats["total"],
                    "confidence": min(0.9, 0.4 + (stats["total"] * 0.15)),
                    "recommendation": self._get_validation_recommendation(success_rate, avg_quality)
                }
        
        return patterns
    
    async def _analyze_preference_patterns(
        self, 
        medium_term_memory: Dict[str, Any]
    ) -> Dict[str, Dict[str, Any]]:
        """分析用户偏好模式"""
        patterns = {}
        
        # 收集用户交互数据
        interaction_data = []
        for key, memory_data in medium_term_memory.items():
            for session in memory_data.get("sessions", []):
                if "user_interaction" in session.get("data", {}):
                    interaction_data.append(session["data"]["user_interaction"])
        
        if len(interaction_data) < 3:
            return patterns
        
        # 分析指导方式偏好
        guidance_preferences = {}
        for interaction in interaction_data:
            guidance_style = interaction.get("guidance_style", "unknown")
            user_satisfaction = interaction.get("satisfaction_score", 0.5)
            engagement_level = interaction.get("engagement_level", 0.5)
            
            if guidance_style not in guidance_preferences:
                guidance_preferences[guidance_style] = {
                    "total": 0, "satisfaction_sum": 0.0, "engagement_sum": 0.0
                }
            
            prefs = guidance_preferences[guidance_style]
            prefs["total"] += 1
            prefs["satisfaction_sum"] += user_satisfaction
            prefs["engagement_sum"] += engagement_level
        
        # 生成偏好模式
        for style, stats in guidance_preferences.items():
            if stats["total"] >= 2:
                avg_satisfaction = stats["satisfaction_sum"] / stats["total"]
                avg_engagement = stats["engagement_sum"] / stats["total"]
                
                patterns[f"guidance_style_{style}"] = {
                    "type": "user_preference",
                    "average_satisfaction": avg_satisfaction,
                    "average_engagement": avg_engagement,
                    "sample_size": stats["total"],
                    "confidence": min(0.8, 0.3 + (stats["total"] * 0.1)),
                    "recommendation": "preferred" if avg_satisfaction > 0.7 else "acceptable"
                }
        
        return patterns
    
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