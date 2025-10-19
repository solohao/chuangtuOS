#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
结构化报告生成器
生成JSON格式的结构化报告数据，供前端模板渲染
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
        
        logger.info(f"已保存调试数据到文件: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"保存调试数据到文件失败: {e}")
        return ""


def build_structured_prompt() -> str:
    """构建结构化数据提取的系统提示词"""
    return """你是一位专业的创业项目评估专家，擅长分析创业项目的四层假设并提供结构化的评分和建议。

你的任务：基于对话历史，分析项目并输出结构化的JSON数据，供前端系统渲染为美观的报告。

⚠️ 重要：你必须输出有效的JSON格式，绝对不能输出HTML、Markdown或其他格式！

四层假设评估框架：
1. 需求假设（Problem-Solution Fit）：问题真实性、痛点强度、解决方案匹配度
2. 市场假设（Product-Market Fit）：市场规模、竞争态势、差异化优势  
3. 商业假设（Business Model Fit）：盈利模式、成本结构、收入来源
4. 执行假设（Execution Fit）：团队能力、资源配置、执行计划

评分标准：
- 0-3分：不合格，存在严重问题
- 4-6分：基本合格，存在明显缺陷
- 7-8分：良好，有一定优势但仍有改进空间
- 9-10分：优秀，具有显著优势

输出格式要求：
1. 必须是有效的JSON格式
2. 所有字符串字段必须用双引号包围
3. 数组和对象结构必须正确
4. 评分必须是0-10之间的数字
5. 不要包含任何注释或额外说明

JSON结构示例：
{
  "projectInfo": {
    "name": "项目名称",
    "description": "项目描述",
    "industry": "行业",
    "stage": "发展阶段"
  },
  "scores": {
    "demand": 7.5,
    "market": 6.8,
    "business": 8.2,
    "execution": 7.0
  },
  "analysis": {
    "demand": {
      "score": 7.5,
      "strengths": ["优势1", "优势2"],
      "weaknesses": ["不足1", "不足2"],
      "recommendations": ["建议1", "建议2"]
    },
    "market": {
      "score": 6.8,
      "strengths": ["优势1"],
      "weaknesses": ["不足1"],
      "recommendations": ["建议1"]
    },
    "business": {
      "score": 8.2,
      "strengths": ["优势1"],
      "weaknesses": ["不足1"],
      "recommendations": ["建议1"]
    },
    "execution": {
      "score": 7.0,
      "strengths": ["优势1"],
      "weaknesses": ["不足1"],
      "recommendations": ["建议1"]
    }
  },
  "overall": {
    "averageScore": 7.375,
    "grade": "B",
    "summary": "综合评估总结",
    "keyFindings": ["关键发现1", "关键发现2"]
  },
  "recommendations": {
    "immediate": ["立即行动建议1"],
    "shortTerm": ["短期建议1"],
    "longTerm": ["长期建议1"]
  },
  "risks": {
    "high": [
      {
        "title": "高风险标题",
        "description": "风险描述",
        "mitigation": "应对措施"
      }
    ],
    "medium": [],
    "low": []
  }
}

分析原则：
- 基于客观事实进行评估
- 提供具体的分析和建议
- 确保所有数组至少有一个元素（如果确实没有，可以用空数组）
- 评分要合理且有依据
- 保持专业和建设性的语调"""


async def generate_structured_report(
    conversation_content: str,
    session_id: Optional[str] = None
) -> AsyncGenerator[Dict[str, Any], None]:
    """生成结构化报告数据"""
    try:
        # 并发保护
        if session_id and session_id in GENERATING_SESSIONS:
            yield {
                "type": "warning",
                "message": "report_generation_in_progress",
                "session_id": session_id
            }
            return
            
        if session_id:
            GENERATING_SESSIONS.add(session_id)

        if not llm_service:
            yield {
                "type": "error",
                "message": "LLM服务未初始化，无法生成报告",
                "session_id": session_id
            }
            return

        # 保存输入数据
        save_debug_data(conversation_content, "input_conversation")

        # 发送开始事件
        yield {
            "type": "report_start",
            "session_id": session_id,
            "message": "开始分析对话内容..."
        }

        # 构建任务描述
        task_prompt = f"""基于以下创业项目对话历史，分析项目并输出结构化的JSON数据：

对话历史：
{conversation_content}

请严格按照系统提示词中的JSON格式输出分析结果。确保：
1. 输出有效的JSON格式
2. 所有评分基于实际对话内容
3. 提供具体、有价值的分析和建议
4. 不要编造不存在的信息

输出JSON数据："""

        # 发送数据提取进度
        yield {
            "type": "report_progress",
            "session_id": session_id,
            "message": "正在提取结构化数据...",
            "progress": 20
        }

        # 调用LLM生成结构化数据
        accumulated_content = ""
        
        async for chunk in llm_service.generate_response_stream(
            prompt=task_prompt,
            system_prompt=build_structured_prompt(),
            model=llm_service.get_entrepreneurship_model(),
            temperature=0.1,
            max_tokens=4000,
        ):
            if chunk:
                accumulated_content += chunk

        # 发送解析进度
        yield {
            "type": "report_progress",
            "session_id": session_id,
            "message": "正在解析数据结构...",
            "progress": 60
        }

        # 保存原始输出
        save_debug_data(accumulated_content, "llm_raw_output")

        # 清理和解析JSON
        cleaned_content = clean_json_content(accumulated_content)
        save_debug_data(cleaned_content, "cleaned_json")

        try:
            report_data = json.loads(cleaned_content)
            
            # 验证和补充数据结构
            validated_data = validate_and_enhance_data(report_data, session_id)
            
            # 保存最终数据
            save_debug_data(json.dumps(validated_data, ensure_ascii=False, indent=2), "final_report_data")

            # 发送完成事件
            yield {
                "type": "report_complete",
                "session_id": session_id,
                "message": "报告生成完成",
                "data": validated_data,
                "progress": 100
            }

        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}")
            logger.error(f"原始内容: {cleaned_content[:500]}...")
            
            # 尝试提取部分数据或使用默认结构
            fallback_data = create_fallback_report(conversation_content, session_id)
            
            yield {
                "type": "report_complete",
                "session_id": session_id,
                "message": "报告生成完成（使用默认结构）",
                "data": fallback_data,
                "progress": 100,
                "warning": "LLM输出格式异常，使用默认报告结构"
            }

    except Exception as e:
        logger.error(f"[{session_id}] 结构化报告生成失败: {e}")
        yield {
            "type": "error",
            "message": f"报告生成失败: {str(e)}",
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


def validate_and_enhance_data(data: dict, session_id: str) -> dict:
    """验证和增强报告数据结构"""
    # 确保基本结构存在
    if "projectInfo" not in data:
        data["projectInfo"] = {
            "name": "未命名项目",
            "description": "暂无描述",
            "industry": "未知行业",
            "stage": "未知阶段"
        }

    if "scores" not in data:
        data["scores"] = {"demand": 5.0, "market": 5.0, "business": 5.0, "execution": 5.0}

    # 计算平均分和等级
    scores = data["scores"]
    avg_score = (scores.get("demand", 0) + scores.get("market", 0) + 
                scores.get("business", 0) + scores.get("execution", 0)) / 4
    
    grade = "D"
    if avg_score >= 9: grade = "A"
    elif avg_score >= 7: grade = "B"
    elif avg_score >= 5: grade = "C"

    # 确保overall结构
    if "overall" not in data:
        data["overall"] = {}
    data["overall"]["averageScore"] = round(avg_score, 1)
    data["overall"]["grade"] = grade
    
    if "summary" not in data["overall"]:
        data["overall"]["summary"] = f"该项目综合评分为{avg_score:.1f}分，评级为{grade}级。"
    
    if "keyFindings" not in data["overall"]:
        data["overall"]["keyFindings"] = ["分析基于当前对话内容", "建议进一步完善项目信息"]

    # 确保元数据
    data["metadata"] = {
        "generatedAt": datetime.now().isoformat(),
        "version": "1.0",
        "sessionId": session_id or "unknown"
    }

    return data


def create_fallback_report(conversation_content: str, session_id: str) -> dict:
    """创建备用报告结构"""
    return {
        "projectInfo": {
            "name": "项目分析报告",
            "description": "基于对话内容的基础分析",
            "industry": "待确定",
            "stage": "初期"
        },
        "scores": {
            "demand": 6.0,
            "market": 6.0,
            "business": 6.0,
            "execution": 6.0
        },
        "analysis": {
            "demand": {
                "score": 6.0,
                "strengths": ["需要更多信息进行详细分析"],
                "weaknesses": ["对话内容不足以进行深入评估"],
                "recommendations": ["建议提供更多项目细节"]
            },
            "market": {
                "score": 6.0,
                "strengths": ["需要更多信息进行详细分析"],
                "weaknesses": ["对话内容不足以进行深入评估"],
                "recommendations": ["建议提供更多市场信息"]
            },
            "business": {
                "score": 6.0,
                "strengths": ["需要更多信息进行详细分析"],
                "weaknesses": ["对话内容不足以进行深入评估"],
                "recommendations": ["建议提供更多商业模式信息"]
            },
            "execution": {
                "score": 6.0,
                "strengths": ["需要更多信息进行详细分析"],
                "weaknesses": ["对话内容不足以进行深入评估"],
                "recommendations": ["建议提供更多执行计划信息"]
            }
        },
        "overall": {
            "averageScore": 6.0,
            "grade": "C",
            "summary": "基于当前对话内容的初步分析。建议提供更多详细信息以获得更准确的评估。",
            "keyFindings": [
                "对话内容提供了基础的项目信息",
                "需要更多具体细节来进行深入分析",
                "建议在后续对话中补充关键信息"
            ]
        },
        "recommendations": {
            "immediate": ["明确项目的核心价值主张", "定义目标用户群体"],
            "shortTerm": ["进行市场调研", "完善商业模式"],
            "longTerm": ["制定详细的执行计划", "建立团队和资源配置"]
        },
        "risks": {
            "high": [],
            "medium": [
                {
                    "title": "信息不足",
                    "description": "当前对话内容无法支持深入的风险评估",
                    "mitigation": "建议提供更多项目详细信息"
                }
            ],
            "low": []
        },
        "metadata": {
            "generatedAt": datetime.now().isoformat(),
            "version": "1.0",
            "sessionId": session_id or "unknown"
        }
    }
