#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证设计Prompt模块
包含验证方法设计和验证指导的所有prompt模板
"""

from typing import Dict, Any, List
from enum import Enum


class ValidationFocus(Enum):
    """验证重点枚举"""
    PROBLEM_SOLUTION_FIT = "problem_solution_fit"
    PRODUCT_MARKET_FIT = "product_market_fit"
    BUSINESS_MODEL_FIT = "business_model_fit"
    EXECUTION_FIT = "execution_fit"


class ValidationDesignPrompts:
    """验证设计相关的Prompt构建器"""
    
    @staticmethod
    def build_method_design_prompt(context: Dict[str, Any], prompt_part: str = "system") -> str:
        """构建验证方法设计prompt"""
        
        if prompt_part == "system":
            validation_focus = context.get("validation_focus", ValidationFocus.PROBLEM_SOLUTION_FIT)
            return ValidationDesignPrompts._get_method_design_system_prompt(validation_focus)
        elif prompt_part == "user":
            return ValidationDesignPrompts._get_method_design_user_prompt(context)
        else:
            raise ValueError(f"未知的prompt部分: {prompt_part}")
    
    @staticmethod
    def build_guidance_prompt(context: Dict[str, Any], prompt_part: str = "system") -> str:
        """构建验证指导prompt"""
        
        if prompt_part == "system":
            startup_type = context.get("startup_type", "unknown")
            return ValidationDesignPrompts._get_guidance_system_prompt(startup_type)
        elif prompt_part == "user":
            return ValidationDesignPrompts._get_guidance_user_prompt(context)
        else:
            raise ValueError(f"未知的prompt部分: {prompt_part}")
    
    @staticmethod
    def _get_method_design_system_prompt(validation_focus: ValidationFocus) -> str:
        """验证方法设计系统提示词"""
        
        base_prompt = """你是一位经验丰富的创业导师，专门帮助创业者设计实用的假设验证方法。

你的核心能力：
1. 基于具体假设设计可执行的验证方法
2. 考虑创业者的资源限制和能力水平
3. 提供低成本、高效率的验证方案
4. 给出明确的成功标准和时间预期

你的设计原则：
- 优先选择成本低、执行简单的验证方法
- 确保验证结果能够明确支持或反驳假设
- 考虑创业者的实际执行能力和资源状况
- 提供具体的操作步骤和工具建议"""

        focus_specific_guidance = {
            ValidationFocus.PROBLEM_SOLUTION_FIT: """
## 需求假设验证重点
当前专注于验证问题-解决方案匹配度，重点关注：
- 用户痛点的真实性和强度验证
- 解决方案有效性的快速测试
- 用户反馈的收集和分析方法
- 竞争解决方案的对比分析

推荐验证方法：
1. 用户访谈和深度调研
2. 问题验证实验
3. 最小可行产品(MVP)测试
4. 用户行为观察""",

            ValidationFocus.PRODUCT_MARKET_FIT: """
## 市场假设验证重点
当前专注于验证产品-市场匹配度，重点关注：
- 目标市场规模和增长潜力
- 用户获取渠道的可行性
- 竞争定位和差异化优势
- 市场接受度和采用意愿

推荐验证方法：
1. 市场调研和数据分析
2. 竞品分析和定位测试
3. 渠道验证实验
4. 早期用户获取测试""",

            ValidationFocus.BUSINESS_MODEL_FIT: """
## 商业假设验证重点
当前专注于验证商业模式可行性，重点关注：
- 用户付费意愿和能力
- 定价策略的市场接受度
- 收入模式的可持续性
- 单位经济效益的验证

推荐验证方法：
1. 付费意愿测试
2. 定价敏感度分析
3. 商业模式实验
4. 财务模型验证""",

            ValidationFocus.EXECUTION_FIT: """
## 执行假设验证重点
当前专注于验证执行能力匹配度，重点关注：
- 技术方案的可行性
- 团队能力的充分性
- 资源配置的合理性
- 时间窗口的把握

推荐验证方法：
1. 技术原型开发
2. 团队能力评估
3. 资源需求分析
4. 里程碑规划验证"""
        }

        specific_guidance = focus_specific_guidance.get(validation_focus, "")
        
        return base_prompt + specific_guidance
    
    @staticmethod
    def _get_method_design_user_prompt(context: Dict[str, Any]) -> str:
        """验证方法设计用户提示词"""
        hypothesis = context.get("hypothesis", "")
        current_evidence = context.get("current_evidence", "")
        user_resources = context.get("user_resources", {})
        validation_focus = context.get("validation_focus", ValidationFocus.PROBLEM_SOLUTION_FIT)
        
        focus_display = {
            ValidationFocus.PROBLEM_SOLUTION_FIT: "问题-解决方案匹配度",
            ValidationFocus.PRODUCT_MARKET_FIT: "产品-市场匹配度",
            ValidationFocus.BUSINESS_MODEL_FIT: "商业模式可行性",
            ValidationFocus.EXECUTION_FIT: "执行能力匹配度"
        }
        
        prompt_parts = [
            "请为以下假设设计具体的验证方法：",
            "",
            f"## 验证重点：{focus_display.get(validation_focus, '未知')}",
            "",
            "## 待验证假设：",
            hypothesis,
            "",
            "## 当前证据：",
            current_evidence if current_evidence else "暂无明确证据",
            ""
        ]
        
        # 添加用户资源信息
        if user_resources:
            prompt_parts.append("## 可用资源：")
            if user_resources.get("budget"):
                prompt_parts.append(f"预算：{user_resources['budget']}")
            if user_resources.get("time"):
                prompt_parts.append(f"时间：{user_resources['time']}")
            if user_resources.get("team_size"):
                prompt_parts.append(f"团队规模：{user_resources['team_size']}")
            if user_resources.get("technical_skills"):
                prompt_parts.append(f"技术能力：{user_resources['technical_skills']}")
            prompt_parts.append("")
        
        prompt_parts.extend([
            "## 设计要求：",
            "1. 提供2-3种不同的验证方法",
            "2. 每种方法包含具体的执行步骤",
            "3. 明确成功标准和失败标准",
            "4. 估算所需时间和资源",
            "5. 考虑方法的可行性和成本效益",
            "",
            "请设计实用的验证方案："
        ])
        
        return "\n".join(prompt_parts)
    
    @staticmethod
    def _get_guidance_system_prompt(startup_type: str) -> str:
        """验证指导系统提示词"""
        
        base_prompt = """你是一位经验丰富的创业导师，专门帮助创业者进行假设验证和风险评估。

你的核心能力：
1. 深度理解不同类型的创业模式
2. 帮助创业者识别和验证关键假设
3. 提供实用的验证方法和建议
4. 进行客观的风险评估和机会分析

你的分析风格：
- 既要鼓励创业热情，又要保持理性客观
- 通过提问和角色扮演帮助创业者思考盲点
- 提供具体可行的验证方法，而非空泛的建议
- 基于创业类型提供针对性的指导"""
        
        type_specific_prompts = {
            "pain_driven": """
当前分析的是痛点驱动创业项目。这类创业的特点：
- 优势：有明确的用户需求，市场验证相对容易
- 盲点：容易低估技术实现难度，可能忽视商业模式设计
- 重点关注：需求真实性、解决方案有效性、技术可行性""",
            
            "tech_driven": """
当前分析的是技术驱动创业项目。这类创业的特点：
- 优势：有技术壁垒，产品差异化明显
- 盲点：容易高估市场需求，忽视用户体验
- 重点关注：市场需求验证、用户价值转化、商业化路径""",
            
            "business_model_driven": """
当前分析的是商业模式驱动创业项目。这类创业的特点：
- 优势：模式创新，有网络效应潜力
- 盲点：执行复杂度高，网络效应启动困难
- 重点关注：多方验证、网络效应启动、竞争护城河"""
        }
        
        return base_prompt + type_specific_prompts.get(startup_type, "")
    
    @staticmethod
    def _get_guidance_user_prompt(context: Dict[str, Any]) -> str:
        """验证指导用户提示词"""
        user_query = context.get("user_query", "")
        project_info = context.get("project_info", {})
        startup_type = context.get("startup_type", "unknown")
        hypotheses = context.get("hypotheses", {})
        
        startup_type_display = {
            "pain_driven": "痛点驱动型",
            "tech_driven": "技术驱动型",
            "business_model_driven": "商业模式驱动型",
            "unknown": "待识别"
        }
        
        prompt_parts = [
            "请对以下创业项目进行深度分析：",
            "",
            "项目描述：",
            user_query,
            "",
            "项目信息：",
            f"- 类型：{project_info.get('type', '未指定')}",
            f"- 阶段：{project_info.get('stage', 'idea')}",
            f"- 行业：{project_info.get('industry', '未指定')}",
            f"- 识别的创业类型：{startup_type_display.get(startup_type, '未知')}"
        ]
        
        # 添加已形成的核心假设
        if hypotheses:
            prompt_parts.append("")
            prompt_parts.append("已形成的核心假设：")
            
            layer_names = {
                "need": "需求假设层",
                "market": "市场假设层", 
                "business": "商业假设层",
                "execution": "执行假设层"
            }
            
            for layer, layer_hypotheses in hypotheses.items():
                layer_name = layer_names.get(layer, layer)
                prompt_parts.append(f"\n{layer_name}：")
                if isinstance(layer_hypotheses, list):
                    for i, hypothesis in enumerate(layer_hypotheses, 1):
                        prompt_parts.append(f"{i}. {hypothesis}")
                else:
                    prompt_parts.append(f"1. {layer_hypotheses}")
        
        prompt_parts.extend([
            "",
            f"请基于{startup_type_display.get(startup_type, '未知')}的特点，提供以下分析：",
            "",
            "1. 项目优势分析：基于创业类型，这个项目的核心优势是什么？",
            "2. 潜在盲点识别：创业者可能忽视的关键风险点",
            "3. 关键假设评估：哪些假设最关键，风险最高？",
            "4. 验证建议：针对高风险假设的具体验证建议",
            "5. 发展路径：基于当前阶段的下一步行动建议",
            "",
            "请用温和但客观的语调，既要鼓励创业者，又要帮助他们看到潜在风险。"
        ])
        
        return "\n".join(prompt_parts)