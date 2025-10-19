#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创业验证状态机
管理创业引导智能体的状态转换和验证循环
"""

from typing import Dict, Any, Optional, Type
from enum import Enum
from loguru import logger
from dataclasses import dataclass
from datetime import datetime


class ValidationState(Enum):
    """验证状态枚举"""
    CLARIFICATION = "clarification"              # 澄清阶段
    HYPOTHESIS_FORMATION = "hypothesis_formation"  # 假设形成阶段
    VALIDATION_DESIGN = "validation_design"      # 验证设计阶段
    VALIDATION_EXECUTION = "validation_execution"  # 验证执行阶段
    LEARNING_SUMMARY = "learning_summary"        # 学习总结阶段


@dataclass
class StateTransition:
    """状态转换记录"""
    from_state: ValidationState
    to_state: ValidationState
    trigger: str
    timestamp: datetime
    context: Dict[str, Any]


class StartupValidationStateMachine:
    """创业验证状态机"""
    
    def __init__(self):
        self.current_state = ValidationState.CLARIFICATION
        self.previous_state = None
        self.transition_history = []
        self.state_context = {}
        
        # 状态转换规则
        self.transition_rules = {
            ValidationState.CLARIFICATION: [
                ValidationState.HYPOTHESIS_FORMATION,  # 信息充分，开始假设形成
                ValidationState.CLARIFICATION          # 继续澄清
            ],
            ValidationState.HYPOTHESIS_FORMATION: [
                ValidationState.CLARIFICATION,         # 信息不足，需要澄清
                ValidationState.VALIDATION_DESIGN,     # 假设形成完成，设计验证
                ValidationState.HYPOTHESIS_FORMATION   # 继续完善假设
            ],
            ValidationState.VALIDATION_DESIGN: [
                ValidationState.HYPOTHESIS_FORMATION,  # 假设需要调整
                ValidationState.VALIDATION_EXECUTION,  # 验证方法确定，开始执行
                ValidationState.VALIDATION_DESIGN      # 继续设计验证方法
            ],
            ValidationState.VALIDATION_EXECUTION: [
                ValidationState.VALIDATION_DESIGN,     # 验证方法需要调整
                ValidationState.LEARNING_SUMMARY,      # 验证完成，总结学习
                ValidationState.VALIDATION_EXECUTION   # 继续执行验证
            ],
            ValidationState.LEARNING_SUMMARY: [
                ValidationState.HYPOTHESIS_FORMATION,  # 开始新一轮假设形成
                ValidationState.VALIDATION_DESIGN,     # 需要补充验证
                ValidationState.LEARNING_SUMMARY       # 继续总结学习
            ]
        }
        
        logger.info(f"创业验证状态机初始化完成，初始状态: {self.current_state.value}")
    
    def can_transition_to(self, target_state: ValidationState) -> bool:
        """检查是否可以转换到目标状态"""
        allowed_states = self.transition_rules.get(self.current_state, [])
        return target_state in allowed_states
    
    def transition_to(self, target_state: ValidationState, trigger: str, context: Dict[str, Any] = None) -> bool:
        """转换到目标状态"""
        if not self.can_transition_to(target_state):
            logger.warning(f"无效的状态转换: {self.current_state.value} -> {target_state.value}")
            return False
        
        # 记录转换
        transition = StateTransition(
            from_state=self.current_state,
            to_state=target_state,
            trigger=trigger,
            timestamp=datetime.now(),
            context=context or {}
        )
        
        self.transition_history.append(transition)
        self.previous_state = self.current_state
        self.current_state = target_state
        
        # 更新状态上下文
        if context:
            self.state_context.update(context)
        
        logger.info(f"状态转换成功: {self.previous_state.value} -> {self.current_state.value} (触发: {trigger})")
        return True
    
    def get_current_state(self) -> ValidationState:
        """获取当前状态"""
        return self.current_state
    
    def get_state_context(self) -> Dict[str, Any]:
        """获取状态上下文"""
        return self.state_context.copy()
    
    def update_context(self, updates: Dict[str, Any]):
        """更新状态上下文"""
        self.state_context.update(updates)
        logger.debug(f"状态上下文已更新: {list(updates.keys())}")
    
    def get_transition_history(self) -> list:
        """获取状态转换历史"""
        return [
            {
                "from_state": t.from_state.value,
                "to_state": t.to_state.value,
                "trigger": t.trigger,
                "timestamp": t.timestamp.isoformat(),
                "context_keys": list(t.context.keys())
            }
            for t in self.transition_history
        ]
    
    def reset(self):
        """重置状态机"""
        self.current_state = ValidationState.CLARIFICATION
        self.previous_state = None
        self.transition_history = []
        self.state_context = {}
        logger.info("状态机已重置")
    
    def determine_next_state(self, user_input: str, analysis_result: Dict[str, Any]) -> ValidationState:
        """基于用户输入和分析结果确定下一个状态"""
        
        current = self.current_state
        
        if current == ValidationState.CLARIFICATION:
            # 如果信息充分，进入假设形成；否则继续澄清
            need_clarification = analysis_result.get("need_clarification", True)
            if not need_clarification:
                return ValidationState.HYPOTHESIS_FORMATION
            else:
                return ValidationState.CLARIFICATION
        
        elif current == ValidationState.HYPOTHESIS_FORMATION:
            # 如果假设形成完成，进入验证设计；如果信息不足，回到澄清
            hypothesis_completeness = analysis_result.get("hypothesis_completeness", 0.0)
            if hypothesis_completeness < 0.3:
                return ValidationState.CLARIFICATION
            elif hypothesis_completeness >= 0.7:
                return ValidationState.VALIDATION_DESIGN
            else:
                return ValidationState.HYPOTHESIS_FORMATION
        
        elif current == ValidationState.VALIDATION_DESIGN:
            # 如果验证方法确定，进入执行；否则继续设计
            validation_methods_ready = analysis_result.get("validation_methods_ready", False)
            if validation_methods_ready:
                return ValidationState.VALIDATION_EXECUTION
            else:
                return ValidationState.VALIDATION_DESIGN
        
        elif current == ValidationState.VALIDATION_EXECUTION:
            # 如果验证完成，进入学习总结；否则继续执行
            validation_completed = analysis_result.get("validation_completed", False)
            if validation_completed:
                return ValidationState.LEARNING_SUMMARY
            else:
                return ValidationState.VALIDATION_EXECUTION
        
        elif current == ValidationState.LEARNING_SUMMARY:
            # 如果需要新一轮验证，回到假设形成；否则继续总结
            need_new_cycle = analysis_result.get("need_new_cycle", False)
            if need_new_cycle:
                return ValidationState.HYPOTHESIS_FORMATION
            else:
                return ValidationState.LEARNING_SUMMARY
        
        # 默认保持当前状态
        return current
    
    def get_state_description(self, state: ValidationState = None) -> str:
        """获取状态描述"""
        target_state = state or self.current_state
        
        descriptions = {
            ValidationState.CLARIFICATION: "澄清阶段 - 收集和澄清项目信息",
            ValidationState.HYPOTHESIS_FORMATION: "假设形成阶段 - 识别创业类型并形成核心假设",
            ValidationState.VALIDATION_DESIGN: "验证设计阶段 - 设计假设验证方法",
            ValidationState.VALIDATION_EXECUTION: "验证执行阶段 - 执行验证并收集反馈",
            ValidationState.LEARNING_SUMMARY: "学习总结阶段 - 总结学习成果并规划下一轮"
        }
        
        return descriptions.get(target_state, "未知状态")