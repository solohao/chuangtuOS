#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI信息提取器
使用LLM进行结构化信息提取
"""

import json
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime

# 尝试导入loguru，如果失败则使用标准logging
try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

from com.jd.genie.agent.llm.LLMService import llm_service


class AIInformationExtractor:
    """AI驱动的信息提取器"""
    
    def __init__(self):
        self.extraction_config = {
            "temperature": 0.1,
            "max_tokens": 2000,
            "timeout_seconds": 30,
            "max_retries": 2
        }
        
        # 提取模板
        self.extraction_template = """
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
置信度评分说明：
- extraction_confidence: 提取准确性的置信度(0-1)
- information_completeness: 信息完整性评分(0-1)
- consistency_score: 信息一致性评分(0-1)
"""
    
    async def extract_structured_info(self, text: str, context: Dict[str, Any] = None, feedback_callback=None) -> Dict[str, Any]:
        """提取结构化信息 - 带实时反馈"""
        try:
            # 发送开始提取信号
            if feedback_callback:
                await feedback_callback({
                    "type": "extraction_start",
                    "message": "🔍 开始分析您的项目信息...",
                    "stage": "信息提取"
                })
            
            # 构建提取prompt
            prompt = self.extraction_template.format(text=text)
            
            # 如果有上下文，添加上下文信息
            if context:
                context_info = self._format_context(context)
                prompt += f"\n\n上下文信息：\n{context_info}"
                
                if feedback_callback:
                    await feedback_callback({
                        "type": "extraction_progress",
                        "message": "📋 结合历史对话上下文，进行深度分析...",
                        "stage": "上下文整合"
                    })
            
            if feedback_callback:
                await feedback_callback({
                    "type": "extraction_progress", 
                    "message": "🤖 调用AI分析引擎，识别关键信息...",
                    "stage": "AI分析"
                })
            
            # 调用LLM
            response = await llm_service.generate_response(
                prompt=prompt,
                system_prompt="你是一个专业的创业项目信息提取专家，能够从用户描述中准确提取结构化的项目信息。",
                temperature=self.extraction_config["temperature"],
                max_tokens=self.extraction_config["max_tokens"]
            )
            
            if feedback_callback:
                await feedback_callback({
                    "type": "extraction_progress",
                    "message": "⚙️ 解析和验证提取结果...",
                    "stage": "结果处理"
                })
            
            # 解析JSON响应 - 处理markdown代码块包装
            json_content = self._extract_json_from_response(response)
            extracted_info = json.loads(json_content)
            
            # 验证和清理数据
            cleaned_info = self._clean_extracted_info(extracted_info)
            
            # 发送提取完成信号，包含提取的信息
            if feedback_callback:
                extracted_summary = self._format_extraction_summary(cleaned_info)
                await feedback_callback({
                    "type": "extraction_complete",
                    "message": f"✅ 信息提取完成\n\n{extracted_summary}",
                    "stage": "提取完成",
                    "extracted_data": cleaned_info
                })
            
            logger.info(f"AI信息提取成功，置信度: {cleaned_info.get('confidence_scores', {}).get('extraction_confidence', 0)}")
            return cleaned_info
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}")
            if feedback_callback:
                await feedback_callback({
                    "type": "extraction_error",
                    "message": "❌ 信息解析出现问题，使用基础分析模式",
                    "error": str(e)
                })
            return self._get_empty_structure()
        except Exception as e:
            logger.error(f"AI信息提取失败: {e}")
            if feedback_callback:
                await feedback_callback({
                    "type": "extraction_error", 
                    "message": "❌ 信息提取失败，将基于基础信息进行分析",
                    "error": str(e)
                })
            return self._get_empty_structure()
    
    def _format_extraction_summary(self, extracted_info: Dict[str, Any]) -> str:
        """格式化提取结果摘要"""
        if not extracted_info:
            return "未能提取到有效信息"
        
        summary_parts = []
        confidence_scores = extracted_info.get("confidence_scores", {})
        
        # 添加置信度信息
        extraction_confidence = confidence_scores.get("extraction_confidence", 0)
        completeness = confidence_scores.get("information_completeness", 0)
        
        summary_parts.append(f"📊 **分析质量**")
        summary_parts.append(f"• 提取准确度: {extraction_confidence:.1%}")
        summary_parts.append(f"• 信息完整度: {completeness:.1%}")
        summary_parts.append("")
        
        # 分析提取到的主要信息
        key_info = []
        
        project_overview = extracted_info.get("project_overview", {})
        if project_overview and any(v for v in project_overview.values() if v):
            key_info.append("✅ 项目概述")
        
        problem_solution = extracted_info.get("problem_solution", {})
        if problem_solution and any(v for v in problem_solution.values() if v):
            key_info.append("✅ 问题与解决方案")
        
        market_info = extracted_info.get("market_info", {})
        if market_info and any(v for v in market_info.values() if v):
            key_info.append("✅ 市场信息")
        
        business_model = extracted_info.get("business_model", {})
        if business_model and any(v for v in business_model.values() if v):
            key_info.append("✅ 商业模式")
        
        if key_info:
            summary_parts.append("🎯 **识别到的信息类型**")
            summary_parts.extend(key_info)
        else:
            summary_parts.append("📝 **建议补充**")
            summary_parts.append("• 项目的具体描述")
            summary_parts.append("• 目标用户群体")
            summary_parts.append("• 解决的核心问题")
        
        return "\n".join(summary_parts)
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """格式化上下文信息"""
        context_parts = []
        
        if "conversation_history" in context:
            history = context["conversation_history"][-3:]  # 最近3轮对话
            context_parts.append(f"最近对话: {json.dumps(history, ensure_ascii=False)}")
        
        if "accumulated_info" in context:
            context_parts.append(f"已有信息: {json.dumps(context['accumulated_info'], ensure_ascii=False)}")
        
        return "\n".join(context_parts)
    
    def _clean_extracted_info(self, info: Dict[str, Any]) -> Dict[str, Any]:
        """清理和验证提取的信息"""
        cleaned = {}
        
        # 定义期望的结构
        expected_structure = {
            "project_overview": ["name", "type", "industry", "stage"],
            "problem_solution": ["problem_statement", "solution_approach", "value_proposition"],
            "market_info": ["target_users", "market_size", "competitors"],
            "product_details": ["core_features", "technology_stack", "unique_advantages"],
            "business_model": ["revenue_streams", "cost_structure", "pricing_strategy"],
            "team_resources": ["team_size", "key_skills", "funding_status"],
            "confidence_scores": ["extraction_confidence", "information_completeness", "consistency_score"]
        }
        
        # 清理每个部分
        for section, fields in expected_structure.items():
            cleaned[section] = {}
            section_data = info.get(section, {})
            
            for field in fields:
                value = section_data.get(field)
                
                # 清理空值
                if value is None or value == "" or value == []:
                    if field in ["target_users", "competitors", "core_features", "technology_stack", "unique_advantages", "revenue_streams", "cost_structure", "key_skills"]:
                        cleaned[section][field] = []
                    else:
                        cleaned[section][field] = ""
                else:
                    cleaned[section][field] = value
        
        # 确保置信度分数在合理范围内
        confidence_scores = cleaned.get("confidence_scores", {})
        for score_type in ["extraction_confidence", "information_completeness", "consistency_score"]:
            score = confidence_scores.get(score_type, 0.5)
            if not isinstance(score, (int, float)) or score < 0 or score > 1:
                confidence_scores[score_type] = 0.5
            else:
                confidence_scores[score_type] = float(score)
        
        return cleaned
    
    def _get_empty_structure(self) -> Dict[str, Any]:
        """获取空的信息结构 - 只返回真正的空结构"""
        return {
            "confidence_scores": {
                "extraction_confidence": 0.0,
                "information_completeness": 0.0,
                "consistency_score": 0.0
            }
        }
    
    async def extract_with_retry(self, text: str, context: Dict[str, Any] = None, feedback_callback=None) -> Dict[str, Any]:
        """带重试的信息提取"""
        max_retries = self.extraction_config["max_retries"]
        
        for attempt in range(max_retries + 1):
            try:
                result = await self.extract_structured_info(text, context, feedback_callback)
                
                # 检查提取质量
                confidence = result.get("confidence_scores", {}).get("extraction_confidence", 0)
                if confidence >= 0.3:  # 最低可接受置信度
                    return result
                elif attempt < max_retries:
                    logger.warning(f"提取质量不佳 (置信度: {confidence})，重试第 {attempt + 1} 次")
                    if feedback_callback:
                        await feedback_callback({
                            "type": "extraction_retry",
                            "message": f"⚠️ 提取质量不佳，正在重试第 {attempt + 1} 次...",
                            "stage": "信息提取重试"
                        })
                    continue
                else:
                    logger.warning(f"重试次数已用完，返回低质量结果")
                    return result
                    
            except Exception as e:
                if attempt < max_retries:
                    logger.warning(f"提取失败，重试第 {attempt + 1} 次: {e}")
                    if feedback_callback:
                        await feedback_callback({
                            "type": "extraction_retry",
                            "message": f"❌ 提取遇到问题，正在重试第 {attempt + 1} 次...",
                            "stage": "信息提取重试"
                        })
                    await asyncio.sleep(1)  # 等待1秒后重试
                else:
                    logger.error(f"提取最终失败: {e}")
                    return self._get_empty_structure()
        
        return self._get_empty_structure() 
   
    def _extract_json_from_response(self, response: str) -> str:
        """从LLM响应中提取JSON内容，处理markdown代码块包装"""
        
        # 去除首尾空白
        response = response.strip()
        
        # 如果响应以```json开头，提取代码块中的内容
        if response.startswith('```json'):
            # 查找第一个换行符后的内容
            start_index = response.find('\n') + 1
            # 查找最后一个```的位置
            end_index = response.rfind('```')
            
            if start_index > 0 and end_index > start_index:
                json_content = response[start_index:end_index].strip()
                logger.debug(f"从markdown代码块中提取JSON: {len(json_content)}字符")
                return json_content
        
        # 如果响应以```开头（不是json），也尝试提取
        elif response.startswith('```'):
            lines = response.split('\n')
            if len(lines) > 1:
                # 跳过第一行的```标记
                start_line = 1
                # 找到结束的```标记
                end_line = len(lines)
                for i in range(len(lines) - 1, 0, -1):
                    if lines[i].strip() == '```':
                        end_line = i
                        break
                
                json_content = '\n'.join(lines[start_line:end_line]).strip()
                logger.debug(f"从代码块中提取JSON: {len(json_content)}字符")
                return json_content
        
        # 如果没有代码块标记，查找JSON结构
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        
        if json_start != -1 and json_end > json_start:
            json_content = response[json_start:json_end].strip()
            logger.debug(f"从响应中提取JSON结构: {len(json_content)}字符")
            return json_content
        
        # 如果都没找到，返回原始响应
        logger.warning("未找到有效的JSON结构，返回原始响应")
        return response