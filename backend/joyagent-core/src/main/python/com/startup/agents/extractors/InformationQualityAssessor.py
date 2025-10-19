#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
信息质量评估器
AI驱动的信息质量评估
"""

import json
from typing import Dict, Any, Optional, List
from datetime import datetime

# 尝试导入loguru，如果失败则使用标准logging
try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

from com.jd.genie.agent.llm.LLMService import llm_service


class InformationQualityAssessor:
    """信息质量评估器"""
    
    def __init__(self):
        self.assessment_config = {
            "temperature": 0.1,
            "max_tokens": 1000
        }
        
        self.assessment_template = """
请评估以下创业项目信息的质量：

项目信息：
{info}

评估维度：
1. 完整性：信息是否充分完整
2. 准确性：信息是否准确可信
3. 一致性：信息间是否逻辑一致
4. 相关性：信息是否与创业分析相关
5. 可操作性：信息是否足以支持决策

请返回JSON格式的评估结果：
{{
    "overall_score": 0.85,
    "dimension_scores": {{
        "completeness": 0.80,
        "accuracy": 0.90,
        "consistency": 0.85,
        "relevance": 0.90,
        "actionability": 0.75
    }},
    "missing_critical_info": ["具体的市场规模数据", "竞争对手分析"],
    "quality_issues": ["收入模式描述过于模糊"],
    "improvement_suggestions": ["建议补充具体的用户调研数据"],
    "confidence_level": "high"
}}
"""
    
    async def assess_quality(self, info: Dict[str, Any]) -> Dict[str, Any]:
        """AI驱动的信息质量评估"""
        
        try:
            prompt = self.assessment_template.format(
                info=json.dumps(info, ensure_ascii=False, indent=2)
            )
            
            response = await llm_service.generate_response(
                prompt=prompt,
                system_prompt="你是一个专业的信息质量评估专家，能够从多个维度准确评估创业项目信息的质量，并提供具体的改进建议。",
                temperature=self.assessment_config["temperature"],
                max_tokens=self.assessment_config["max_tokens"]
            )
            
            # 解析评估结果 - 处理markdown代码块包装
            json_content = self._extract_json_from_response(response)
            assessment = json.loads(json_content)
            
            # 验证和清理评估结果
            cleaned_assessment = self._clean_assessment(assessment)
            
            logger.info(f"信息质量评估完成，总分: {cleaned_assessment.get('overall_score', 0)}")
            return cleaned_assessment
            
        except Exception as e:
            logger.error(f"信息质量评估失败: {e}")
            return self._get_default_assessment()
    
    def _clean_assessment(self, assessment: Dict[str, Any]) -> Dict[str, Any]:
        """清理和验证评估结果"""
        
        cleaned = {
            "overall_score": self._validate_score(assessment.get("overall_score", 0.5)),
            "dimension_scores": {},
            "missing_critical_info": assessment.get("missing_critical_info", []),
            "quality_issues": assessment.get("quality_issues", []),
            "improvement_suggestions": assessment.get("improvement_suggestions", []),
            "confidence_level": assessment.get("confidence_level", "medium")
        }
        
        # 清理维度分数
        dimension_scores = assessment.get("dimension_scores", {})
        for dimension in ["completeness", "accuracy", "consistency", "relevance", "actionability"]:
            score = dimension_scores.get(dimension, 0.5)
            cleaned["dimension_scores"][dimension] = self._validate_score(score)
        
        # 确保置信度级别有效
        if cleaned["confidence_level"] not in ["low", "medium", "high"]:
            cleaned["confidence_level"] = "medium"
        
        return cleaned
    
    def _validate_score(self, score: Any) -> float:
        """验证分数在有效范围内"""
        try:
            score = float(score)
            return max(0.0, min(1.0, score))
        except (ValueError, TypeError):
            return 0.5
    
    def _get_default_assessment(self) -> Dict[str, Any]:
        """获取默认评估结果"""
        return {
            "overall_score": 0.5,
            "dimension_scores": {
                "completeness": 0.5,
                "accuracy": 0.5,
                "consistency": 0.5,
                "relevance": 0.5,
                "actionability": 0.5
            },
            "missing_critical_info": ["需要更多信息进行准确评估"],
            "quality_issues": ["信息质量评估失败"],
            "improvement_suggestions": ["请提供更详细的项目信息"],
            "confidence_level": "low"
        }
    
    def assess_completeness(self, info: Dict[str, Any]) -> float:
        """评估信息完整性"""
        
        total_fields = 0
        filled_fields = 0
        
        # 定义各部分的权重
        section_weights = {
            "project_overview": 0.2,
            "problem_solution": 0.25,
            "market_info": 0.2,
            "product_details": 0.15,
            "business_model": 0.15,
            "team_resources": 0.05
        }
        
        weighted_completeness = 0.0
        
        for section, weight in section_weights.items():
            section_data = info.get(section, {})
            section_completeness = self._calculate_section_completeness(section_data)
            weighted_completeness += section_completeness * weight
        
        return weighted_completeness
    
    def _calculate_section_completeness(self, section_data: Dict[str, Any]) -> float:
        """计算单个部分的完整性"""
        
        if not section_data:
            return 0.0
        
        total_fields = len(section_data)
        filled_fields = 0
        
        for field, value in section_data.items():
            if value and value != "" and value != []:
                filled_fields += 1
        
        return filled_fields / total_fields if total_fields > 0 else 0.0
    
    def identify_critical_gaps(self, info: Dict[str, Any]) -> List[str]:
        """识别关键信息缺口"""
        
        gaps = []
        
        # 检查关键字段
        critical_fields = {
            "problem_solution.problem_statement": "问题陈述",
            "problem_solution.solution_approach": "解决方案",
            "market_info.target_users": "目标用户",
            "product_details.core_features": "核心功能",
            "business_model.revenue_streams": "收入来源"
        }
        
        for field_path, field_name in critical_fields.items():
            if not self._get_nested_value(info, field_path):
                gaps.append(f"缺少{field_name}")
        
        return gaps
    
    def _get_nested_value(self, data: Dict[str, Any], path: str) -> Any:
        """获取嵌套字典的值"""
        keys = path.split('.')
        current = data
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None
        
        return current if current and current != "" and current != [] else None
    
    def _extract_json_from_response(self, response: str) -> str:
        """从LLM响应中提取JSON内容，处理markdown代码块包装"""
        
        # 去除首尾空白
        response = response.strip()
        
        # 如果响应以```json开头，提取代码块中的内容
        if response.startswith('```json'):
            start_index = response.find('\n') + 1
            end_index = response.rfind('```')
            
            if start_index > 0 and end_index > start_index:
                json_content = response[start_index:end_index].strip()
                logger.debug(f"从markdown代码块中提取JSON: {len(json_content)}字符")
                return json_content
        
        # 如果响应以```开头，也尝试提取
        elif response.startswith('```'):
            lines = response.split('\n')
            if len(lines) > 1:
                start_line = 1
                end_line = len(lines)
                for i in range(len(lines) - 1, 0, -1):
                    if lines[i].strip() == '```':
                        end_line = i
                        break
                
                json_content = '\n'.join(lines[start_line:end_line]).strip()
                logger.debug(f"从代码块中提取JSON: {len(json_content)}字符")
                return json_content
        
        # 查找JSON结构
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        
        if json_start != -1 and json_end > json_start:
            json_content = response[json_start:json_end].strip()
            logger.debug(f"从响应中提取JSON结构: {len(json_content)}字符")
            return json_content
        
        # 返回原始响应
        logger.warning("未找到有效的JSON结构，返回原始响应")
        return response