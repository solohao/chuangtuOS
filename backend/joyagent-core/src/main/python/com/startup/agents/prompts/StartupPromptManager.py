#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创业智能体Prompt管理器
统一管理所有prompt模板和动态生成逻辑
"""

from typing import Dict, Any, Optional
from enum import Enum
from loguru import logger

try:
    from .hypothesis_formation_prompts import HypothesisFormationPrompts
    from .validation_design_prompts import ValidationDesignPrompts
    from .clarification_prompts import ClarificationPrompts
except ImportError as e:
    logger.error(f"导入prompt模块失败: {e}")
    # 提供备用实现
    class HypothesisFormationPrompts:
        @staticmethod
        def build_startup_type_prompt(context, prompt_part="system"):
            return "你是一个专业的创业类型识别专家。"
        
        @staticmethod
        def build_hypothesis_extraction_prompt(context, prompt_part="system"):
            return "你是一个专业的创业项目分析专家。"
    
    class ValidationDesignPrompts:
        @staticmethod
        def build_method_design_prompt(context, prompt_part="system"):
            return "你是一位经验丰富的创业导师。"
        
        @staticmethod
        def build_guidance_prompt(context, prompt_part="system"):
            return "你是一位经验丰富的创业导师。"
    
    class ClarificationPrompts:
        @staticmethod
        def build_decision_prompt(context, prompt_part="system"):
            return "你是一个专业的创业指导专家。"
        
        @staticmethod
        def build_response_prompt(context, prompt_part="system"):
            return "你是一个专业且温暖的创业指导专家。"


class PromptType(Enum):
    """Prompt类型枚举"""
    # 澄清相关
    CLARIFICATION_DECISION = "clarification_decision"
    CLARIFICATION_RESPONSE = "clarification_response"
    
    # 假设形成相关（包含创业类型识别）
    STARTUP_TYPE_IDENTIFICATION = "startup_type_identification"
    HYPOTHESIS_EXTRACTION = "hypothesis_extraction"
    
    # 验证设计相关
    VALIDATION_METHOD_DESIGN = "validation_method_design"
    VALIDATION_GUIDANCE = "validation_guidance"


class StartupPromptManager:
    """创业智能体Prompt管理器"""
    
    def __init__(self):
        self.prompt_modules = {
            # 澄清模块
            PromptType.CLARIFICATION_DECISION: ClarificationPrompts.build_decision_prompt,
            PromptType.CLARIFICATION_RESPONSE: ClarificationPrompts.build_response_prompt,
            
            # 假设形成模块
            PromptType.STARTUP_TYPE_IDENTIFICATION: HypothesisFormationPrompts.build_startup_type_prompt,
            PromptType.HYPOTHESIS_EXTRACTION: HypothesisFormationPrompts.build_hypothesis_extraction_prompt,
            
            # 验证设计模块
            PromptType.VALIDATION_METHOD_DESIGN: ValidationDesignPrompts.build_method_design_prompt,
            PromptType.VALIDATION_GUIDANCE: ValidationDesignPrompts.build_guidance_prompt,
        }
        
        logger.info("StartupPromptManager初始化完成")
    
    def get_system_prompt(self, prompt_type: PromptType, context: Dict[str, Any]) -> str:
        """获取系统提示词"""
        try:
            if prompt_type not in self.prompt_modules:
                raise ValueError(f"未知的prompt类型: {prompt_type}")
            
            prompt_builder = self.prompt_modules[prompt_type]
            return prompt_builder(context, prompt_part="system")
            
        except Exception as e:
            logger.error(f"获取系统提示词失败: {prompt_type}, 错误: {e}")
            return self._get_fallback_system_prompt(prompt_type)
    
    def get_user_prompt(self, prompt_type: PromptType, context: Dict[str, Any]) -> str:
        """获取用户提示词"""
        try:
            if prompt_type not in self.prompt_modules:
                raise ValueError(f"未知的prompt类型: {prompt_type}")
            
            prompt_builder = self.prompt_modules[prompt_type]
            return prompt_builder(context, prompt_part="user")
            
        except Exception as e:
            logger.error(f"获取用户提示词失败: {prompt_type}, 错误: {e}")
            return self._get_fallback_user_prompt(prompt_type, context)
    
    def _get_fallback_system_prompt(self, prompt_type: PromptType) -> str:
        """获取备用系统提示词"""
        return "你是一个专业的创业指导专家，请根据用户的需求提供专业的建议。"
    
    def _get_fallback_user_prompt(self, prompt_type: PromptType, context: Dict[str, Any]) -> str:
        """获取备用用户提示词"""
        user_input = context.get("user_input", "")
        return f"请分析以下内容并提供专业建议：\n\n{user_input}"
    
    def validate_context(self, prompt_type: PromptType, context: Dict[str, Any]) -> bool:
        """验证上下文是否包含必要信息"""
        required_fields = {
            PromptType.STARTUP_TYPE_IDENTIFICATION: ["user_input"],
            PromptType.HYPOTHESIS_EXTRACTION: ["user_input", "startup_type"],
            PromptType.CLARIFICATION_DECISION: ["user_input", "conversation_history"],
            PromptType.CLARIFICATION_RESPONSE: ["user_input", "clarification_decision"],
        }
        
        if prompt_type in required_fields:
            for field in required_fields[prompt_type]:
                if field not in context:
                    logger.warning(f"上下文缺少必要字段: {field} for {prompt_type}")
                    return False
        
        return True


# 全局prompt管理器实例
prompt_manager = StartupPromptManager()