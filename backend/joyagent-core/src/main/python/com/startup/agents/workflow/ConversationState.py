#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话状态定义
基于LangGraph的状态管理
"""

from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langgraph.graph.message import add_messages
from datetime import datetime
from loguru import logger


class ConversationState(TypedDict):
    """对话状态类型定义"""
    
    # 消息历史 - 使用LangGraph的消息管理
    messages: Annotated[List[Dict[str, Any]], add_messages]
    
    # 会话信息
    session_id: str
    request_id: str
    user_query: str
    
    # 项目上下文 - 增强的上下文管理
    project_context: Dict[str, Any]
    project_description: str
    project_type: str
    
    # 智能体结果存储 - 结构化存储
    agent_results: Dict[str, Any]
    
    # 当前智能体信息
    current_agent: str
    next_agent: Optional[str]
    
    # 工作流控制
    workflow_stage: str  # "start", "analyzing", "routing", "completed"
    should_continue: bool
    
    # 用户意图和路由信息
    user_intent: str
    requested_agents: List[str]
    completed_agents: List[str]
    
    # 流式输出控制
    is_streaming: bool
    stream_events: List[Dict[str, Any]]
    
    # 对话历史和上下文传递 - 新增
    conversation_history: List[Dict[str, Any]]
    context_summary: str  # 当前对话的上下文摘要
    shared_context: Dict[str, Any]  # 智能体间共享的上下文
    
    # 双智能体协作扩展
    collaboration_signals: List[Dict[str, Any]]  # 协作信号队列
    scoring_state: Dict[str, Any]  # 评分智能体状态
    guidance_state: Dict[str, Any]  # 引导智能体状态
    active_collaboration: bool  # 是否处于协作模式
    collaboration_mode: str  # 协作模式：'sequential', 'parallel', 'interactive'
    collaboration_summary: Dict[str, Any]  # 协作摘要
    
    # 多层次记忆系统扩展
    working_memory: Dict[str, Any]  # 工作记忆 (当前任务相关)
    short_term_memory: List[Dict[str, Any]]  # 短期记忆 (当前会话)
    medium_term_memory: Dict[str, Any]  # 中期记忆 (用户历史会话)
    long_term_memory: Dict[str, Any]  # 长期记忆 (用户画像和模式)
    
    # 双智能体协作记忆增强
    collaboration_memory: Dict[str, Any]  # 协作模式和效果记忆
    hypothesis_memory: Dict[str, Any]  # 假设验证历史记忆
    learning_memory: Dict[str, Any]  # 跨会话学习记忆
    validation_patterns: Dict[str, Any]  # 验证模式记忆
    user_preferences: Dict[str, Any]  # 用户偏好记忆
    
    # 元数据
    metadata: Dict[str, Any]
    created_at: str
    updated_at: str


def create_initial_state(
    session_id: str,
    request_id: str,
    user_query: str,
    project_description: str = "",
    project_type: str = "",
    is_streaming: bool = True
) -> ConversationState:
    """创建初始对话状态"""
    
    now = datetime.now().isoformat()
    
    return ConversationState(
        messages=[],
        session_id=session_id,
        request_id=request_id,
        user_query=user_query,
        project_context={},
        project_description=project_description,
        project_type=project_type,
        agent_results={},
        current_agent="",
        next_agent=None,
        workflow_stage="start",
        should_continue=True,
        user_intent="",
        requested_agents=[],
        completed_agents=[],
        is_streaming=is_streaming,
        stream_events=[],
        conversation_history=[],
        context_summary="",
        shared_context={},
        # 双智能体协作初始化
        collaboration_signals=[],
        scoring_state={},
        guidance_state={},
        active_collaboration=False,
        collaboration_mode="sequential",
        collaboration_summary={},
        
        # 多层次记忆系统初始化
        working_memory={},
        short_term_memory=[],
        medium_term_memory={},
        long_term_memory={},
        
        # 双智能体协作记忆初始化
        collaboration_memory={},
        hypothesis_memory={},
        learning_memory={},
        validation_patterns={},
        user_preferences={},
        metadata={},
        created_at=now,
        updated_at=now
    )


def update_state_timestamp(state: ConversationState) -> ConversationState:
    """更新状态时间戳"""
    state["updated_at"] = datetime.now().isoformat()
    return state


def add_agent_result(
    state: ConversationState, 
    agent_name: str, 
    result: Any
) -> ConversationState:
    """添加智能体结果"""
    state["agent_results"][agent_name] = result
    if agent_name not in state["completed_agents"]:
        state["completed_agents"].append(agent_name)
    return update_state_timestamp(state)


def add_stream_event(
    state: ConversationState,
    event_type: str,
    content: Any,
    agent_name: str = ""
) -> ConversationState:
    """添加流式事件"""
    event = {
        "type": event_type,
        "content": content,
        "agent": agent_name,
        "timestamp": datetime.now().isoformat()
    }
    state["stream_events"].append(event)
    return update_state_timestamp(state)


def get_project_context_summary(state: ConversationState) -> str:
    """获取项目上下文摘要"""
    context_parts = []
    
    if state["project_description"]:
        context_parts.append(f"项目描述: {state['project_description']}")
    
    if state["project_type"]:
        context_parts.append(f"项目类型: {state['project_type']}")
    
    # 添加已完成的分析结果摘要
    for agent_name, result in state["agent_results"].items():
        if isinstance(result, dict) and "summary" in result:
            context_parts.append(f"{agent_name}分析: {result['summary']}")
    
    return "\n".join(context_parts) if context_parts else "暂无项目上下文信息"


def should_continue_workflow(state: ConversationState) -> bool:
    """判断工作流是否应该继续"""
    return (
        state["should_continue"] and 
        state["workflow_stage"] != "completed" and
        len(state["completed_agents"]) < len(state["requested_agents"])
    )


def build_context_for_agent(state: ConversationState, agent_name: str) -> str:
    """为特定智能体构建上下文信息"""
    context_parts = []
    
    # 基础项目信息
    context_parts.append(f"项目描述: {state['project_description'] or state['user_query']}")
    
    if state.get("project_type"):
        context_parts.append(f"项目类型: {state['project_type']}")
    
    # 添加之前智能体的分析结果
    if state["agent_results"]:
        context_parts.append("\n=== 之前的分析结果 ===")
        
        for completed_agent, result in state["agent_results"].items():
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
                    if "project_overview" in result_data:
                        overview = result_data["project_overview"]
                        if isinstance(overview, dict):
                            context_parts.append(f"\n{completed_agent}项目概览:")
                            context_parts.append(f"- 描述: {overview.get('description', '')}")
                            context_parts.append(f"- 分类: {overview.get('category', '')}")
                            context_parts.append(f"- 复杂度: {overview.get('complexity', '')}")
                    
                    if "functional_requirements" in result_data:
                        func_reqs = result_data["functional_requirements"]
                        if isinstance(func_reqs, list) and func_reqs:
                            context_parts.append(f"\n主要功能需求: {', '.join(func_reqs[:3])}")
    
    # 添加对话历史摘要
    if state.get("context_summary"):
        context_parts.append(f"\n=== 对话上下文 ===\n{state['context_summary']}")
    
    return "\n".join(context_parts)


def update_context_summary(state: ConversationState, agent_name: str, result: Dict[str, Any]) -> ConversationState:
    """更新对话上下文摘要"""
    summary_parts = []
    
    # 保留现有摘要的关键部分
    if state.get("context_summary"):
        existing_summary = state["context_summary"]
        if len(existing_summary) > 200:
            existing_summary = existing_summary[:200] + "..."
        summary_parts.append(existing_summary)
    
    # 添加新的分析结果摘要
    if result.get("success") and "result" in result:
        result_data = result["result"]
        if isinstance(result_data, dict):
            if "project_overview" in result_data:
                overview = result_data["project_overview"]
                if isinstance(overview, dict):
                    summary_parts.append(f"{agent_name}: {overview.get('description', '')[:100]}...")
            elif "content" in result_data:
                content = result_data["content"]
                summary_parts.append(f"{agent_name}: {content[:100]}...")
    elif result.get("content"):
        content = result["content"]
        summary_parts.append(f"{agent_name}: {content[:100]}...")
    
    # 更新状态
    state["context_summary"] = "\n".join(summary_parts)
    return state


def add_to_conversation_history(
    state: ConversationState, 
    role: str, 
    content: str, 
    agent_name: str = "",
    metadata: Dict[str, Any] = None
) -> ConversationState:
    """添加到对话历史"""
    history_entry = {
        "role": role,
        "content": content,
        "agent": agent_name,
        "timestamp": datetime.now().isoformat(),
        "metadata": metadata or {}
    }
    
    state["conversation_history"].append(history_entry)
    
    # 限制历史记录长度，保持最近的20条
    if len(state["conversation_history"]) > 20:
        state["conversation_history"] = state["conversation_history"][-20:]
    
    return state


def get_relevant_context_for_agent(state: ConversationState, agent_name: str) -> Dict[str, Any]:
    """获取与特定智能体相关的上下文"""
    relevant_context = {
        "project_info": state.get("project_description", "") or state.get("user_query", ""),
        "project_type": state.get("project_type", ""),
        "previous_analyses": {},
        "conversation_context": state.get("context_summary", "")
    }
    
    # 根据智能体类型添加相关的前置分析结果
    if agent_name == "swot_analysis_agent":
        # SWOT分析需要需求分析的结果
        if "requirement_analysis_agent" in state["agent_results"]:
            relevant_context["previous_analyses"]["requirement_analysis"] = state["agent_results"]["requirement_analysis_agent"]
    
    elif agent_name == "business_canvas_agent":
        # 商业画布需要需求分析和SWOT分析的结果
        for dep_agent in ["requirement_analysis_agent", "swot_analysis_agent"]:
            if dep_agent in state["agent_results"]:
                relevant_context["previous_analyses"][dep_agent.replace("_agent", "")] = state["agent_results"][dep_agent]
    
    return relevant_context


# ==================== 双智能体协作相关函数 ====================

def add_collaboration_signal(
    state: ConversationState,
    signal_type: str,
    data: Dict[str, Any],
    source_agent: str,
    target_agent: str = ""
) -> ConversationState:
    """添加协作信号"""
    signal = {
        "type": signal_type,
        "data": data,
        "source": source_agent,
        "target": target_agent,
        "timestamp": datetime.now().isoformat(),
        "processed": False
    }
    state["collaboration_signals"].append(signal)
    return update_state_timestamp(state)


def get_unprocessed_signals(state: ConversationState, target_agent: str = "") -> List[Dict[str, Any]]:
    """获取未处理的协作信号"""
    unprocessed = []
    for signal in state["collaboration_signals"]:
        if not signal.get("processed", False):
            if not target_agent or signal.get("target") == target_agent or signal.get("target") == "":
                unprocessed.append(signal)
    return unprocessed


def mark_signal_processed(state: ConversationState, signal_timestamp: str) -> ConversationState:
    """标记信号为已处理"""
    for signal in state["collaboration_signals"]:
        if signal["timestamp"] == signal_timestamp:
            signal["processed"] = True
            break
    return update_state_timestamp(state)


def update_agent_state(
    state: ConversationState,
    agent_name: str,
    agent_state_data: Dict[str, Any]
) -> ConversationState:
    """更新智能体状态"""
    if agent_name == "entrepreneurship_guidance_agent":
        state["guidance_state"].update(agent_state_data)
    elif agent_name == "scoring_agent":
        state["scoring_state"].update(agent_state_data)
    
    return update_state_timestamp(state)


def mark_agent_completed(
    state: ConversationState,
    agent_name: str
) -> ConversationState:
    """将智能体标记为已完成"""
    if "completed_agents" not in state:
        state["completed_agents"] = []
    
    if agent_name not in state["completed_agents"]:
        state["completed_agents"].append(agent_name)
        logger.info(f"智能体 {agent_name} 已标记为完成")
    
    return update_state_timestamp(state)


def get_collaboration_summary(state: ConversationState) -> Dict[str, Any]:
    """获取协作摘要"""
    return {
        "active_collaboration": state.get("active_collaboration", False),
        "collaboration_mode": state.get("collaboration_mode", "sequential"),
        "signals_count": len(state.get("collaboration_signals", [])),
        "unprocessed_signals": len(get_unprocessed_signals(state)),
        "guidance_state_keys": list(state.get("guidance_state", {}).keys()),
        "scoring_state_keys": list(state.get("scoring_state", {}).keys()),
        "last_updated": state.get("updated_at", "")
    }


def enable_collaboration_mode(
    state: ConversationState,
    mode: str = "dual_agent"
) -> ConversationState:
    """启用协作模式"""
    state["active_collaboration"] = True
    state["collaboration_mode"] = mode
    state["workflow_stage"] = "collaboration"
    
    # 初始化协作状态
    if not state.get("guidance_state"):
        state["guidance_state"] = {
            "current_stage": "initialization",
            "hypotheses": {},
            "validation_progress": {}
        }
    
    if not state.get("scoring_state"):
        state["scoring_state"] = {
            "hypothesis_scores": {},
            "risk_alerts": [],
            "display_readiness": False
        }
    
    return update_state_timestamp(state)


def disable_collaboration_mode(state: ConversationState) -> ConversationState:
    """禁用协作模式"""
    state["active_collaboration"] = False
    state["collaboration_mode"] = "sequential"
    return update_state_timestamp(state)


# ==================== 多层次记忆管理函数 ====================

def add_to_working_memory(
    state: ConversationState,
    key: str,
    data: Any,
    priority: str = "normal"
) -> ConversationState:
    """添加到工作记忆"""
    state["working_memory"][key] = {
        "data": data,
        "priority": priority,
        "timestamp": datetime.now().isoformat(),
        "access_count": 0
    }
    return update_state_timestamp(state)


def get_from_working_memory(state: ConversationState, key: str) -> Optional[Any]:
    """从工作记忆获取数据"""
    if key in state["working_memory"]:
        # 增加访问计数
        state["working_memory"][key]["access_count"] += 1
        state["working_memory"][key]["last_accessed"] = datetime.now().isoformat()
        return state["working_memory"][key]["data"]
    return None


def add_to_short_term_memory(
    state: ConversationState,
    memory_item: Dict[str, Any],
    max_items: int = 50
) -> ConversationState:
    """添加到短期记忆"""
    memory_entry = {
        **memory_item,
        "timestamp": datetime.now().isoformat(),
        "session_id": state["session_id"]
    }
    
    state["short_term_memory"].append(memory_entry)
    
    # 限制短期记忆大小
    if len(state["short_term_memory"]) > max_items:
        # 移除最旧的记忆项
        state["short_term_memory"] = state["short_term_memory"][-max_items:]
    
    return update_state_timestamp(state)


def promote_to_medium_term_memory(
    state: ConversationState,
    key: str,
    data: Dict[str, Any],
    importance_score: float = 0.5
) -> ConversationState:
    """提升到中期记忆"""
    if key not in state["medium_term_memory"]:
        state["medium_term_memory"][key] = {
            "sessions": [],
            "patterns": {},
            "importance_score": importance_score,
            "created_at": datetime.now().isoformat()
        }
    
    # 添加当前会话数据
    session_data = {
        "session_id": state["session_id"],
        "data": data,
        "timestamp": datetime.now().isoformat(),
        "importance_score": importance_score
    }
    
    state["medium_term_memory"][key]["sessions"].append(session_data)
    state["medium_term_memory"][key]["last_updated"] = datetime.now().isoformat()
    
    # 更新重要性评分
    current_score = state["medium_term_memory"][key]["importance_score"]
    state["medium_term_memory"][key]["importance_score"] = (current_score + importance_score) / 2
    
    return update_state_timestamp(state)


def consolidate_to_long_term_memory(
    state: ConversationState,
    pattern_key: str,
    pattern_data: Dict[str, Any],
    confidence_score: float = 0.7
) -> ConversationState:
    """整合到长期记忆"""
    if pattern_key not in state["long_term_memory"]:
        state["long_term_memory"][pattern_key] = {
            "pattern": pattern_data,
            "confidence_score": confidence_score,
            "evidence_count": 1,
            "created_at": datetime.now().isoformat(),
            "last_reinforced": datetime.now().isoformat()
        }
    else:
        # 强化现有模式
        existing_pattern = state["long_term_memory"][pattern_key]
        existing_pattern["evidence_count"] += 1
        existing_pattern["last_reinforced"] = datetime.now().isoformat()
        
        # 更新置信度评分
        current_confidence = existing_pattern["confidence_score"]
        new_confidence = min(1.0, current_confidence + (confidence_score * 0.1))
        existing_pattern["confidence_score"] = new_confidence
        
        # 合并模式数据
        existing_pattern["pattern"].update(pattern_data)
    
    return update_state_timestamp(state)


# ==================== 双智能体协作记忆函数 ====================

def remember_collaboration_outcome(
    state: ConversationState,
    collaboration_mode: str,
    project_type: str,
    outcome_metrics: Dict[str, Any]
) -> ConversationState:
    """记忆协作结果"""
    outcome_key = f"{collaboration_mode}_{project_type}"
    
    if "collaboration_outcomes" not in state["collaboration_memory"]:
        state["collaboration_memory"]["collaboration_outcomes"] = {}
    
    if outcome_key not in state["collaboration_memory"]["collaboration_outcomes"]:
        state["collaboration_memory"]["collaboration_outcomes"][outcome_key] = {
            "total_sessions": 0,
            "success_rate": 0.0,
            "average_metrics": {},
            "best_practices": []
        }
    
    outcome_data = state["collaboration_memory"]["collaboration_outcomes"][outcome_key]
    outcome_data["total_sessions"] += 1
    
    # 更新成功率
    if outcome_metrics.get("success", False):
        current_successes = outcome_data["success_rate"] * (outcome_data["total_sessions"] - 1)
        outcome_data["success_rate"] = (current_successes + 1) / outcome_data["total_sessions"]
    
    # 更新平均指标
    for metric, value in outcome_metrics.items():
        if isinstance(value, (int, float)):
            if metric not in outcome_data["average_metrics"]:
                outcome_data["average_metrics"][metric] = value
            else:
                current_avg = outcome_data["average_metrics"][metric]
                outcome_data["average_metrics"][metric] = (
                    (current_avg * (outcome_data["total_sessions"] - 1) + value) / 
                    outcome_data["total_sessions"]
                )
    
    return update_state_timestamp(state)


def remember_hypothesis_validation(
    state: ConversationState,
    hypothesis_id: str,
    hypothesis_type: str,
    validation_method: str,
    validation_result: Dict[str, Any]
) -> ConversationState:
    """记忆假设验证"""
    validation_key = f"{hypothesis_type}_{validation_method}"
    
    if "validation_history" not in state["hypothesis_memory"]:
        state["hypothesis_memory"]["validation_history"] = {}
    
    if validation_key not in state["hypothesis_memory"]["validation_history"]:
        state["hypothesis_memory"]["validation_history"][validation_key] = {
            "total_validations": 0,
            "success_rate": 0.0,
            "average_quality": 0.0,
            "common_patterns": [],
            "lessons_learned": []
        }
    
    validation_data = state["hypothesis_memory"]["validation_history"][validation_key]
    validation_data["total_validations"] += 1
    
    # 更新成功率
    if validation_result.get("success", False):
        current_successes = validation_data["success_rate"] * (validation_data["total_validations"] - 1)
        validation_data["success_rate"] = (current_successes + 1) / validation_data["total_validations"]
    
    # 更新平均质量
    quality_score = validation_result.get("quality_score", 0.5)
    current_quality = validation_data["average_quality"]
    validation_data["average_quality"] = (
        (current_quality * (validation_data["total_validations"] - 1) + quality_score) / 
        validation_data["total_validations"]
    )
    
    # 记录具体验证实例
    validation_instance = {
        "hypothesis_id": hypothesis_id,
        "result": validation_result,
        "timestamp": datetime.now().isoformat(),
        "session_id": state["session_id"]
    }
    
    if "instances" not in validation_data:
        validation_data["instances"] = []
    
    validation_data["instances"].append(validation_instance)
    
    # 限制实例数量
    if len(validation_data["instances"]) > 20:
        validation_data["instances"] = validation_data["instances"][-20:]
    
    return update_state_timestamp(state)


def remember_user_preference(
    state: ConversationState,
    preference_type: str,
    preference_value: Any,
    confidence: float = 0.7
) -> ConversationState:
    """记忆用户偏好"""
    if preference_type not in state["user_preferences"]:
        state["user_preferences"][preference_type] = {
            "value": preference_value,
            "confidence": confidence,
            "evidence_count": 1,
            "last_updated": datetime.now().isoformat()
        }
    else:
        # 更新现有偏好
        existing_pref = state["user_preferences"][preference_type]
        existing_pref["evidence_count"] += 1
        existing_pref["last_updated"] = datetime.now().isoformat()
        
        # 如果新偏好与现有偏好一致，增加置信度
        if existing_pref["value"] == preference_value:
            existing_pref["confidence"] = min(1.0, existing_pref["confidence"] + 0.1)
        else:
            # 如果不一致，根据证据强度调整
            if confidence > existing_pref["confidence"]:
                existing_pref["value"] = preference_value
                existing_pref["confidence"] = confidence
    
    return update_state_timestamp(state)


def get_memory_summary(state: ConversationState) -> Dict[str, Any]:
    """获取记忆系统摘要"""
    return {
        "working_memory_items": len(state.get("working_memory", {})),
        "short_term_memory_items": len(state.get("short_term_memory", [])),
        "medium_term_memory_keys": list(state.get("medium_term_memory", {}).keys()),
        "long_term_memory_patterns": len(state.get("long_term_memory", {})),
        "collaboration_memory_outcomes": len(
            state.get("collaboration_memory", {}).get("collaboration_outcomes", {})
        ),
        "hypothesis_validations": len(
            state.get("hypothesis_memory", {}).get("validation_history", {})
        ),
        "user_preferences": list(state.get("user_preferences", {}).keys()),
        "last_updated": state.get("updated_at", "")
    }