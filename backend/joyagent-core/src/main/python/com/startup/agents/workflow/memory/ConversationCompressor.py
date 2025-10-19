#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话压缩器
基于现有LLM服务的智能对话压缩系统
"""

import asyncio
import json
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from loguru import logger

from com.jd.genie.agent.llm.LLMService import llm_service
from ..ConversationState import ConversationState


class ConversationCompressor:
    """基于LLM的对话压缩器"""
    
    def __init__(self):
        # 压缩策略配置
        self.compression_strategies = {
            "collaboration_session": {
                "preserve_hypotheses": True,
                "preserve_validation_results": True,
                "preserve_collaboration_signals": True,
                "preserve_user_insights": True,
                "compress_dialogue": True,
                "max_tokens": 2000
            },
            "hypothesis_validation_chain": {
                "preserve_validation_methods": True,
                "preserve_results": True,
                "preserve_learning_points": True,
                "compress_process_details": True,
                "max_tokens": 1500
            },
            "user_interaction_history": {
                "preserve_preferences": True,
                "preserve_satisfaction_indicators": True,
                "compress_repetitive_content": True,
                "max_tokens": 1000
            }
        }
        
        # 压缩质量评估标准
        self.quality_criteria = {
            "information_retention": 0.4,    # 信息保留度
            "coherence": 0.3,               # 连贯性
            "conciseness": 0.2,             # 简洁性
            "actionability": 0.1            # 可操作性
        }
    
    async def compress_collaboration_session(self, state: ConversationState) -> Dict[str, Any]:
        """压缩双智能体协作会话"""
        logger.info(f"[{state['session_id']}] 开始压缩协作会话")
        
        try:
            strategy = self.compression_strategies["collaboration_session"]
            
            # 提取关键信息
            key_information = await self._extract_collaboration_key_info(state)
            
            # 构建压缩提示词
            compression_prompt = self._build_collaboration_compression_prompt(
                key_information, strategy
            )
            
            # 使用LLM进行压缩
            compressed_content = await self._compress_with_llm(
                compression_prompt, strategy["max_tokens"]
            )
            
            # 评估压缩质量
            quality_score = await self._evaluate_compression_quality(
                key_information, compressed_content, "collaboration_session"
            )
            
            compression_result = {
                "compressed_content": compressed_content,
                "original_size": self._calculate_content_size(key_information),
                "compressed_size": len(compressed_content),
                "compression_ratio": len(compressed_content) / self._calculate_content_size(key_information),
                "quality_score": quality_score,
                "compression_type": "collaboration_session",
                "session_id": state["session_id"],
                "compressed_at": datetime.now().isoformat(),
                "preserved_elements": self._get_preserved_elements(key_information)
            }
            
            logger.info(f"[{state['session_id']}] 协作会话压缩完成，压缩比：{compression_result['compression_ratio']:.2f}")
            
            return compression_result
            
        except Exception as e:
            logger.error(f"协作会话压缩失败: {e}")
            return {
                "error": str(e),
                "compression_type": "collaboration_session",
                "session_id": state["session_id"]
            }
    
    async def _extract_collaboration_key_info(self, state: ConversationState) -> Dict[str, Any]:
        """提取协作关键信息"""
        key_info = {
            "session_metadata": {
                "session_id": state["session_id"],
                "user_query": state["user_query"],
                "project_description": state.get("project_description", ""),
                "project_type": state.get("project_type", ""),
                "collaboration_mode": state.get("collaboration_mode", ""),
                "session_duration": self._calculate_session_duration(state)
            },
            "hypotheses": {},
            "validation_results": {},
            "collaboration_signals": [],
            "user_interactions": [],
            "key_insights": [],
            "outcomes": {}
        }
        
        # 提取假设信息
        guidance_state = state.get("guidance_state", {})
        hypotheses = guidance_state.get("hypotheses", {})
        
        for hypothesis_id, hypothesis_data in hypotheses.items():
            key_info["hypotheses"][hypothesis_id] = {
                "type": hypothesis_data.get("hypothesis_type", ""),
                "content": hypothesis_data.get("content", ""),
                "status": hypothesis_data.get("status", ""),
                "validation_method": hypothesis_data.get("validation_method", ""),
                "validation_result": hypothesis_data.get("validation_result", {})
            }
        
        # 提取验证结果
        scoring_state = state.get("scoring_state", {})
        hypothesis_scores = scoring_state.get("hypothesis_scores", {})
        
        for hypothesis_id, score_data in hypothesis_scores.items():
            key_info["validation_results"][hypothesis_id] = {
                "score": score_data.get("score", 0) if isinstance(score_data, dict) else score_data,
                "confidence": score_data.get("confidence", "unknown") if isinstance(score_data, dict) else "unknown",
                "risk_level": self._assess_risk_level(score_data)
            }
        
        # 提取协作信号
        collaboration_signals = state.get("collaboration_signals", [])
        for signal in collaboration_signals[-10:]:  # 保留最近10个信号
            key_info["collaboration_signals"].append({
                "type": signal.get("type", ""),
                "source": signal.get("source", ""),
                "target": signal.get("target", ""),
                "processed": signal.get("processed", False),
                "timestamp": signal.get("timestamp", "")
            })
        
        # 提取用户交互
        conversation_history = state.get("conversation_history", [])
        user_messages = [
            msg for msg in conversation_history 
            if msg.get("role") == "user"
        ][-5:]  # 保留最近5条用户消息
        
        for msg in user_messages:
            key_info["user_interactions"].append({
                "content": msg.get("content", ""),
                "timestamp": msg.get("timestamp", ""),
                "context": msg.get("metadata", {})
            })
        
        # 提取关键洞察
        learning_memory = state.get("learning_memory", {})
        key_info["key_insights"] = learning_memory.get("insights", [])
        
        # 提取结果
        collaboration_summary = state.get("collaboration_summary", {})
        key_info["outcomes"] = {
            "validated_hypotheses": collaboration_summary.get("validated_hypotheses", []),
            "invalidated_hypotheses": collaboration_summary.get("invalidated_hypotheses", []),
            "learning_insights": collaboration_summary.get("learning_insights", []),
            "risk_alerts": scoring_state.get("risk_alerts", [])
        }
        
        return key_info
    
    def _build_collaboration_compression_prompt(
        self, 
        key_information: Dict[str, Any], 
        strategy: Dict[str, Any]
    ) -> str:
        """构建协作压缩提示词"""
        
        system_prompt = """你是一个专业的创业指导会话压缩专家。你的任务是将双智能体协作会话压缩为结构化的摘要，保留所有关键信息和洞察。

压缩原则：
1. 保留所有假设验证的核心信息
2. 保留用户的关键洞察和学习点
3. 保留协作过程中的重要信号和决策
4. 压缩重复和冗余的对话内容
5. 保持信息的逻辑连贯性

输出格式要求：
- 使用结构化的JSON格式
- 包含项目概览、假设验证摘要、协作效果、关键洞察、行动建议等部分
- 每个部分都要简洁但完整"""

        user_prompt = f"""请压缩以下双智能体协作会话：

会话元数据：
{json.dumps(key_information['session_metadata'], ensure_ascii=False, indent=2)}

假设信息：
{json.dumps(key_information['hypotheses'], ensure_ascii=False, indent=2)}

验证结果：
{json.dumps(key_information['validation_results'], ensure_ascii=False, indent=2)}

协作信号：
{json.dumps(key_information['collaboration_signals'], ensure_ascii=False, indent=2)}

用户交互：
{json.dumps(key_information['user_interactions'], ensure_ascii=False, indent=2)}

关键洞察：
{json.dumps(key_information['key_insights'], ensure_ascii=False, indent=2)}

会话结果：
{json.dumps(key_information['outcomes'], ensure_ascii=False, indent=2)}

请将以上信息压缩为一个结构化的会话摘要，保留所有关键信息和洞察。"""

        return f"System: {system_prompt}\n\nUser: {user_prompt}"
    
    async def _compress_with_llm(self, prompt: str, max_tokens: int) -> str:
        """使用LLM进行压缩"""
        try:
            response = await llm_service.generate_response(
                prompt=prompt,
                temperature=0.3,  # 较低的温度以保持一致性
                max_tokens=max_tokens
            )
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"LLM压缩失败: {e}")
            return f"压缩失败: {str(e)}"
    
    def _calculate_content_size(self, content: Any) -> int:
        """计算内容大小"""
        if isinstance(content, dict):
            return len(json.dumps(content, ensure_ascii=False))
        elif isinstance(content, str):
            return len(content)
        else:
            return len(str(content))
    
    def _assess_risk_level(self, score_data: Any) -> str:
        """评估风险等级"""
        if isinstance(score_data, dict):
            score = score_data.get("score", 0)
        else:
            score = score_data if isinstance(score_data, (int, float)) else 0
        
        if score >= 80:
            return "low"
        elif score >= 60:
            return "medium"
        elif score >= 40:
            return "high"
        else:
            return "critical"
    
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
    
    def _get_preserved_elements(self, key_information: Dict[str, Any]) -> List[str]:
        """获取保留的元素列表"""
        preserved = []
        
        if key_information.get("hypotheses"):
            preserved.append("假设信息")
        
        if key_information.get("validation_results"):
            preserved.append("验证结果")
        
        if key_information.get("collaboration_signals"):
            preserved.append("协作信号")
        
        if key_information.get("user_interactions"):
            preserved.append("用户交互")
        
        if key_information.get("key_insights"):
            preserved.append("关键洞察")
        
        if key_information.get("outcomes"):
            preserved.append("会话结果")
        
        return preserved