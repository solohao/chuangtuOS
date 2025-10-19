#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段引导Prompt设计
为创业引导智能体的每个阶段设计详细的用户引导和说明prompt
"""

from typing import Dict, Any
from enum import Enum


class StageType(Enum):
    """阶段类型枚举"""
    CLARIFICATION = "clarification"
    HYPOTHESIS_FORMATION = "hypothesis_formation"
    VALIDATION_DESIGN = "validation_design"
    VALIDATION_EXECUTION = "validation_execution"
    LEARNING_SUMMARY = "learning_summary"


class StageGuidancePrompts:
    """阶段引导Prompt构建器"""
    
    @staticmethod
    def get_stage_entry_message(stage: StageType, context: Dict[str, Any]) -> str:
        """获取进入阶段时的说明消息"""
        
        stage_messages = {
            StageType.CLARIFICATION: StageGuidancePrompts._get_clarification_entry_message(context),
            StageType.HYPOTHESIS_FORMATION: StageGuidancePrompts._get_hypothesis_formation_entry_message(context),
            StageType.VALIDATION_DESIGN: StageGuidancePrompts._get_validation_design_entry_message(context),
            StageType.VALIDATION_EXECUTION: StageGuidancePrompts._get_validation_execution_entry_message(context),
            StageType.LEARNING_SUMMARY: StageGuidancePrompts._get_learning_summary_entry_message(context)
        }
        
        return stage_messages.get(stage, f"🚀 开始{stage.value}阶段")
    
    @staticmethod
    def get_transition_message(from_stage: StageType, to_stage: StageType, context: Dict[str, Any]) -> str:
        """获取状态转换时的说明消息"""
        
        transition_key = f"{from_stage.value}_to_{to_stage.value}"
        
        transition_messages = {
            "clarification_to_hypothesis_formation": StageGuidancePrompts._get_clarification_to_hypothesis_message(context),
            "hypothesis_formation_to_validation_design": StageGuidancePrompts._get_hypothesis_to_validation_message(context),
            "validation_design_to_validation_execution": StageGuidancePrompts._get_design_to_execution_message(context),
            "validation_execution_to_learning_summary": StageGuidancePrompts._get_execution_to_learning_message(context),
            "learning_summary_to_hypothesis_formation": StageGuidancePrompts._get_learning_to_hypothesis_message(context)
        }
        
        return transition_messages.get(transition_key, f"🔄 从{from_stage.value}转换到{to_stage.value}")
    
    @staticmethod
    def get_clarification_guidance(clarification_type: str, context: Dict[str, Any]) -> str:
        """获取澄清引导消息"""
        
        guidance_messages = {
            "insufficient_info": StageGuidancePrompts._get_insufficient_info_guidance(context),
            "ambiguous_description": StageGuidancePrompts._get_ambiguous_description_guidance(context),
            "missing_key_details": StageGuidancePrompts._get_missing_details_guidance(context),
            "need_target_user": StageGuidancePrompts._get_target_user_guidance(context),
            "need_business_model": StageGuidancePrompts._get_business_model_guidance(context),
            "need_technical_details": StageGuidancePrompts._get_technical_details_guidance(context)
        }
        
        return guidance_messages.get(clarification_type, "请提供更多项目详情")
    
    # ========== 阶段进入消息 ==========
    
    @staticmethod
    def _get_clarification_entry_message(context: Dict[str, Any]) -> str:
        return """🔍 **澄清阶段启动**

欢迎来到创业引导智能体！我将运用精益创业方法论，为您的项目进行四层假设验证分析。

🎯 **当前任务**：信息收集与澄清
📋 **分析框架**：需求 → 市场 → 商业 → 执行四层假设

⏱️ **预计用时**：3-5分钟
💡 **目标**：收集足够信息，构建完整的分析基础"""
    
    @staticmethod
    def _get_hypothesis_formation_entry_message(context: Dict[str, Any]) -> str:
        startup_type = context.get("startup_type", "综合类型")
        return f"""🎯 **假设形成阶段**

基于您提供的信息，我识别您的项目为：**{startup_type}**

🔬 **当前任务**：构建四层假设验证体系
• **需求假设**：用户痛点与解决方案匹配
• **市场假设**：目标市场与竞争分析  
• **商业假设**：盈利模式与收入来源
• **执行假设**：团队能力与资源配置

⚡ **智能分析中**：正在为您量身定制假设框架..."""
    
    @staticmethod
    def _get_validation_design_entry_message(context: Dict[str, Any]) -> str:
        hypothesis_count = len(context.get("hypotheses", {}))
        return f"""🛠️ **验证方案设计阶段**

✅ **假设已建立**：共{hypothesis_count}个核心假设等待验证

🎯 **当前任务**：设计验证方法
• 制定验证计划
• 设计实验方案  
• 确定成功指标
• 评估资源需求

💡 **智能匹配**：正在为您匹配最适合的验证方法..."""
    
    @staticmethod
    def _get_validation_execution_entry_message(context: Dict[str, Any]) -> str:
        return """🚀 **验证执行阶段**

🎯 **当前任务**：指导验证实施
• 执行验证实验
• 收集验证数据
• 分析验证结果
• 调整假设内容

📊 **实时跟踪**：我将为您提供执行指导和进度监控"""
    
    @staticmethod
    def _get_learning_summary_entry_message(context: Dict[str, Any]) -> str:
        return """📚 **学习总结阶段**

🎯 **当前任务**：整合验证成果
• 总结验证结果
• 识别关键洞察
• 制定下一步计划
• 更新假设内容

💡 **智能总结**：正在为您生成个性化的学习报告..."""
    
    # ========== 状态转换消息 ==========
    
    @staticmethod
    def _get_clarification_to_hypothesis_message(context: Dict[str, Any]) -> str:
        completeness = context.get("completeness", 0.8)
        completeness_percent = int(completeness * 100)
        
        return f"""✅ **澄清阶段完成**

📊 **信息完整度**：{completeness_percent}%
🔄 **状态转换**：澄清阶段 → 假设形成阶段

⏭️ **下一步**：基于收集的信息，我将开始构建您的四层假设验证体系"""
    
    @staticmethod
    def _get_hypothesis_to_validation_message(context: Dict[str, Any]) -> str:
        hypothesis_completeness = context.get("hypothesis_completeness", 0.8)
        completeness_percent = int(hypothesis_completeness * 100)
        
        return f"""✅ **假设形成阶段完成**

📊 **假设完整度**：{completeness_percent}%
🔄 **状态转换**：假设形成 → 验证方案设计

⏭️ **下一步**：为您的核心假设设计具体的验证方法和实验方案"""
    
    @staticmethod
    def _get_design_to_execution_message(context: Dict[str, Any]) -> str:
        return """✅ **验证方案设计完成**

🔄 **状态转换**：方案设计 → 验证执行指导

⏭️ **下一步**：开始执行验证实验，我将为您提供详细的实施指导"""
    
    @staticmethod
    def _get_execution_to_learning_message(context: Dict[str, Any]) -> str:
        return """✅ **验证执行阶段完成**

🔄 **状态转换**：验证执行 → 学习总结

⏭️ **下一步**：整合验证结果，生成学习洞察和改进建议"""
    
    @staticmethod
    def _get_learning_to_hypothesis_message(context: Dict[str, Any]) -> str:
        return """🔄 **新一轮假设验证开始**

基于上轮验证的学习成果，开始新的假设形成和验证循环

⏭️ **下一步**：优化假设内容，继续深化项目验证"""
    
    # ========== 澄清引导消息 ==========
    
    @staticmethod
    def _get_insufficient_info_guidance(context: Dict[str, Any]) -> str:
        return """📝 **需要更多项目信息**

为了给您提供精准的创业指导，我需要了解更多细节：

🎯 **核心问题**
1. 您的项目主要解决什么问题？
2. 目标用户是谁？他们目前如何解决这个问题？
3. 您的解决方案有什么独特之处？

💡 **提示**：越详细的描述，越能帮助我为您制定精准的验证方案"""
    
    @staticmethod
    def _get_ambiguous_description_guidance(context: Dict[str, Any]) -> str:
        ambiguous_parts = context.get("ambiguous_parts", [])
        parts_text = "、".join(ambiguous_parts) if ambiguous_parts else "项目描述"
        
        return f"""🤔 **需要澄清模糊表述**

您提到的"{parts_text}"还不够清晰，请帮助我更好地理解：

🔍 **具体化建议**
• 用具体的例子说明
• 提供数据支撑（如果有）
• 描述具体的使用场景

💡 **示例**：不要说"很多用户需要"，而是说"据我观察，XX行业的XX用户群体经常遇到XX问题"""
    
    @staticmethod
    def _get_missing_details_guidance(context: Dict[str, Any]) -> str:
        missing_details = context.get("missing_details", [])
        details_text = "、".join(missing_details) if missing_details else "关键信息"
        
        return f"""📋 **缺少关键信息**

为了完善分析，还需要补充以下信息：{details_text}

🎯 **建议补充**：
• 项目的核心功能特性
• 预期的商业模式
• 团队背景和能力
• 已有的资源和进展

💡 **提示**：这些信息将帮助我为您设计更有针对性的验证方案"""
    
    @staticmethod
    def _get_target_user_guidance(context: Dict[str, Any]) -> str:
        return """👥 **目标用户信息不足**

准确的用户画像是假设验证的基础，请详细描述：

🎯 **用户画像**
• 年龄、职业、收入水平等基本信息
• 使用场景和频率
• 当前的解决方案及痛点
• 对新产品的接受度

💡 **建议**：可以从"一个典型用户的一天"开始描述"""
    
    @staticmethod
    def _get_business_model_guidance(context: Dict[str, Any]) -> str:
        return """💰 **商业模式需要明确**

可持续的盈利模式是创业成功的关键，请说明：

💡 **商业模式**
• 如何赚钱？（订阅、广告、佣金等）
• 定价策略是什么？
• 成本结构如何？
• 预期的用户获取成本？

🎯 **提示**：即使是初步想法也很有价值"""
    
    @staticmethod
    def _get_technical_details_guidance(context: Dict[str, Any]) -> str:
        return """🛠️ **技术实现需要补充**

技术可行性是假设验证的重要维度，请介绍：

⚙️ **技术方案**
• 采用什么技术栈？
• 核心技术难点是什么？
• 团队的技术能力如何？
• 预期的开发周期？

💡 **提示**：不需要过于技术性，重点说明可行性和难点"""


# 全局实例
stage_guidance_prompts = StageGuidancePrompts() 