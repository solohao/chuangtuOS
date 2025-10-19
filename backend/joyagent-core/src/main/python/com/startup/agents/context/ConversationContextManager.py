#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话上下文管理器
为直接模式的智能体对话提供上下文共享能力
"""

from typing import Dict, Any, Optional, List
from datetime import datetime

# 尝试导入loguru，如果失败则使用标准logging
try:
    import logging
    logger = logging.getLogger(__name__)
except ImportError:
    import logging
    logger = logging.getLogger(__name__)
import json
import asyncio

from com.jd.genie.agent.llm.LLMService import llm_service

# 导入AI信息提取器
try:
    from ..extractors.AIInformationExtractor import AIInformationExtractor
    from ..extractors.InformationFusionEngine import InformationFusionEngine
    from ..extractors.InformationQualityAssessor import InformationQualityAssessor
except ImportError:
    # 如果相对导入失败，尝试绝对导入
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from extractors.AIInformationExtractor import AIInformationExtractor
    from extractors.InformationFusionEngine import InformationFusionEngine
    from extractors.InformationQualityAssessor import InformationQualityAssessor

# 移除不存在的导入
# from .AIInformationExtractor import ai_information_extractor, information_fusion_engine


class ConversationContextManager:
    """对话上下文管理器"""
    
    def __init__(self):
        # 会话存储：session_id -> 会话数据
        self._sessions: Dict[str, Dict[str, Any]] = {}
        
        # AI信息提取配置 - V2版本禁用复杂提取
        self.use_ai_extraction = False  # 禁用AI提取
        self.ai_extraction_timeout = 5.0  # AI提取超时时间（秒）
        
        # AI信息提取配置
        self.ai_extraction_config = {
            "min_confidence_threshold": 0.7,
            "max_retries": 2,
            "timeout_seconds": 30
        }
        
        # 初始化AI提取器组件 - V2版本可选初始化
        try:
            self.ai_extractor = AIInformationExtractor()
            self.fusion_engine = InformationFusionEngine()
            self.quality_assessor = InformationQualityAssessor()
        except Exception as e:
            logger.warning(f"AI提取器组件初始化失败，V2版本将跳过: {e}")
            self.ai_extractor = None
            self.fusion_engine = None
            self.quality_assessor = None
        
        # 假设驱动配置 - V2版本禁用
        self.use_hypothesis_driven = False  # 禁用假设驱动模式
    
    def create_session(self, session_id: str, user_query: str, project_description: str = "", project_type: str = "") -> Dict[str, Any]:
        """创建新的对话会话 - V2简化版本"""
        # V2版本：简化会话创建，不进行复杂的信息提取
        session_data = {
            "session_id": session_id,
            "user_query": user_query,
            "project_description": project_description or user_query,
            "project_type": project_type,
            "agent_results": {},  # 智能体结果存储
            "conversation_history": [],  # 对话历史
            "context_summary": "",  # 上下文摘要
            "last_agent": "",  # 最后执行的智能体
            
            # V2版本：简化的信息存储
            "accumulated_info": {},  # 简化的信息存储
            "information_completeness": 0.0,  # 默认完整度
            "missing_critical_info": [],  # 默认无缺失信息
            "context_confidence": 1.0,  # 默认高置信度
            "extraction_method": "v2_simplified",  # V2简化方法标记
            
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        self._sessions[session_id] = session_data
        
        # V2版本：跳过AI信息提取
        logger.info(f"创建对话会话 (V2简化版): {session_id}")
        return session_data
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """获取对话会话"""
        return self._sessions.get(session_id)
    
    def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """更新对话会话"""
        if session_id not in self._sessions:
            return False
        
        self._sessions[session_id].update(updates)
        self._sessions[session_id]["updated_at"] = datetime.now().isoformat()
        return True
    
    def add_agent_result(self, session_id: str, agent_name: str, result: Dict[str, Any]) -> bool:
        """添加智能体结果"""
        if session_id not in self._sessions:
            return False
        
        session = self._sessions[session_id]
        session["agent_results"][agent_name] = result
        session["last_agent"] = agent_name
        session["updated_at"] = datetime.now().isoformat()
        
        # 更新上下文摘要
        self._update_context_summary(session_id, agent_name, result)
        
        logger.info(f"会话 {session_id} 添加智能体结果: {agent_name}")
        return True
    
    def add_conversation_entry(self, session_id: str, role: str, content: str, agent_name: str = "", metadata: Optional[Dict[str, Any]] = None) -> bool:
        """添加对话记录"""
        if session_id not in self._sessions:
            return False
        
        entry = {
            "role": role,
            "content": content,
            "agent": agent_name,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        session = self._sessions[session_id]
        session["conversation_history"].append(entry)
        
        # V2版本：跳过复杂的信息提取和处理
        if role == "user":
            logger.debug(f"V2版本：跳过用户输入的信息提取处理")
        
        # 限制历史记录长度
        if len(session["conversation_history"]) > 20:
            session["conversation_history"] = session["conversation_history"][-20:]
        
        session["updated_at"] = datetime.now().isoformat()
        return True
    
    def build_context_for_agent(self, session_id: str, agent_name: str) -> str:
        """为特定智能体构建上下文信息"""
        session = self.get_session(session_id)
        if not session:
            return ""
        
        context_parts = []
        
        # 优先使用假设驱动的信息
        if self.use_hypothesis_driven and session.get("startup_hypotheses"):
            context_parts.append("=== 创业假设状态 ===")
            hypotheses = session["startup_hypotheses"]
            
            # 展示最强的假设
            for layer_name, layer_data in hypotheses.items():
                if isinstance(layer_data, dict):
                    strongest_hypothesis = max(
                        layer_data.items(),
                        key=lambda x: x[1].get("score", 0) if isinstance(x[1], dict) else 0,
                        default=(None, None)
                    )
                    if strongest_hypothesis[0] and strongest_hypothesis[1]:
                        score = strongest_hypothesis[1].get("score", 0)
                        keywords = strongest_hypothesis[1].get("keywords", [])
                        context_parts.append(f"{layer_name}: {strongest_hypothesis[0]} ({score}分)")
                        if keywords:
                            context_parts.append(f"  关键词: {', '.join(keywords[:3])}")
            
            # 添加假设质量指标
            context_parts.append(f"\n假设置信度: {session.get('hypothesis_confidence', 0):.1%}")
            context_parts.append(f"假设完整度: {session.get('hypothesis_completeness', 0):.1%}")
        
        # 使用累积的结构化信息作为补充
        accumulated_info = session.get("accumulated_info", {})
        if accumulated_info:
            context_parts.append("\n=== 项目信息 ===")
            
            if "project_type" in accumulated_info:
                context_parts.append(f"项目类型: {accumulated_info['project_type']}")
            
            if "product_description" in accumulated_info:
                context_parts.append(f"产品描述: {accumulated_info['product_description']}")
            
            if "target_users" in accumulated_info:
                users = accumulated_info["target_users"]
                if isinstance(users, list):
                    context_parts.append(f"目标用户: {', '.join(users)}")
                else:
                    context_parts.append(f"目标用户: {users}")
            
            if "problem_statement" in accumulated_info:
                context_parts.append(f"核心问题: {accumulated_info['problem_statement']}")
            
            if "core_features" in accumulated_info:
                features = accumulated_info["core_features"]
                if isinstance(features, list):
                    context_parts.append(f"核心功能: {', '.join(features)}")
                else:
                    context_parts.append(f"核心功能: {features}")
            
            if "business_model" in accumulated_info:
                context_parts.append(f"商业模式: {accumulated_info['business_model']}")
        else:
            # 回退到基础项目信息
            context_parts.append(f"项目描述: {session['project_description']}")
            if session.get("project_type"):
                context_parts.append(f"项目类型: {session['project_type']}")
        
        # 添加信息完整度评估
        completeness = session.get("information_completeness", 0.0)
        context_parts.append(f"\n信息完整度: {completeness:.1%}")
        
        # 添加缺失信息提示
        missing_info = session.get("missing_critical_info", [])
        if missing_info:
            context_parts.append(f"缺失关键信息: {', '.join(missing_info)}")
        
        # 添加之前智能体的分析结果
        if session["agent_results"]:
            context_parts.append("\n=== 之前的分析结果 ===")
            
            for completed_agent, result in session["agent_results"].items():
                if completed_agent != agent_name and isinstance(result, dict):
                    if "content" in result:
                        # 提取内容的关键部分
                        content = result["content"]
                        if len(content) > 500:
                            content = content[:500] + "..."
                        context_parts.append(f"\n{completed_agent}分析结果:\n{content}")
                    elif "result" in result and isinstance(result["result"], dict):
                        # 结构化结果的摘要
                        result_data = result["result"]
                        if "formatted_content" in result_data:
                            content = result_data["formatted_content"]
                            if len(content) > 500:
                                content = content[:500] + "..."
                            context_parts.append(f"\n{completed_agent}分析结果:\n{content}")
        
        # 添加对话历史摘要
        if session.get("context_summary"):
            context_parts.append(f"\n=== 对话上下文 ===\n{session['context_summary']}")
        
        return "\n".join(context_parts)
    
    def get_relevant_context_for_agent(self, session_id: str, agent_name: str) -> Dict[str, Any]:
        """获取与特定智能体相关的上下文"""
        session = self.get_session(session_id)
        if not session:
            return {}
        
        relevant_context = {
            "project_info": session.get("project_description", ""),
            "project_type": session.get("project_type", ""),
            "previous_analyses": {},
            "conversation_context": session.get("context_summary", "")
        }
        
        # 根据智能体类型添加相关的前置分析结果
        if agent_name == "swot_analysis_agent":
            # SWOT分析需要需求分析的结果
            if "requirement_analysis_agent" in session["agent_results"]:
                relevant_context["previous_analyses"]["requirement_analysis"] = session["agent_results"]["requirement_analysis_agent"]
        
        elif agent_name == "business_canvas_agent":
            # 商业画布需要需求分析和SWOT分析的结果
            for dep_agent in ["requirement_analysis_agent", "swot_analysis_agent"]:
                if dep_agent in session["agent_results"]:
                    relevant_context["previous_analyses"][dep_agent.replace("_agent", "")] = session["agent_results"][dep_agent]
        
        return relevant_context
    
    def suggest_next_agent(self, session_id: str) -> Optional[str]:
        """根据当前上下文建议下一个智能体"""
        session = self.get_session(session_id)
        if not session:
            return None
        
        completed_agents = set(session["agent_results"].keys())
        last_agent = session.get("last_agent", "")
        
        # 智能体执行顺序建议
        agent_sequence = [
            "requirement_analysis_agent",
            "swot_analysis_agent", 
            "business_canvas_agent",
            "policy_matching_agent",
            "incubator_recommendation_agent"
        ]
        
        # 找到下一个未执行的智能体
        for agent in agent_sequence:
            if agent not in completed_agents:
                # 检查依赖关系
                if agent == "swot_analysis_agent":
                    if "requirement_analysis_agent" in completed_agents:
                        return agent
                elif agent == "business_canvas_agent":
                    if "requirement_analysis_agent" in completed_agents:
                        return agent
                else:
                    return agent
        
        return None
    
    async def _async_enhance_session_info(self, session_id: str, user_query: str) -> None:
        """异步增强会话信息 - V2简化版本"""
        # V2版本：跳过复杂的AI信息提取
        logger.info(f"会话 {session_id} 使用V2简化模式，跳过AI信息提取")
    
    def _extract_key_information_sync(self, text: str) -> Dict[str, Any]:
        """同步信息提取（V2简化版本）"""
        # V2版本：返回空结构，不进行复杂提取
        return {}
    
    async def _extract_key_information_ai(self, text: str) -> Dict[str, Any]:
        """使用AI进行结构化信息提取"""
        try:
            extraction_prompt = """
请从以下文本中提取创业项目的结构化信息：

文本：{text}

请提取以下信息并以JSON格式返回：
{{
    "project_overview": {{
        "name": "项目名称",
        "type": "项目类型",
        "industry": "所属行业",
        "stage": "项目阶段"
    }},
    "problem_solution": {{
        "problem_statement": "要解决的问题",
        "solution_approach": "解决方案",
        "value_proposition": "价值主张"
    }},
    "market_info": {{
        "target_users": ["目标用户群体"],
        "market_size": "市场规模描述",
        "competitors": ["主要竞争对手"]
    }},
    "product_details": {{
        "core_features": ["核心功能"],
        "technology_stack": ["技术栈"],
        "unique_advantages": ["独特优势"]
    }},
    "business_model": {{
        "revenue_streams": ["收入来源"],
        "cost_structure": ["成本结构"],
        "pricing_strategy": "定价策略"
    }},
    "team_resources": {{
        "team_size": "团队规模",
        "key_skills": ["关键技能"],
        "funding_status": "资金状况"
    }},
    "confidence_scores": {{
        "extraction_confidence": 0.85,
        "information_completeness": 0.70,
        "consistency_score": 0.90
    }}
}}

如果某些信息在文本中不存在，请设置为null或空数组。
""".format(text=text)

            response = await llm_service.chat_completion(
                messages=[{"role": "user", "content": extraction_prompt}],
                temperature=0.1,
                max_tokens=2000
            )
            
            # 处理响应，LLMService返回的已经是dict
            if isinstance(response, dict) and 'choices' in response:
                # 如果是标准的OpenAI格式响应
                content = response['choices'][0]['message']['content']
                import json
                extracted_info = json.loads(content)
            elif isinstance(response, dict):
                # 如果直接是字典格式
                extracted_info = response
            else:
                # 如果是字符串格式
                import json
                extracted_info = json.loads(str(response))
            
            logger.info(f"AI信息提取成功，置信度: {extracted_info.get('confidence_scores', {}).get('extraction_confidence', 0)}")
            return extracted_info
            
        except Exception as e:
            logger.error(f"AI信息提取失败: {e}")
            return {
                "confidence_scores": {
                    "extraction_confidence": 0.0,
                    "information_completeness": 0.0,
                    "consistency_score": 0.0
                }
            }
    
    def _assess_information_completeness_from_ai(self, ai_info: Dict[str, Any]) -> float:
        """基于AI提取结果评估信息完整度 - V2简化版本"""
        # V2版本：直接返回默认值，不进行复杂评估
        return 1.0
    
    def _identify_missing_critical_info_from_ai(self, ai_info: Dict[str, Any]) -> List[str]:
        """基于AI提取结果识别缺失的关键信息 - V2简化版本"""
        # V2版本：直接返回空列表，不进行复杂分析
        return []
        if not problem_solution.get("problem_statement"):
            missing_info.append("要解决的核心问题")
        
        # 检查商业模式
        business_model = ai_info.get("business_model", {})
        if not business_model.get("revenue_streams"):
            missing_info.append("商业模式和收入来源")
        
        return missing_info
    
    async def _process_conversation_for_hypotheses(self, session_id: str, user_input: str) -> None:
        """使用假设驱动方式处理对话 - V2简化版本"""
        # V2版本：跳过假设驱动处理
        logger.debug(f"V2版本：跳过会话 {session_id} 的假设驱动处理")
    
    def _update_accumulated_info_from_hypotheses(self, session_id: str, hypotheses: Dict[str, Any]) -> None:
        """从假设状态更新累积信息"""
        session = self.get_session(session_id)
        if not session:
            return
        
        accumulated_info = session.get("accumulated_info", {})
        
        # 从假设中提取关键信息更新到原有结构
        for layer_name, layer_data in hypotheses.items():
            if not isinstance(layer_data, dict):
                continue
                
            for hypothesis_name, hypothesis_data in layer_data.items():
                if not isinstance(hypothesis_data, dict):
                    continue
                
                keywords = hypothesis_data.get("keywords", [])
                evidence = hypothesis_data.get("evidence", [])
                
                # 根据假设类型更新对应的累积信息字段
                if "需求假设" in layer_name:
                    if "痛点" in hypothesis_name:
                        accumulated_info["problem_statement"] = " ".join(evidence[:2]) if evidence else ""
                    elif "解决方案" in hypothesis_name:
                        accumulated_info["solution_approach"] = " ".join(evidence[:2]) if evidence else ""
                
                elif "市场假设" in layer_name:
                    if "用户" in hypothesis_name:
                        accumulated_info["target_users"] = keywords[:3] if keywords else []
                    elif "市场规模" in hypothesis_name:
                        accumulated_info["market_size"] = " ".join(evidence[:2]) if evidence else ""
                
                elif "商业假设" in layer_name:
                    if "收入" in hypothesis_name:
                        accumulated_info["revenue_streams"] = keywords[:3] if keywords else []
                    elif "定价" in hypothesis_name:
                        accumulated_info["pricing_strategy"] = " ".join(evidence[:2]) if evidence else ""
                
                elif "执行假设" in layer_name:
                    if "技术" in hypothesis_name:
                        accumulated_info["technology_stack"] = keywords[:3] if keywords else []
                    elif "团队" in hypothesis_name:
                        accumulated_info["key_skills"] = keywords[:3] if keywords else []
        
        session["accumulated_info"] = accumulated_info
        
        # 基于假设结果，对中文四维进行规范化映射，便于澄清判断
        zh_dims = {
            "项目描述": None,
            "目标用户": None,
            "核心功能": None,
            "商业模式": None,
        }
        # 英文键到中文维度的映射聚合
        if accumulated_info.get("problem_statement"):
            zh_dims["项目描述"] = (zh_dims["项目描述"] or accumulated_info.get("problem_statement"))
        if accumulated_info.get("solution_approach") and not zh_dims["项目描述"]:
            zh_dims["项目描述"] = accumulated_info.get("solution_approach")
        if accumulated_info.get("target_users"):
            zh_dims["目标用户"] = accumulated_info.get("target_users")
        if accumulated_info.get("core_features"):
            zh_dims["核心功能"] = accumulated_info.get("core_features")
        if accumulated_info.get("technology_stack") and not zh_dims["核心功能"]:
            zh_dims["核心功能"] = accumulated_info.get("technology_stack")
        # 商业模式可由多个英文键组成
        biz_parts = []
        if accumulated_info.get("revenue_streams"):
            biz_parts.append("收入:" + ",".join(map(str, accumulated_info.get("revenue_streams"))))
        if accumulated_info.get("pricing_strategy"):
            biz_parts.append("定价:" + str(accumulated_info.get("pricing_strategy")))
        if biz_parts:
            zh_dims["商业模式"] = "; ".join(biz_parts)
        
        for k, v in zh_dims.items():
            if v:
                accumulated_info[k] = v
        session["accumulated_info"] = accumulated_info
        
        # 基于假设状态重新评估信息完整度
        hypothesis_completeness = session.get("hypothesis_completeness", 0.0)
        session["information_completeness"] = max(
            session.get("information_completeness", 0.0),
            hypothesis_completeness
        )
    
    async def _accumulate_information_async(self, session_id: str, new_text: str) -> None:
        """异步累积信息 - V2简化版本"""
        # V2版本：跳过复杂的AI信息累积
        logger.debug(f"V2版本：跳过会话 {session_id} 的AI信息累积")
    
    def _accumulate_information(self, session_id: str, new_info: Dict[str, Any]) -> None:
        """累积新信息到会话中 - V2简化版本"""
        # V2版本：跳过复杂的信息累积
        logger.debug(f"V2版本：跳过会话 {session_id} 的信息累积")
    
    def _assess_information_completeness(self, info: Dict[str, Any]) -> float:
        """评估信息完整度 - V2简化版本"""
        # V2版本：直接返回默认值
        return 1.0
    
    def _identify_missing_critical_info(self, info: Dict[str, Any]) -> List[str]:
        """识别缺失的关键信息 - V2简化版本"""
        # V2版本：直接返回空列表
        return []
    
    def _update_context_summary(self, session_id: str, agent_name: str, result: Dict[str, Any]):
        """更新对话上下文摘要"""
        session = self._sessions[session_id]
        
        summary_parts = []
        
        # 基于累积信息构建摘要
        accumulated_info = session.get("accumulated_info", {})
        if accumulated_info:
            info_summary = []
            if "project_type" in accumulated_info:
                info_summary.append(f"项目类型: {accumulated_info['project_type']}")
            if "target_users" in accumulated_info:
                users = accumulated_info["target_users"]
                if isinstance(users, list):
                    info_summary.append(f"目标用户: {', '.join(users[:2])}")
                else:
                    info_summary.append(f"目标用户: {users}")
            if "product_description" in accumulated_info:
                info_summary.append(f"产品描述: {accumulated_info['product_description'][:100]}...")
            
            if info_summary:
                summary_parts.append("=== 项目信息 ===")
                summary_parts.extend(info_summary)
        
        # 保留现有摘要的关键部分
        if session.get("context_summary"):
            existing_summary = session["context_summary"]
            if len(existing_summary) > 200:
                existing_summary = existing_summary[:200] + "..."
            summary_parts.append("=== 历史分析 ===")
            summary_parts.append(existing_summary)
        
        # 添加新的分析结果摘要
        if result.get("success"):
            if "content" in result:
                content = result["content"]
                summary_parts.append(f"{agent_name}: {content[:100]}...")
            elif "result" in result and isinstance(result["result"], dict):
                result_data = result["result"]
                if "formatted_content" in result_data:
                    content = result_data["formatted_content"]
                    summary_parts.append(f"{agent_name}: {content[:100]}...")
        
        # 更新状态
        session["context_summary"] = "\n".join(summary_parts)
    
    def clear_session(self, session_id: str) -> bool:
        """清除对话会话"""
        if session_id in self._sessions:
            del self._sessions[session_id]
            logger.info(f"清除对话会话: {session_id}")
            return True
        return False
    
    def should_request_clarification(self, session_id: str) -> Dict[str, Any]:
        """智能判断是否需要澄清"""
        session = self.get_session(session_id)
        if not session:
            return {"need_clarification": True, "reason": "会话不存在"}
        
        # 优先使用假设驱动的评估
        if self.use_hypothesis_driven and session.get("startup_hypotheses"):
            hypothesis_completeness = session.get("hypothesis_completeness", 0.0)
            hypothesis_confidence = session.get("hypothesis_confidence", 0.0)
            
            # 基于假设状态的澄清判断
            if hypothesis_completeness >= 0.5 and hypothesis_confidence >= 0.7:
                return {
                    "need_clarification": False,
                    "reason": "假设状态充分，可以进行分析",
                    "hypothesis_completeness": hypothesis_completeness,
                    "hypothesis_confidence": hypothesis_confidence,
                    "active_hypotheses": self._count_active_hypotheses(session["startup_hypotheses"])
                }
            
            # 如果至少有基础假设，也可以继续
            active_count = self._count_active_hypotheses(session["startup_hypotheses"])
            if active_count >= 6:  # 16个假设中至少6个有内容
                return {
                    "need_clarification": False,
                    "reason": "基础假设已建立，可以进行初步分析",
                    "hypothesis_completeness": hypothesis_completeness,
                    "active_hypotheses": active_count
                }
            
            return {
                "need_clarification": True,
                "reason": "假设信息不足，需要进一步澄清",
                "hypothesis_completeness": hypothesis_completeness,
                "hypothesis_confidence": hypothesis_confidence,
                "active_hypotheses": active_count
            }
        
        # 回退到传统评估方式
        accumulated_info = session.get("accumulated_info", {})
        completeness = session.get("information_completeness", 0.0)
        missing_info = session.get("missing_critical_info", [])
        
        # 严格的澄清标准 - 确保信息充分性
        if completeness >= 0.75:  # 提高完整度要求到75%
            return {
                "need_clarification": False,
                "reason": "信息基本充足，可以进行分析",
                "completeness": completeness,
                "available_info": list(accumulated_info.keys())
            }
        
        # 检查是否有足够的关键信息维度 - 过滤空值
        required_dimensions = ["项目描述", "目标用户", "核心功能", "商业模式"]
        available_dimensions = []
        
        for dim in required_dimensions:
            if dim in accumulated_info:
                value = accumulated_info[dim]
                # 检查值是否有实际内容
                if isinstance(value, str) and value.strip():
                    available_dimensions.append(dim)
                elif isinstance(value, list) and value and any(str(item).strip() for item in value):
                    available_dimensions.append(dim)
                elif isinstance(value, dict) and value and any(str(v).strip() for v in value.values()):
                    available_dimensions.append(dim)
        
        # 至少需要3个关键维度的信息才能跳过澄清
        if len(available_dimensions) >= 3 and completeness >= 0.6:
            return {
                "need_clarification": False,
                "reason": f"关键信息维度充足({len(available_dimensions)}/4)，可以进行分析",
                "completeness": completeness,
                "available_info": list(accumulated_info.keys()),
                "available_dimensions": available_dimensions
            }
        
        # 单纯有项目类型或描述是不够的，需要更多信息
        if len(available_dimensions) >= 1 and completeness >= 0.4:
            return {
                "need_clarification": True,
                "reason": f"项目信息不完整，仅有{len(available_dimensions)}个关键维度，需要补充更多信息",
                "completeness": completeness,
                "available_info": list(accumulated_info.keys()),
                "missing_dimensions": [dim for dim in required_dimensions if dim not in available_dimensions],
                "available_dimensions": available_dimensions
            }
        
        # 需要澄清的情况
        return {
            "need_clarification": True,
            "reason": "关键信息不足，需要进一步澄清",
            "completeness": completeness,
            "missing_info": missing_info,
            "available_info": list(accumulated_info.keys())
        }
    
    def _count_active_hypotheses(self, hypotheses: Dict[str, Any]) -> int:
        """统计活跃假设数量"""
        count = 0
        for layer_data in hypotheses.values():
            if isinstance(layer_data, dict):
                for hypothesis_data in layer_data.values():
                    if isinstance(hypothesis_data, dict) and hypothesis_data.get("score", 0) > 0:
                        count += 1
        return count
    
    def get_clarification_questions(self, session_id: str) -> List[str]:
        """生成针对性的澄清问题"""
        session = self.get_session(session_id)
        if not session:
            return ["请描述您的创业项目"]
        
        missing_info = session.get("missing_critical_info", [])
        accumulated_info = session.get("accumulated_info", {})
        questions = []
        
        if "项目类型和领域" in missing_info:
            questions.append("您的项目属于哪个行业领域？是技术产品、服务平台还是其他类型？")
        
        if "目标用户群体" in missing_info:
            questions.append("您的产品主要面向哪些用户群体？")
        
        if "产品具体描述" in missing_info:
            questions.append("能否详细描述一下您的产品或服务的具体功能？")
        
        if "要解决的核心问题" in missing_info:
            questions.append("您的产品主要解决用户的什么问题或痛点？")
        
        # 如果没有明确的缺失信息，提供通用问题
        if not questions:
            questions.append("能否补充一些关于项目背景或市场定位的信息？")
        
        return questions[:2]  # 最多返回2个问题，避免过度询问
    
    def get_accumulated_info_summary(self, session_id: str) -> str:
        """获取累积信息的摘要"""
        session = self.get_session(session_id)
        if not session:
            return "暂无信息"
        
        accumulated_info = session.get("accumulated_info", {})
        if not accumulated_info:
            return "暂无结构化信息"
        
        summary_parts = []
        
        if "project_type" in accumulated_info:
            summary_parts.append(f"项目类型: {accumulated_info['project_type']}")
        
        if "product_description" in accumulated_info:
            desc = accumulated_info["product_description"]
            if len(desc) > 100:
                desc = desc[:100] + "..."
            summary_parts.append(f"产品描述: {desc}")
        
        if "target_users" in accumulated_info:
            users = accumulated_info["target_users"]
            if isinstance(users, list):
                summary_parts.append(f"目标用户: {', '.join(users[:3])}")
            else:
                summary_parts.append(f"目标用户: {users}")
        
        return "; ".join(summary_parts) if summary_parts else "基础信息已收集"
    
    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """获取会话摘要"""
        session = self.get_session(session_id)
        if not session:
            return {}
        
        return {
            "session_id": session_id,
            "project_description": session["project_description"],
            "project_type": session.get("project_type", ""),
            "completed_agents": list(session["agent_results"].keys()),
            "last_agent": session.get("last_agent", ""),
            "conversation_count": len(session["conversation_history"]),
            "information_completeness": session.get("information_completeness", 0.0),
            "accumulated_info_keys": list(session.get("accumulated_info", {}).keys()),
            "context_confidence": session.get("context_confidence", 0.0),
            "created_at": session["created_at"],
            "updated_at": session["updated_at"]
        }
    
    def _merge_information(self, existing_info: Dict[str, Any], new_info: Dict[str, Any]) -> Dict[str, Any]:
        """合并现有信息和新信息"""
        if not existing_info:
            return new_info.copy() if new_info else {}
        
        if not new_info:
            return existing_info.copy()
        
        merged_info = existing_info.copy()
        
        # 合并新信息，避免重复和丢失
        for key, value in new_info.items():
            if key not in merged_info:
                merged_info[key] = value
            elif isinstance(value, list) and isinstance(merged_info[key], list):
                # 合并列表，去重
                combined_list = merged_info[key] + value
                merged_info[key] = list(set(combined_list))
            elif isinstance(value, str) and len(value) > len(str(merged_info[key])):
                # 如果新信息更详细，则替换
                merged_info[key] = value
            elif isinstance(value, dict) and isinstance(merged_info[key], dict):
                # 递归合并字典
                merged_info[key] = self._merge_information(merged_info[key], value)
        
        return merged_info


# 全局上下文管理器实例
conversation_context_manager = ConversationContextManager()