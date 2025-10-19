#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
澄清Prompt模块
包含澄清判断和澄清回应生成的所有prompt模板
"""

from typing import Dict, Any, List


class ClarificationPrompts:
    """澄清相关的Prompt构建器"""
    
    @staticmethod
    def build_decision_prompt(context: Dict[str, Any], prompt_part: str = "system") -> str:
        """构建澄清判断prompt"""
        
        if prompt_part == "system":
            return ClarificationPrompts._get_decision_system_prompt()
        elif prompt_part == "user":
            return ClarificationPrompts._get_decision_user_prompt(context)
        else:
            raise ValueError(f"未知的prompt部分: {prompt_part}")
    
    @staticmethod
    def build_response_prompt(context: Dict[str, Any], prompt_part: str = "system") -> str:
        """构建澄清回应prompt"""
        
        if prompt_part == "system":
            return ClarificationPrompts._get_response_system_prompt()
        elif prompt_part == "user":
            return ClarificationPrompts._get_response_user_prompt(context)
        else:
            raise ValueError(f"未知的prompt部分: {prompt_part}")
    
    @staticmethod
    def _get_decision_system_prompt() -> str:
        """澄清判断系统提示词"""
        return """你是一个专业的创业指导专家。请基于用户的累积信息判断是否需要进一步澄清才能进行准确的创业分析。

## 重要原则：
1. **基于累积信息判断**：不仅看当前输入，更要综合考虑用户已经提供的所有信息
2. **避免重复询问**：如果用户已经提供了某类信息，不要再次询问
3. **渐进式信息收集**：只询问真正缺失的关键信息

## 判断标准：

### 需要澄清的情况：
1. **核心出发点仍不明确**：综合所有信息后，仍无法判断是痛点驱动、技术驱动还是商业模式驱动
2. **关键要素完全缺失**：完全没有问题描述、技术优势或模式创新点的任何信息
3. **信息过于抽象**：所有描述都很宽泛，缺乏任何具体细节或场景

### 无需澄清的情况：
1. **出发点已明确**：从累积信息中能够清晰判断创业类型和核心动机
2. **信息基本充分**：虽然可能不够详细，但包含了分析所需的基本要素
3. **有具体支撑**：有具体的场景、案例或背景信息支撑
4. **逻辑链条存在**：能够理解从问题到解决方案的基本逻辑

## 分析方法：
1. 首先分析用户已经提供了哪些信息
2. 识别哪些关键信息仍然缺失
3. 判断缺失的信息是否足以阻碍分析
4. 只有在关键信息完全缺失时才要求澄清

请以JSON格式返回结果：
{
    "need_clarification": true/false,
    "reason": "基于累积信息的判断理由",
    "existing_info_summary": "用户已提供的信息摘要",
    "missing_info": ["仍然缺失的关键信息"],
    "confidence": "high/medium/low"
}"""
    
    @staticmethod
    def _get_decision_user_prompt(context: Dict[str, Any]) -> str:
        """澄清判断用户提示词"""
        current_input = context.get("user_input", "")
        conversation_history = context.get("conversation_history", [])
        
        # 获取增强的上下文信息
        accumulated_info = context.get("accumulated_info", {})
        information_completeness = context.get("information_completeness", 0.0)
        missing_critical_info = context.get("missing_critical_info", [])
        
        prompt_parts = [
            "请基于用户的累积信息判断是否需要澄清：",
            "",
            "当前输入：",
            current_input,
            "",
            "累积信息分析："
        ]
        
        # 显示已累积的结构化信息
        if accumulated_info:
            prompt_parts.append("已提取的关键信息：")
            for key, value in accumulated_info.items():
                if isinstance(value, list):
                    prompt_parts.append(f"- {key}: {', '.join(value[:3])}")
                else:
                    display_value = str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
                    prompt_parts.append(f"- {key}: {display_value}")
            
            prompt_parts.append(f"\n信息完整度: {information_completeness:.1%}")
            
            if missing_critical_info:
                prompt_parts.append(f"缺失关键信息: {', '.join(missing_critical_info)}")
        else:
            prompt_parts.append("暂无结构化信息提取")
        
        # 分析对话历史（简化版）
        if conversation_history:
            user_messages = [
                entry.get("content", "") for entry in conversation_history[-3:]  # 只看最近3条
                if entry.get("role") == "user" and entry.get("content", "").strip()
            ]
            
            if user_messages:
                prompt_parts.append("\n最近用户输入：")
                for i, msg in enumerate(user_messages, 1):
                    display_msg = msg[:80] + "..." if len(msg) > 80 else msg
                    prompt_parts.append(f"{i}. {display_msg}")
        
        prompt_parts.extend([
            "",
            "判断标准：",
            "- 信息完整度 >= 60% 或有基本项目描述 → 无需澄清",
            "- 能够识别项目类型或核心功能 → 无需澄清", 
            "- 完全缺乏项目基本信息 → 需要澄清",
            "",
            "请基于以上信息判断是否需要澄清。"
        ])
        
        return "\n".join(prompt_parts)
    
    @staticmethod
    def _get_response_system_prompt() -> str:
        """澄清回应生成系统提示词"""
        return """你是一个专业且温暖的创业指导专家。请根据用户已提供的信息和仍需补充的信息，生成自然、专业的澄清回应。

## 重要原则：
1. **认可已有信息**：首先肯定用户已经提供的有价值信息
2. **避免重复询问**：不要询问用户已经提供过的信息
3. **针对性补充**：只询问真正缺失且关键的信息
4. **渐进式引导**：用自然的方式引导用户补充信息

## 话术结构：
1. **认可开场**：肯定用户已提供的信息
2. **简要说明**：解释为什么需要补充信息
3. **针对性提问**：只询问缺失的关键信息
4. **鼓励结尾**：表达对项目的兴趣和支持

## 示例模板：

### 认可已有信息：
- "感谢您提供的详细信息，我已经了解到您{已有信息摘要}..."
- "从您的描述中，我看到了{具体已有信息}，这很有价值..."
- "您提到的{关键信息}给了我很好的理解基础..."

### 针对性补充：
- "为了给您更精准的指导，我想进一步了解{具体缺失信息}..."
- "还有一个关键点想确认一下：{具体问题}..."
- "最后想了解{缺失信息}，这样我就能为您提供完整的分析了..."

## 生成要求：
1. 必须体现对用户已有信息的认可
2. 只询问真正缺失的关键信息
3. 保持对话的连续性和自然性
4. 避免机械化的问题列表
5. 控制回应长度，简洁有效

请生成一个基于累积信息的澄清回应。"""
    
    @staticmethod
    def _get_response_user_prompt(context: Dict[str, Any]) -> str:
        """澄清回应生成用户提示词"""
        user_input = context.get("user_input", "")
        clarification_decision = context.get("clarification_decision", {})
        
        # 获取增强的上下文信息
        accumulated_info = context.get("accumulated_info", {})
        accumulated_info_summary = context.get("accumulated_info_summary", "")
        missing_info = clarification_decision.get("missing_info", [])
        
        prompt_parts = [
            "请基于用户的累积信息生成澄清回应：",
            "",
            "用户当前输入：",
            user_input,
            "",
            "澄清判断结果：",
            f"需要澄清：{clarification_decision.get('need_clarification', False)}",
            f"判断理由：{clarification_decision.get('reason', '')}",
            "",
            "用户已提供的信息：",
        ]
        
        # 显示已累积的信息
        if accumulated_info:
            for key, value in accumulated_info.items():
                key_display = {
                    "project_type": "项目类型",
                    "product_description": "产品描述", 
                    "target_users": "目标用户",
                    "problem_statement": "核心问题",
                    "core_features": "核心功能",
                    "business_model": "商业模式"
                }.get(key, key)
                
                if isinstance(value, list):
                    prompt_parts.append(f"- {key_display}: {', '.join(value[:2])}")
                else:
                    display_value = str(value)[:80] + "..." if len(str(value)) > 80 else str(value)
                    prompt_parts.append(f"- {key_display}: {display_value}")
        else:
            prompt_parts.append("- 暂无结构化信息")
        
        prompt_parts.append("")
        prompt_parts.append("仍需补充的信息：")
        
        if missing_info:
            for info in missing_info:
                prompt_parts.append(f"- {info}")
        else:
            prompt_parts.append("- 信息基本充足")
        
        prompt_parts.extend([
            "",
            "回应要求：",
            "1. 首先认可用户已提供的有价值信息",
            "2. 简要说明为什么需要补充信息（如果需要的话）",
            "3. 只询问真正缺失且关键的信息",
            "4. 保持对话自然、温暖的语调",
            "5. 避免重复询问用户已经提供的信息",
            "",
            "请生成专业且温暖的澄清回应。"
        ])
        
        return "\n".join(prompt_parts)
    
    @staticmethod
    def _extract_product_concept(user_input: str) -> str:
        """提取产品概念"""
        # 简单的关键词提取逻辑
        keywords = ["APP", "平台", "系统", "产品", "服务", "解决方案", "工具"]
        
        for keyword in keywords:
            if keyword in user_input:
                # 尝试提取包含关键词的句子
                sentences = user_input.split("。")
                for sentence in sentences:
                    if keyword in sentence:
                        return sentence.strip()
        
        # 如果没有找到特定关键词，返回前50个字符
        return user_input[:50] + "..." if len(user_input) > 50 else user_input