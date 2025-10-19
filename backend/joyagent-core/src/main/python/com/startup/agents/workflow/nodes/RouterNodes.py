#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
路由节点实现
智能的条件路由和工作流控制
"""

import re
from typing import Dict, Any, List
from loguru import logger

from ..ConversationState import ConversationState, add_stream_event, update_state_timestamp
from com.jd.genie.agent.llm.LLMService import llm_service


class RouterNodes:
    """路由节点集合"""
    
    def __init__(self):
        # 智能体映射
        self.agent_mapping = {
            "requirement_analysis": "需求分析",
            "swot_analysis": "SWOT分析", 
            "business_canvas": "商业模式画布",
            "policy_matching": "政策匹配",
            "incubator_recommendation": "孵化器推荐",
            "entrepreneurship_guidance": "创业引导",
            "scoring_analysis": "评分分析",
            "dual_agent_collaboration": "双智能体协作"
        }
        
        # 智能体依赖关系
        self.agent_dependencies = {
            "swot_analysis": ["requirement_analysis"],  # SWOT分析依赖需求分析
            "business_canvas": ["requirement_analysis"],  # 商业画布依赖需求分析
            "policy_matching": [],  # 政策匹配可独立执行
            "incubator_recommendation": []  # 孵化器推荐可独立执行
        }
    
    async def intent_analysis_node(self, state: ConversationState) -> ConversationState:
        """意图分析节点 - 分析用户意图并确定需要的智能体"""
        logger.info(f"[{state['request_id']}] 执行意图分析")
        
        state["current_agent"] = "intent_analyzer"
        state["workflow_stage"] = "routing"
        
        # 发送分析开始事件
        if state["is_streaming"]:
            state = add_stream_event(state, "start", "正在分析您的需求...", "intent_analyzer")
        
        try:
            # 使用LLM分析用户意图
            intent_result = await self._analyze_user_intent(state["user_query"])
            
            # 更新状态
            state["user_intent"] = intent_result["intent"]
            state["requested_agents"] = intent_result["agents"]
            state["project_description"] = intent_result.get("project_description", state["user_query"])
            state["project_type"] = intent_result.get("project_type", "")
            
            # 发送分析结果事件
            if state["is_streaming"]:
                analysis_message = f"已识别您的需求：{intent_result['intent']}\n将为您提供：{', '.join([self.agent_mapping.get(a, a) for a in intent_result['agents']])}"
                state = add_stream_event(state, "progress", analysis_message, "intent_analyzer")
            
            logger.info(f"[{state['request_id']}] 意图分析完成: {intent_result}")
            
        except Exception as e:
            logger.error(f"意图分析失败: {e}")
            # 使用默认策略
            state["user_intent"] = "创业项目分析"
            state["requested_agents"] = ["requirement_analysis"]
            state["project_description"] = state["user_query"]
            
            if state["is_streaming"]:
                state = add_stream_event(state, "progress", "将为您提供需求分析服务", "intent_analyzer")
        
        return update_state_timestamp(state)
    
    async def workflow_router_node(self, state: ConversationState) -> ConversationState:
        """工作流路由节点 - 决定下一个执行的智能体"""
        logger.info(f"[{state['request_id']}] 执行工作流路由")
        
        state["current_agent"] = "workflow_router"
        state["workflow_stage"] = "routing"
        
        # 确定下一个要执行的智能体
        next_agent = self._determine_next_agent(state)
        
        if next_agent:
            state["next_agent"] = next_agent
            state["should_continue"] = True
            
            if state["is_streaming"]:
                agent_name = self.agent_mapping.get(next_agent, next_agent)
                state = add_stream_event(state, "progress", f"准备执行{agent_name}...", "workflow_router")
        else:
            state["next_agent"] = None
            state["should_continue"] = False
            state["workflow_stage"] = "completed"
            
            if state["is_streaming"]:
                state = add_stream_event(state, "progress", "所有分析已完成", "workflow_router")
        
        logger.info(f"[{state['request_id']}] 路由决定: next_agent={next_agent}")
        
        return update_state_timestamp(state)
    
    def workflow_condition(self, state: ConversationState) -> str:
        """工作流条件判断 - 返回下一个节点名称"""
        
        # 如果工作流已完成
        if not state["should_continue"] or state["workflow_stage"] == "completed":
            return "END"
        
        # 如果还没有分析用户意图
        if not state["user_intent"] or not state["requested_agents"]:
            return "intent_analysis"
        
        # 检查是否需要双智能体协作
        collaboration_decision = self._should_use_collaboration(state)
        if collaboration_decision["use_collaboration"]:
            if collaboration_decision["mode"] == "dual_agent":
                return "dual_agent_collaboration"
            elif collaboration_decision["mode"] == "guidance_only":
                return "entrepreneurship_guidance"
            elif collaboration_decision["mode"] == "scoring_only":
                return "scoring_analysis"
        
        # 获取下一个智能体
        next_agent = state.get("next_agent")
        
        if next_agent:
            return next_agent
        else:
            # 需要路由决策
            return "workflow_router"
    
    def agent_condition(self, state: ConversationState) -> str:
        """智能体执行后的条件判断"""
        
        current_agent = state.get("current_agent", "")
        
        # 如果是双智能体协作相关的节点，直接结束
        if current_agent in ["entrepreneurship_guidance_agent", "scoring_agent", "dual_agent_collaboration", "collaboration_coordinator"]:
            return "END"
        
        # 如果处于协作模式，检查协作状态
        if state.get("active_collaboration", False):
            return self._collaboration_agent_condition(state)
        
        # 检查是否还有未完成的智能体
        remaining_agents = set(state["requested_agents"]) - set(state["completed_agents"])
        
        if remaining_agents:
            return "workflow_router"  # 继续路由到下一个智能体
        else:
            return "END"  # 所有智能体都已完成
    
    def _should_use_collaboration(self, state: ConversationState) -> Dict[str, Any]:
        """判断是否需要使用双智能体协作"""
        user_intent = state.get("user_intent", "").lower()
        user_query = state.get("user_query", "").lower()
        requested_agents = state.get("requested_agents", [])
        
        # 检查是否明确要求创业指导或评分分析
        guidance_keywords = ["创业指导", "假设验证", "创业分析", "创业建议", "创业咨询"]
        scoring_keywords = ["评分", "评估", "风险", "预警", "打分", "分析评价"]
        
        has_guidance_intent = any(keyword in user_intent or keyword in user_query for keyword in guidance_keywords)
        has_scoring_intent = any(keyword in user_intent or keyword in user_query for keyword in scoring_keywords)
        
        # 检查请求的智能体列表
        has_guidance_agent = "entrepreneurship_guidance" in requested_agents
        has_scoring_agent = "scoring_analysis" in requested_agents
        has_dual_collaboration = "dual_agent_collaboration" in requested_agents
        
        # 评估项目复杂度
        project_complexity = self._assess_project_complexity(state)
        
        # 决策逻辑
        if has_dual_collaboration or (has_guidance_agent and has_scoring_agent):
            return {
                "use_collaboration": True,
                "mode": "dual_agent",
                "reason": "explicit_dual_agent_request"
            }
        
        elif has_guidance_intent and has_scoring_intent:
            return {
                "use_collaboration": True,
                "mode": "dual_agent",
                "reason": "both_intents_detected"
            }
        
        elif has_guidance_agent or has_guidance_intent:
            if project_complexity > 0.7:
                return {
                    "use_collaboration": True,
                    "mode": "dual_agent",
                    "reason": "complex_project_needs_scoring"
                }
            else:
                return {
                    "use_collaboration": True,
                    "mode": "guidance_only",
                    "reason": "guidance_focused"
                }
        
        elif has_scoring_agent or has_scoring_intent:
            return {
                "use_collaboration": True,
                "mode": "scoring_only",
                "reason": "scoring_focused"
            }
        
        elif project_complexity > 0.8:
            return {
                "use_collaboration": True,
                "mode": "dual_agent",
                "reason": "high_complexity_project"
            }
        
        return {
            "use_collaboration": False,
            "mode": "sequential",
            "reason": "standard_workflow_sufficient"
        }
    
    def _assess_project_complexity(self, state: ConversationState) -> float:
        """评估项目复杂度"""
        user_query = state.get("user_query", "")
        project_description = state.get("project_description", "")
        
        complexity_score = 0.0
        
        # 基于文本长度
        text_length = len(user_query) + len(project_description)
        if text_length > 500:
            complexity_score += 0.3
        elif text_length > 200:
            complexity_score += 0.2
        
        # 基于关键词
        complex_keywords = [
            "技术", "算法", "平台", "生态", "商业模式", "融资", "团队",
            "市场", "竞争", "用户", "产品", "服务", "创新", "战略"
        ]
        
        keyword_count = sum(1 for keyword in complex_keywords 
                          if keyword in user_query or keyword in project_description)
        complexity_score += min(keyword_count * 0.1, 0.5)
        
        # 基于多个概念的提及
        concepts = ["需求", "市场", "商业", "技术", "团队", "资金", "风险"]
        concept_count = sum(1 for concept in concepts 
                          if concept in user_query or concept in project_description)
        
        if concept_count >= 4:
            complexity_score += 0.3
        elif concept_count >= 2:
            complexity_score += 0.2
        
        return min(complexity_score, 1.0)
    
    def _collaboration_agent_condition(self, state: ConversationState) -> str:
        """协作模式下的智能体条件判断"""
        current_agent = state.get("current_agent", "")
        collaboration_mode = state.get("collaboration_mode", "sequential")
        
        # 检查协作信号
        unprocessed_signals = state.get("collaboration_signals", [])
        has_unprocessed = any(not signal.get("processed", False) for signal in unprocessed_signals)
        
        if has_unprocessed:
            return "collaboration_coordinator"
        
        # 根据当前智能体和协作模式决定下一步
        if current_agent == "entrepreneurship_guidance":
            scoring_state = state.get("scoring_state", {})
            if scoring_state.get("display_readiness", False):
                return "collaboration_coordinator"
            elif collaboration_mode == "parallel":
                return "END"  # 并行模式下各自完成
            else:
                return "scoring_analysis"  # 顺序模式下继续评分
        
        elif current_agent == "scoring_analysis":
            if collaboration_mode == "interactive":
                return "collaboration_coordinator"
            else:
                return "END"
        
        elif current_agent == "dual_agent_collaboration":
            return "collaboration_coordinator"
        
        elif current_agent == "collaboration_coordinator":
            # 检查是否需要继续协作
            guidance_state = state.get("guidance_state", {})
            scoring_state = state.get("scoring_state", {})
            
            if (guidance_state.get("status") == "completed" and 
                scoring_state.get("status") == "completed"):
                return "END"
            else:
                return "workflow_router"
        
        return "END"
    
    async def _analyze_user_intent(self, user_query: str) -> Dict[str, Any]:
        """使用LLM分析用户意图"""
        
        system_prompt = """你是一个智能的创业助手路由器。根据用户的查询，分析他们的意图并推荐合适的智能体服务。

可用的智能体服务：
1. requirement_analysis - 需求分析：分析项目需求、可行性、复杂度
2. swot_analysis - SWOT分析：分析优势、劣势、机会、威胁
3. business_canvas - 商业模式画布：设计商业模式的九大要素
4. policy_matching - 政策匹配：匹配相关的创业政策和补贴
5. incubator_recommendation - 孵化器推荐：推荐合适的孵化器和加速器
6. entrepreneurship_guidance - 创业引导：基于假设验证的创业指导
7. scoring_analysis - 评分分析：假设验证状态追踪和风险预警
8. dual_agent_collaboration - 双智能体协作：创业引导和评分分析的协作模式

请分析用户意图并返回JSON格式的结果：
{
    "intent": "用户意图描述",
    "agents": ["推荐的智能体列表"],
    "project_description": "提取的项目描述",
    "project_type": "项目类型"
}

注意：
- 如果用户明确要求特定分析，只返回对应的智能体
- 如果用户描述了一个项目但没有明确要求，推荐需求分析
- 如果用户要求全面分析，可以推荐多个智能体
- agents列表按执行优先级排序"""

        user_prompt = f"""用户查询：{user_query}

请分析用户意图并推荐合适的智能体服务。"""

        try:
            response = await llm_service.generate_response(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.3,
                max_tokens=500
            )
            
            # 尝试解析JSON响应
            import json
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                result = json.loads(json_str)
                
                # 验证和清理结果
                if "agents" not in result:
                    result["agents"] = ["requirement_analysis"]
                
                # 确保智能体名称有效
                valid_agents = []
                for agent in result["agents"]:
                    if agent in self.agent_mapping:
                        valid_agents.append(agent)
                
                if not valid_agents:
                    valid_agents = ["requirement_analysis"]
                
                result["agents"] = valid_agents
                return result
            
        except Exception as e:
            logger.warning(f"LLM意图分析失败: {e}")
        
        # 使用规则基础的备用分析
        return self._rule_based_intent_analysis(user_query)
    
    def _rule_based_intent_analysis(self, user_query: str) -> Dict[str, Any]:
        """基于规则的意图分析（备用方案）"""
        
        query_lower = user_query.lower()
        
        # 关键词匹配
        if any(keyword in query_lower for keyword in ["swot", "优势", "劣势", "机会", "威胁"]):
            return {
                "intent": "SWOT分析需求",
                "agents": ["requirement_analysis", "swot_analysis"],
                "project_description": user_query,
                "project_type": "创业项目"
            }
        
        if any(keyword in query_lower for keyword in ["商业模式", "画布", "商业计划"]):
            return {
                "intent": "商业模式设计需求",
                "agents": ["requirement_analysis", "business_canvas"],
                "project_description": user_query,
                "project_type": "创业项目"
            }
        
        if any(keyword in query_lower for keyword in ["政策", "补贴", "扶持", "优惠"]):
            return {
                "intent": "政策匹配需求",
                "agents": ["policy_matching"],
                "project_description": user_query,
                "project_type": "创业项目"
            }
        
        if any(keyword in query_lower for keyword in ["孵化器", "加速器", "投资", "融资"]):
            return {
                "intent": "孵化器推荐需求",
                "agents": ["incubator_recommendation"],
                "project_description": user_query,
                "project_type": "创业项目"
            }
        
        # 双智能体协作关键词
        if any(keyword in query_lower for keyword in ["创业引导", "假设验证", "风险评估", "评分", "协作"]):
            return {
                "intent": "创业引导和评分分析需求",
                "agents": ["dual_agent_collaboration"],
                "project_description": user_query,
                "project_type": "创业项目"
            }
        
        # 如果用户要求全面分析，使用双智能体协作
        if any(keyword in query_lower for keyword in ["全面", "完整", "深度", "系统"]):
            return {
                "intent": "全面创业分析需求",
                "agents": ["dual_agent_collaboration"],
                "project_description": user_query,
                "project_type": "创业项目"
            }
        
        # 默认返回需求分析
        return {
            "intent": "项目需求分析",
            "agents": ["requirement_analysis"],
            "project_description": user_query,
            "project_type": "创业项目"
        }
    
    def _determine_next_agent(self, state: ConversationState) -> str:
        """确定下一个要执行的智能体"""
        
        # 获取还未完成的智能体
        remaining_agents = [
            agent for agent in state["requested_agents"] 
            if agent not in state["completed_agents"]
        ]
        
        if not remaining_agents:
            return None
        
        # 检查依赖关系，优先执行没有依赖或依赖已满足的智能体
        for agent in remaining_agents:
            dependencies = self.agent_dependencies.get(agent, [])
            
            # 检查依赖是否都已完成
            if all(dep in state["completed_agents"] for dep in dependencies):
                return agent
        
        # 如果所有剩余智能体都有未满足的依赖，返回第一个
        # 这种情况通常不应该发生，但作为安全措施
        return remaining_agents[0]
    
    def _collaboration_agent_condition(self, state: ConversationState) -> str:
        """协作模式下的智能体条件判断"""
        current_agent = state.get("current_agent", "")
        collaboration_mode = state.get("collaboration_mode", "sequential")
        
        # 检查协作信号
        unprocessed_signals = state.get("collaboration_signals", [])
        has_unprocessed = any(not signal.get("processed", False) for signal in unprocessed_signals)
        
        if has_unprocessed:
            return "collaboration_coordinator"
        
        # 根据当前智能体和协作模式决定下一步
        if current_agent == "entrepreneurship_guidance":
            scoring_state = state.get("scoring_state", {})
            if scoring_state.get("display_readiness", False):
                return "collaboration_coordinator"
            elif collaboration_mode == "parallel":
                return "END"  # 并行模式下各自完成
            else:
                return "scoring_analysis"  # 顺序模式下继续评分
        
        elif current_agent == "scoring_analysis":
            if collaboration_mode == "interactive":
                return "collaboration_coordinator"
            else:
                return "END"
        
        elif current_agent == "dual_agent_collaboration":
            return "collaboration_coordinator"
        
        elif current_agent == "collaboration_coordinator":
            # 检查是否需要继续协作
            guidance_state = state.get("guidance_state", {})
            scoring_state = state.get("scoring_state", {})
            
            if (guidance_state.get("status") == "completed" and 
                scoring_state.get("status") == "completed"):
                return "END"
            else:
                return "workflow_router"
        
        return "END"