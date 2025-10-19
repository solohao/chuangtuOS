#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证执行状态
负责指导用户执行验证方法并收集反馈
"""

from typing import Dict, Any, List, Optional
from loguru import logger
from datetime import datetime

from .BaseState import BaseState, StateResult
from ...managers.ValidationEngine import ValidationEngine
from ...managers.LearningAccumulator import LearningAccumulator, LearningType
from com.jd.genie.agent.llm.LLMService import llm_service


class ValidationExecutionState(BaseState):
    """验证执行状态"""
    
    def __init__(self):
        super().__init__("验证执行状态")
        self.validation_engine = ValidationEngine()
        self.learning_accumulator = LearningAccumulator()
        self.current_validation_step = None
        self.execution_progress = {}
        self.collected_feedback = []
    
    async def process(self, user_input: str, context: Dict[str, Any]) -> StateResult:
        """处理验证执行逻辑"""
        try:
            logger.info(f"验证执行状态处理用户输入: {user_input[:50]}...")
            
            # 1. 获取验证计划
            validation_plans = context.get("validation_plans", [])
            if not validation_plans:
                return StateResult(
                    success=False,
                    message="缺少验证计划，无法执行验证",
                    data={"error": "missing_validation_plans"}
                )
            
            # 2. 确定当前执行的验证步骤
            current_step = self._determine_current_step(validation_plans, context)
            
            # 3. 处理用户反馈或指导执行
            if self._is_feedback_input(user_input):
                # 用户提供了验证反馈
                feedback_result = await self._process_validation_feedback(
                    user_input, current_step, context
                )
                return feedback_result
            else:
                # 提供执行指导
                guidance_result = await self._provide_execution_guidance(
                    current_step, user_input, context
                )
                return guidance_result
                
        except Exception as e:
            logger.error(f"验证执行状态处理失败: {e}")
            return StateResult(
                success=False,
                message=f"验证执行处理出现错误: {str(e)}",
                data={"error": str(e)}
            )
    
    def _determine_current_step(self, validation_plans: List[Dict[str, Any]], context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """确定当前应该执行的验证步骤"""
        # 如果已有当前步骤且未完成，继续该步骤
        if self.current_validation_step and self.current_validation_step.get("status") != "completed":
            return self.current_validation_step
        
        # 寻找下一个待执行的步骤
        for plan in validation_plans:
            for step in plan.get("validation_steps", []):
                step_id = step.get("id")
                if step_id not in self.execution_progress or self.execution_progress[step_id]["status"] == "planned":
                    self.current_validation_step = step
                    return step
        
        # 所有步骤都已完成
        return None
    
    def _is_feedback_input(self, user_input: str) -> bool:
        """判断用户输入是否为验证反馈"""
        feedback_indicators = [
            "完成了", "执行了", "测试结果", "访谈结果", "调研结果",
            "发现", "用户反馈", "数据显示", "结果是", "得出结论"
        ]
        
        user_input_lower = user_input.lower()
        return any(indicator in user_input_lower for indicator in feedback_indicators)
    
    async def _process_validation_feedback(
        self, 
        user_input: str, 
        current_step: Dict[str, Any], 
        context: Dict[str, Any]
    ) -> StateResult:
        """处理验证反馈"""
        try:
            # 1. 解析反馈内容
            feedback_analysis = await self._analyze_feedback(user_input, current_step)
            
            # 2. 更新验证步骤状态
            if current_step:
                step_id = current_step.get("id")
                self.execution_progress[step_id] = {
                    "status": "completed",
                    "feedback": user_input,
                    "analysis": feedback_analysis,
                    "completed_at": datetime.now().isoformat()
                }
                
                # 更新验证引擎中的步骤状态
                self.validation_engine.update_step_status(
                    step_id, "completed", f"用户反馈: {user_input[:100]}"
                )
            
            # 3. 记录学习成果
            learning_id = self.learning_accumulator.add_learning(
                title=f"验证反馈: {current_step.get('description', '未知验证')[:50]}",
                content=user_input,
                learning_type=LearningType.HYPOTHESIS_VALIDATION,
                source="用户验证反馈",
                confidence=feedback_analysis.get("confidence", 0.7),
                impact_level=feedback_analysis.get("impact_level", "medium"),
                related_hypotheses=[current_step.get("hypothesis_id", "")],
                actionable_insights=feedback_analysis.get("insights", [])
            )
            
            # 4. 判断是否需要继续验证
            execution_status = self._assess_execution_status(context.get("validation_plans", []))
            
            # 5. 生成反馈确认和下一步指导
            response_message = await self._generate_feedback_response(
                feedback_analysis, execution_status, context
            )
            
            return StateResult(
                success=True,
                message=response_message,
                data={
                    "feedback_processed": True,
                    "learning_id": learning_id,
                    "execution_status": execution_status,
                    "validation_completed": execution_status["all_completed"],
                    "next_state": "learning_summary" if execution_status["all_completed"] else "validation_execution"
                }
            )
            
        except Exception as e:
            logger.error(f"处理验证反馈失败: {e}")
            return StateResult(
                success=False,
                message=f"处理验证反馈时出现错误: {str(e)}",
                data={"error": str(e)}
            )
    
    async def _analyze_feedback(self, user_input: str, current_step: Dict[str, Any]) -> Dict[str, Any]:
        """分析用户反馈"""
        try:
            # 构建分析prompt
            analysis_prompt = f"""
请分析以下验证反馈：

验证方法：{current_step.get('description', '未知')}
用户反馈：{user_input}

请从以下角度分析：
1. 反馈的可信度 (0-1)
2. 对假设的支持程度 (支持/反对/中性)
3. 影响级别 (high/medium/low)
4. 关键洞察点
5. 可行动的建议

请以JSON格式返回分析结果。
"""
            
            response = await llm_service.generate_response(
                prompt=analysis_prompt,
                system_prompt="你是一个专业的创业验证分析专家，擅长从用户反馈中提取有价值的洞察。",
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.3,
                max_tokens=800
            )
            
            # 尝试解析JSON响应
            import json
            import re
            
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    analysis = json.loads(json_match.group())
                    return {
                        "confidence": analysis.get("confidence", 0.7),
                        "support_level": analysis.get("support_level", "中性"),
                        "impact_level": analysis.get("impact_level", "medium"),
                        "insights": analysis.get("insights", []),
                        "recommendations": analysis.get("recommendations", [])
                    }
                except json.JSONDecodeError:
                    pass
            
            # 如果JSON解析失败，使用简单的文本分析
            return self._simple_feedback_analysis(user_input)
            
        except Exception as e:
            logger.error(f"分析反馈失败: {e}")
            return self._simple_feedback_analysis(user_input)