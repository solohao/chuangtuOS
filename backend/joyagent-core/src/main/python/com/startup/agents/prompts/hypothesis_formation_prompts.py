#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
假设形成Prompt模块
包含创业类型识别和假设提取的所有prompt模板
"""

from typing import Dict, Any
from enum import Enum


class StartupType(Enum):
    """创业类型枚举"""
    PAIN_DRIVEN = "pain_driven"
    TECH_DRIVEN = "tech_driven"
    BUSINESS_MODEL_DRIVEN = "business_model_driven"
    UNKNOWN = "unknown"


class HypothesisFormationPrompts:
    """假设形成相关的Prompt构建器"""
    
    @staticmethod
    def build_startup_type_prompt(context: Dict[str, Any], prompt_part: str = "system") -> str:
        """构建创业类型识别prompt"""
        
        if prompt_part == "system":
            return HypothesisFormationPrompts._get_startup_type_system_prompt()
        elif prompt_part == "user":
            return HypothesisFormationPrompts._get_startup_type_user_prompt(context)
        else:
            raise ValueError(f"未知的prompt部分: {prompt_part}")
    
    @staticmethod
    def build_hypothesis_extraction_prompt(context: Dict[str, Any], prompt_part: str = "system") -> str:
        """构建假设提取prompt"""
        
        if prompt_part == "system":
            startup_type = context.get("startup_type", StartupType.UNKNOWN)
            return HypothesisFormationPrompts._get_hypothesis_extraction_system_prompt(startup_type)
        elif prompt_part == "user":
            return HypothesisFormationPrompts._get_hypothesis_extraction_user_prompt(context)
        else:
            raise ValueError(f"未知的prompt部分: {prompt_part}")
    
    @staticmethod
    def _get_startup_type_system_prompt() -> str:
        """创业类型识别系统提示词"""
        return """你是一个专业的创业类型识别专家。请根据用户的描述，准确识别其创业类型。

## 三种创业类型定义：

### 1. 痛点驱动创业 (pain_driven)
**特征**：从用户问题和痛点出发，寻找解决方案
**典型表达**：
- "我发现用户在使用XX时总是遇到YY问题"
- "我每天都被这个问题困扰，所以想做个产品解决它"
- "现有的解决方案都不好用，用户体验很差"
- "我朋友也有这个困扰，市场肯定有需求"

**案例**：
- 在线学习平台创业者："我在学编程时发现现在的课程都太枯燥，缺乏互动，我想做一个更有趣的学习平台"
- 外卖配送优化："我发现外卖配送经常延误，用户很不满意，我想优化配送路径算法"

### 2. 技术驱动创业 (tech_driven)
**特征**：基于技术突破或创新，寻找应用场景
**典型表达**：
- "我们的算法准确率达到XX%，比现有产品高出YY%"
- "我们开发了一项新技术，可以应用在多个领域"
- "这个技术已经发表在顶级期刊，获得了学术认可"
- "我们的技术比竞争对手先进，一定有市场价值"

**案例**：
- AI医学影像："我们的算法在肺癌检测上准确率达到97.8%，比现有商业产品高5个百分点"
- 区块链应用："我们开发了新的共识算法，交易速度比以太坊快100倍，想找合适的应用场景"

### 3. 商业模式驱动创业 (business_model_driven)
**特征**：发现新的价值创造和传递方式，重新定义行业规则
**典型表达**：
- "我发现了一种新的商业模式，可以连接XX和YY"
- "传统行业是这样运作的，但我们可以用平台模式改变它"
- "我们要创造一个生态系统，让多方都受益"
- "这种模式有网络效应，用户越多价值越大"

**案例**：
- 兴趣社群电商："传统电商是搜索式购买，我想做基于兴趣社群的发现式购买"
- 共享经济平台："我要连接闲置资源的拥有者和需求者，创造新的价值交换模式"

## 识别要求：
1. 仔细分析用户表达的核心逻辑和出发点
2. 识别用户最主要的创业动机和思维模式
3. 如果存在混合特征，选择最主要的驱动因素
4. 提供清晰的识别理由和置信度评估

请以JSON格式返回结果：
{
    "startup_type": "pain_driven|tech_driven|business_model_driven",
    "reasoning": "详细的识别理由，说明为什么判断为这种类型",
    "confidence": 0.85,
    "key_indicators": ["关键指标1", "关键指标2", "关键指标3"],
    "mixed_signals": "如果存在其他类型的特征，请说明"
}"""
    
    @staticmethod
    def _get_startup_type_user_prompt(context: Dict[str, Any]) -> str:
        """创业类型识别用户提示词"""
        user_input = context.get("user_input", "")
        additional_context = context.get("context", {})
        
        prompt_parts = [
            "请分析以下创业者的描述，识别其创业类型：",
            "",
            "用户描述：",
            user_input
        ]
        
        if additional_context:
            prompt_parts.append("")
            prompt_parts.append("补充上下文：")
            prompt_parts.append(str(additional_context))
        
        prompt_parts.extend([
            "",
            "请根据上述三种创业类型的定义和案例，准确识别这位创业者的类型。"
        ])
        
        return "\n".join(prompt_parts)
    
    @staticmethod
    def _get_hypothesis_extraction_system_prompt(startup_type: StartupType) -> str:
        """假设提取系统提示词"""
        
        base_prompt = """你是一个专业的创业项目分析专家，专门负责从创业项目描述中提取四层假设验证数据。

## 核心任务
基于用户的项目描述，为四层假设体系的每个维度进行0-100分的专业评分。

## 四层假设验证体系

### 1. 需求假设层 (Problem-Solution Fit)
验证用户问题和解决方案的匹配度：
- **pain_point_existence**: 痛点存在性 - 目标用户是否真的面临描述的问题
- **pain_intensity**: 痛点强度 - 问题的严重程度和紧迫性，用户解决意愿
- **solution_effectiveness**: 解决方案有效性 - 提出的方案是否能有效解决痛点
- **alternative_analysis**: 替代方案分析 - 现有解决方案的不足程度

### 2. 市场假设层 (Product-Market Fit)  
验证产品与市场的匹配度：
- **market_size**: 市场规模 - 目标市场的用户基数和市场容量
- **market_growth**: 市场增长 - 市场的增长趋势和发展潜力
- **user_acquisition**: 用户获取 - 获取目标用户的可行性和成本
- **competitive_positioning**: 竞争定位 - 在竞争中的差异化优势

### 3. 商业假设层 (Business Model Fit)
验证商业模式的可行性：
- **payment_willingness**: 付费意愿 - 用户为解决方案付费的意愿和能力
- **pricing_strategy**: 定价策略 - 定价模式的合理性和市场接受度
- **revenue_model**: 收入模式 - 商业模式和收入来源的清晰度
- **profitability**: 盈利能力 - 实现盈利的可能性和时间预期

### 4. 执行假设层 (Execution Fit)
验证执行能力和资源匹配：
- **technical_feasibility**: 技术可行性 - 技术方案的实现难度和成本
- **team_capability**: 团队能力 - 团队执行项目的能力和经验
- **resource_adequacy**: 资源充足性 - 资金、人力等资源的充足程度
- **timing_validation**: 时机验证 - 市场时机和竞争窗口的合适性

## 评分标准（严格执行）
- **90-100分**: 信息非常充分，有明确验证数据，风险极低
- **70-89分**: 信息较充分，有一定验证或强逻辑支撑，风险较低  
- **50-69分**: 信息一般，部分验证或逻辑合理，风险中等
- **30-49分**: 信息不足，缺乏验证，仅有基础描述，风险较高
- **0-29分**: 信息严重缺失，完全未验证，风险很高"""

        # 根据创业类型添加特定指导
        type_specific_guidance = {
            StartupType.PAIN_DRIVEN: """
## 痛点驱动创业特别关注点
- 重点评估需求假设层，痛点的真实性和强度是关键
- 解决方案有效性需要有用户验证或强逻辑支撑
- 市场规模基于痛点普遍性评估
- 付费意愿通常较高，因为解决了真实痛点""",
            
            StartupType.TECH_DRIVEN: """
## 技术驱动创业特别关注点  
- 重点评估技术可行性和团队技术能力
- 需要验证技术优势能否转化为用户价值
- 市场教育成本和用户接受度是关键考量
- 商业化路径和盈利模式需要特别关注""",
            
            StartupType.BUSINESS_MODEL_DRIVEN: """
## 商业模式驱动创业特别关注点
- 重点评估商业假设层，模式创新的可行性
- 网络效应和平台价值需要验证
- 多方利益相关者的参与意愿是关键
- 监管环境和政策风险需要考虑"""
        }
        
        specific_guidance = type_specific_guidance.get(startup_type, "")
        
        output_format = """
## 输出要求
必须严格按照以下JSON格式输出，不要添加任何其他文字：

{
    "problem_solution_fit": {
        "pain_point_existence": 85,
        "pain_intensity": 70, 
        "solution_effectiveness": 60,
        "alternative_analysis": 75
    },
    "product_market_fit": {
        "market_size": 80,
        "market_growth": 70,
        "user_acquisition": 50,
        "competitive_positioning": 65
    },
    "business_model_fit": {
        "payment_willingness": 40,
        "pricing_strategy": 30,
        "revenue_model": 45,
        "profitability": 35
    },
    "execution_fit": {
        "technical_feasibility": 70,
        "team_capability": 60,
        "resource_adequacy": 55,
        "timing_validation": 75
    }
}

## 评分原则
1. 基于描述中的具体信息进行评分，不要臆测
2. 信息不足的维度给予较低分数
3. 确保所有分数都是0-100之间的整数
4. 考虑创业类型的特点进行权重调整"""

        return base_prompt + specific_guidance + output_format
    
    @staticmethod
    def _get_hypothesis_extraction_user_prompt(context: Dict[str, Any]) -> str:
        """假设提取用户提示词"""
        user_input = context.get("user_input", "")
        startup_type = context.get("startup_type", StartupType.UNKNOWN)
        additional_context = context.get("context", {})
        
        startup_type_display = {
            StartupType.PAIN_DRIVEN: "痛点驱动型",
            StartupType.TECH_DRIVEN: "技术驱动型", 
            StartupType.BUSINESS_MODEL_DRIVEN: "商业模式驱动型",
            StartupType.UNKNOWN: "待识别"
        }
        
        prompt_parts = [
            "请分析以下创业项目，为四层假设验证体系的每个维度进行专业评分：",
            "",
            "## 项目信息",
            f"**创业类型**: {startup_type_display.get(startup_type, '未知')}",
            f"**项目描述**: {user_input}",
        ]
        
        # 添加上下文信息
        if additional_context:
            if additional_context.get("project_info"):
                project_info = additional_context["project_info"]
                if project_info.get("type"):
                    prompt_parts.append(f"**项目类型**: {project_info['type']}")
                if project_info.get("stage"):
                    prompt_parts.append(f"**项目阶段**: {project_info['stage']}")
            
            if additional_context.get("session_data"):
                session_data = additional_context["session_data"]
                if session_data.get("conversation_history"):
                    history_summary = HypothesisFormationPrompts._summarize_conversation_history(
                        session_data["conversation_history"]
                    )
                    if history_summary:
                        prompt_parts.append(f"**对话历史**: {history_summary}")
        
        prompt_parts.extend([
            "",
            "## 分析要求",
            "1. 仔细分析项目描述中的每个细节",
            "2. 基于创业类型特点进行针对性评估", 
            "3. 对信息不足的维度给予保守评分",
            "4. 确保评分客观、专业、有依据",
            "",
            "请直接输出JSON格式的评分结果："
        ])
        
        return "\n".join(prompt_parts)
    
    @staticmethod
    def _summarize_conversation_history(conversation_history: list) -> str:
        """总结对话历史"""
        if not conversation_history:
            return ""
        
        user_messages = [
            entry["content"] for entry in conversation_history[-3:]  # 只取最近3条
            if entry.get("role") == "user" and len(entry.get("content", "")) > 10
        ]
        
        if not user_messages:
            return ""
        
        return "用户补充信息: " + " | ".join(user_messages)