#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
结构化改进建议生成器
生成JSON格式的结构化改进建议数据，供前端模板渲染
"""
import os
import asyncio
import json
import re
from datetime import datetime
from typing import Dict, Any, AsyncGenerator, Optional

import logging
logger = logging.getLogger(__name__)

# 导入LLM服务
try:
    from com.jd.genie.agent.llm.LLMService import LLMService
    llm_service = LLMService()
except ImportError as e:
    logger.warning(f"无法导入LLM服务: {e}")
    llm_service = None

# 导入提示词
from .suggestions_prompt import build_suggestions_prompt, build_suggestions_task_prompt

# 调试目录
DEBUG_DIR = os.path.join(os.path.dirname(__file__), "debug")
os.makedirs(DEBUG_DIR, exist_ok=True)

# 会话级生成锁
GENERATING_SESSIONS: set[str] = set()


def save_debug_data(content: str, prefix: str = "debug") -> str:
    """保存调试数据到文件"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{timestamp}.json"
        filepath = os.path.join(DEBUG_DIR, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        logger.info(f"已保存建议调试数据到文件: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"保存建议调试数据到文件失败: {e}")
        return ""


async def generate_structured_suggestions(
    conversation_content: str,
    session_id: Optional[str] = None
) -> AsyncGenerator[Dict[str, Any], None]:
    """生成结构化改进建议数据"""
    try:
        # 并发保护
        if session_id and session_id in GENERATING_SESSIONS:
            yield {
                "type": "warning",
                "message": "suggestions_generation_in_progress",
                "session_id": session_id
            }
            return
            
        if session_id:
            GENERATING_SESSIONS.add(session_id)

        if not llm_service:
            yield {
                "type": "error",
                "message": "LLM服务未初始化，无法生成改进建议",
                "session_id": session_id
            }
            return

        # 保存输入数据
        save_debug_data(conversation_content, "input_conversation")

        # 发送开始事件
        yield {
            "type": "suggestions_start",
            "session_id": session_id,
            "message": "开始分析项目现状..."
        }

        # 构建任务描述
        task_prompt = build_suggestions_task_prompt(conversation_content)

        # 发送分析进度
        yield {
            "type": "suggestions_progress",
            "session_id": session_id,
            "message": "正在分析项目阶段和挑战...",
            "progress": 20
        }

        # 调用LLM生成结构化数据
        accumulated_content = ""
        
        async for chunk in llm_service.generate_response_stream(
            prompt=task_prompt,
            system_prompt=build_suggestions_prompt(),
            model=llm_service.get_entrepreneurship_model(),
            temperature=0.2,  # 稍微降低温度确保结构化输出
            max_tokens=4500,  # 建议数据可能比较复杂，需要更多token
        ):
            if chunk:
                accumulated_content += chunk

        # 发送解析进度
        yield {
            "type": "suggestions_progress",
            "session_id": session_id,
            "message": "正在生成改进建议...",
            "progress": 60
        }

        # 保存原始输出
        save_debug_data(accumulated_content, "llm_raw_output")

        # 清理和解析JSON
        cleaned_content = clean_json_content(accumulated_content)
        save_debug_data(cleaned_content, "cleaned_json")

        # 发送最终处理进度
        yield {
            "type": "suggestions_progress",
            "session_id": session_id,
            "message": "正在整理建议数据...",
            "progress": 80
        }

        try:
            suggestions_data = json.loads(cleaned_content)
            
            # 验证和补充数据结构
            validated_data = validate_and_enhance_suggestions_data(suggestions_data, session_id or "unknown")
            
            # 保存最终数据
            save_debug_data(json.dumps(validated_data, ensure_ascii=False, indent=2), "final_suggestions_data")

            # 发送完成事件
            yield {
                "type": "suggestions_complete",
                "session_id": session_id,
                "message": "改进建议生成完成",
                "data": validated_data,
                "progress": 100
            }

        except json.JSONDecodeError as e:
            logger.error(f"建议JSON解析失败: {e}")
            logger.error(f"原始内容: {cleaned_content[:500]}...")
            
            # 尝试使用默认结构
            fallback_data = create_fallback_suggestions(conversation_content, session_id or "unknown")
            
            yield {
                "type": "suggestions_complete",
                "session_id": session_id,
                "message": "改进建议生成完成（使用默认结构）",
                "data": fallback_data,
                "progress": 100,
                "warning": "LLM输出格式异常，使用默认建议结构"
            }

    except Exception as e:
        logger.error(f"[{session_id}] 结构化建议生成失败: {e}")
        yield {
            "type": "error",
            "message": f"建议生成失败: {str(e)}",
            "session_id": session_id
        }
    finally:
        if session_id and session_id in GENERATING_SESSIONS:
            GENERATING_SESSIONS.discard(session_id)


def clean_json_content(content: str) -> str:
    """清理LLM输出，提取有效的JSON内容"""
    # 移除可能的Markdown代码块标记
    content = re.sub(r'```json\s*', '', content)
    content = re.sub(r'```\s*$', '', content)
    
    # 移除前后的说明文字，查找JSON对象
    json_match = re.search(r'\{.*\}', content, re.DOTALL)
    if json_match:
        content = json_match.group(0)
    
    # 清理常见的格式问题
    content = content.strip()
    
    return content


def validate_and_enhance_suggestions_data(data: dict, session_id: str) -> dict:
    """验证和增强建议数据结构"""
    # 确保基本结构存在
    if "projectAnalysis" not in data:
        data["projectAnalysis"] = {
            "stage": {
                "currentStage": "ideation",
                "stageProgress": 30,
                "completedTasks": ["项目概念确定"],
                "upcomingTasks": ["市场调研", "团队组建"],
                "blockers": ["需要更多市场信息"]
            },
            "strengths": ["有明确的创业想法"],
            "weaknesses": ["缺乏详细规划"],
            "opportunities": ["市场潜力待挖掘"],
            "threats": ["竞争环境不明"],
            "mainChallenges": ["如何验证市场需求"],
            "currentFocus": "完善项目概念"
        }

    if "suggestions" not in data:
        data["suggestions"] = {
            "immediate": [],
            "shortTerm": [],
            "longTerm": []
        }

    # 确保每个建议都有必要的字段
    for timeframe in ["immediate", "shortTerm", "longTerm"]:
        if timeframe not in data["suggestions"]:
            data["suggestions"][timeframe] = []
        
        for suggestion in data["suggestions"][timeframe]:
            if "id" not in suggestion:
                suggestion["id"] = f"{timeframe}_{len(data['suggestions'][timeframe])}"
            if "resources" not in suggestion:
                suggestion["resources"] = {"tools": [], "links": [], "contacts": []}

    # 确保路线图结构
    if "roadmap" not in data:
        data["roadmap"] = {
            "currentPhase": "项目起步阶段",
            "nextPhase": "市场验证阶段",
            "milestones": [],
            "criticalPath": ["概念验证", "市场调研", "产品开发"],
            "estimatedTimeline": "根据项目进展确定"
        }

    # 确保资源推荐结构
    if "resources" not in data:
        data["resources"] = {
            "tools": [],
            "learning": [],
            "networking": []
        }

    # 确保风险评估结构
    if "risks" not in data:
        data["risks"] = {
            "high": [],
            "medium": [],
            "low": []
        }

    # 确保成功指标结构
    if "successMetrics" not in data:
        data["successMetrics"] = {
            "shortTerm": [],
            "longTerm": []
        }

    # 确保元数据
    data["metadata"] = {
        "generatedAt": datetime.now().isoformat(),
        "version": "1.0",
        "sessionId": session_id or "unknown",
        "confidenceScore": 75,  # 默认可信度
        "dataQuality": "medium"
    }

    return data


def create_fallback_suggestions(conversation_content: str, session_id: str) -> dict:
    """创建备用建议结构"""
    return {
        "projectAnalysis": {
            "stage": {
                "currentStage": "ideation",
                "stageProgress": 40,
                "completedTasks": ["初步想法确定"],
                "upcomingTasks": ["深入市场调研", "竞品分析", "用户访谈"],
                "blockers": ["需要更多信息验证想法可行性"]
            },
            "strengths": ["有创业热情和初步想法"],
            "weaknesses": ["项目信息还不够详细"],
            "opportunities": ["市场机会待探索"],
            "threats": ["竞争环境需要进一步了解"],
            "mainChallenges": ["将想法转化为可行的商业模式"],
            "currentFocus": "完善项目概念和进行市场验证"
        },
        "suggestions": {
            "immediate": [
                {
                    "id": "market_research",
                    "title": "进行初步市场调研",
                    "description": "了解目标市场的基本情况和潜在需求",
                    "category": "市场分析",
                    "priority": "high",
                    "impact": "high",
                    "effort": "medium",
                    "timeline": "1-2周",
                    "actionItems": [
                        "定义目标用户群体",
                        "收集行业基础数据",
                        "分析市场规模和趋势",
                        "识别潜在竞争对手"
                    ],
                    "expectedOutcome": "获得市场基本认知和验证方向",
                    "successMetrics": ["完成市场调研报告", "识别5-10个目标用户"],
                    "resources": {
                        "tools": ["百度指数", "艾瑞咨询", "企查查"],
                        "links": ["市场调研方法指南"],
                        "contacts": ["行业专家", "潜在用户"]
                    }
                }
            ],
            "shortTerm": [
                {
                    "id": "business_model",
                    "title": "设计商业模式框架",
                    "description": "构建初步的商业模式和盈利方式",
                    "category": "商业规划",
                    "priority": "high",
                    "impact": "high",
                    "effort": "high",
                    "timeline": "1-2个月",
                    "actionItems": [
                        "绘制商业模式画布",
                        "分析价值主张",
                        "设计收入模式",
                        "评估成本结构"
                    ],
                    "expectedOutcome": "形成清晰的商业模式",
                    "successMetrics": ["完成商业模式画布", "确定核心价值主张"],
                    "resources": {
                        "tools": ["商业模式画布", "Miro", "Figma"],
                        "links": ["商业模式设计指南"],
                        "contacts": ["商业导师", "投资人"]
                    }
                }
            ],
            "longTerm": [
                {
                    "id": "team_building",
                    "title": "组建核心创业团队",
                    "description": "根据项目需求招募和组建核心团队",
                    "category": "团队建设",
                    "priority": "medium",
                    "impact": "high",
                    "effort": "high",
                    "timeline": "3-6个月",
                    "actionItems": [
                        "明确团队角色需求",
                        "制定招募计划",
                        "设计激励机制",
                        "建立团队文化"
                    ],
                    "expectedOutcome": "建立稳定的核心团队",
                    "successMetrics": ["招募核心成员3-5人", "建立团队协作机制"],
                    "resources": {
                        "tools": ["LinkedIn", "拉勾网", "Boss直聘"],
                        "links": ["团队建设指南"],
                        "contacts": ["HR专家", "创业社群"]
                    }
                }
            ]
        },
        "roadmap": {
            "currentPhase": "项目概念阶段",
            "nextPhase": "市场验证阶段",
            "milestones": [
                {
                    "id": "concept_validation",
                    "title": "概念验证完成",
                    "description": "完成项目概念的初步验证",
                    "targetDate": "1个月内",
                    "status": "pending",
                    "dependencies": ["市场调研", "用户访谈"],
                    "deliverables": ["验证报告", "改进方案"]
                },
                {
                    "id": "mvp_planning",
                    "title": "MVP规划完成",
                    "description": "完成最小可行产品的规划设计",
                    "targetDate": "3个月内",
                    "status": "pending",
                    "dependencies": ["概念验证", "技术评估"],
                    "deliverables": ["产品需求文档", "技术架构方案"]
                }
            ],
            "criticalPath": ["市场调研", "概念验证", "商业模式设计", "团队组建"],
            "estimatedTimeline": "6-12个月完成产品上线准备"
        },
        "resources": {
            "tools": [
                {
                    "name": "商业模式画布",
                    "category": "商业规划",
                    "description": "用于设计和分析商业模式的工具",
                    "cost": "free"
                },
                {
                    "name": "石墨文档",
                    "category": "协作工具", 
                    "description": "团队协作和文档管理工具",
                    "cost": "freemium"
                }
            ],
            "learning": [
                {
                    "title": "精益创业",
                    "type": "book",
                    "description": "学习精益创业方法论",
                    "difficulty": "beginner"
                },
                {
                    "title": "创业基础课程",
                    "type": "course",
                    "description": "系统学习创业知识和技能",
                    "difficulty": "beginner"
                }
            ],
            "networking": [
                {
                    "type": "创业社群",
                    "description": "加入创业者交流社群",
                    "suggestions": ["参加创业聚会", "加入在线社群", "寻找创业导师"]
                }
            ]
        },
        "risks": {
            "high": [],
            "medium": [
                {
                    "title": "市场需求不确定",
                    "description": "项目概念的市场需求还需要进一步验证",
                    "probability": 60,
                    "impact": 70,
                    "mitigation": ["深入市场调研", "用户访谈", "小规模测试"]
                }
            ],
            "low": []
        },
        "successMetrics": {
            "shortTerm": [
                {
                    "metric": "市场调研完成度",
                    "target": "100%",
                    "timeframe": "2周内",
                    "measurement": "调研报告完成"
                }
            ],
            "longTerm": [
                {
                    "metric": "商业模式确定",
                    "target": "完成商业模式画布",
                    "timeframe": "2个月内",
                    "measurement": "商业模式文档完成"
                }
            ]
        },
        "metadata": {
            "generatedAt": datetime.now().isoformat(),
            "version": "1.0",
            "sessionId": session_id or "unknown",
            "confidenceScore": 60,
            "dataQuality": "low"
        }
    }
