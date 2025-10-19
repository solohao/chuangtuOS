#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证设计状态
负责为假设设计具体的验证方法和计划
"""

from typing import Dict, Any, List, Optional
from loguru import logger

from .BaseState import BaseState, StateResult
from ...prompts.StartupPromptManager import prompt_manager, PromptType
from ...managers.ValidationEngine import ValidationEngine, ValidationMethod
from com.jd.genie.agent.llm.LLMService import llm_service


class ValidationDesignState(BaseState):
    """验证设计状态"""
    
    def __init__(self):
        super().__init__("验证设计状态")
        self.validation_engine = ValidationEngine()
        self.designed_plans = {}
        self.design_attempts = 0
        self.max_attempts = 3
    
    async def process(self, user_input: str, context: Dict[str, Any]) -> StateResult:
        """处理验证设计逻辑"""
        try:
            logger.info(f"验证设计状态处理用户输入: {user_input[:50]}...")
            
            # 1. 获取假设数据
            hypothesis_data = context.get("hypothesis_data")
            if not hypothesis_data:
                return StateResult(
                    success=False,
                    message="缺少假设数据，无法设计验证方法",
                    data={"error": "missing_hypothesis_data"}
                )
            
            # 2. 识别需要验证的关键假设
            key_hypotheses = self._identify_key_hypotheses(hypothesis_data, context)
            
            # 3. 为关键假设设计验证方法
            validation_plans = await self._design_validation_methods(
                key_hypotheses, user_input, context
            )
            
            # 4. 生成验证指导
            validation_guidance = await self._generate_validation_guidance(
                validation_plans, context
            )
            
            # 5. 判断设计完整性
            design_completeness = self._assess_design_completeness(validation_plans)
            
            # 6. 决定下一步行动
            next_action = self._determine_next_action(design_completeness, context)
            
            result = StateResult(
                success=True,
                message=validation_guidance,
                data={
                    "validation_plans": validation_plans,
                    "design_completeness": design_completeness,
                    "next_state": next_action["next_state"],
                    "validation_methods_ready": next_action["methods_ready"]
                }
            )
            
            self._record_processing(user_input, result)
            return result
            
        except Exception as e:
            logger.error(f"验证设计状态处理失败: {e}")
            return StateResult(
                success=False,
                message=f"验证设计处理出现错误: {str(e)}",
                data={"error": str(e)}
            )
    
    def _identify_key_hypotheses(self, hypothesis_data: Dict[str, Any], context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """识别需要优先验证的关键假设"""
        key_hypotheses = []
        
        # 设置评分阈值，低于此分数的假设需要优先验证
        low_score_threshold = 60
        
        for layer_name, layer_data in hypothesis_data.items():
            if not isinstance(layer_data, dict):
                continue
                
            for dimension, score in layer_data.items():
                if isinstance(score, (int, float)) and score < low_score_threshold:
                    key_hypotheses.append({
                        "layer": layer_name,
                        "dimension": dimension,
                        "score": score,
                        "hypothesis_id": f"{layer_name}_{dimension}",
                        "priority": self._calculate_priority(layer_name, dimension, score)
                    })
        
        # 按优先级排序
        key_hypotheses.sort(key=lambda x: x["priority"], reverse=True)
        
        # 限制数量，避免一次设计太多验证方法
        max_hypotheses = context.get("max_validation_hypotheses", 5)
        return key_hypotheses[:max_hypotheses]
    
    def _calculate_priority(self, layer: str, dimension: str, score: float) -> int:
        """计算假设验证优先级"""
        # 基础优先级：分数越低优先级越高
        base_priority = max(0, 100 - score)
        
        # 层级权重调整
        layer_weights = {
            "problem_solution_fit": 1.2,    # 需求假设最重要
            "product_market_fit": 1.1,      # 市场假设次之
            "business_model_fit": 1.0,      # 商业假设
            "execution_fit": 0.9            # 执行假设
        }
        
        weight = layer_weights.get(layer, 1.0)
        return int(base_priority * weight)
    
    async def _design_validation_methods(
        self, 
        key_hypotheses: List[Dict[str, Any]], 
        user_input: str, 
        context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """为关键假设设计验证方法"""
        validation_plans = []
        
        # 提取用户资源信息
        user_resources = self._extract_user_resources(user_input, context)
        
        for hypothesis in key_hypotheses:
            try:
                # 使用验证引擎设计验证步骤
                validation_steps = self.validation_engine.design_validation_plan(
                    hypothesis_id=hypothesis["hypothesis_id"],
                    hypothesis_content=self._generate_hypothesis_description(hypothesis),
                    layer=hypothesis["layer"],
                    dimension=hypothesis["dimension"],
                    user_resources=user_resources
                )
                
                if validation_steps:
                    plan = {
                        "hypothesis": hypothesis,
                        "validation_steps": [step.to_dict() for step in validation_steps],
                        "estimated_total_time": self._estimate_total_time(validation_steps),
                        "estimated_total_cost": self._estimate_total_cost(validation_steps),
                        "recommended_sequence": self._recommend_execution_sequence(validation_steps)
                    }
                    validation_plans.append(plan)
                    
            except Exception as e:
                logger.error(f"为假设 {hypothesis['hypothesis_id']} 设计验证方法失败: {e}")
                continue
        
        return validation_plans
    
    def _extract_user_resources(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """从用户输入和上下文中提取资源信息"""
        resources = {
            "budget": "medium",
            "time": "medium",
            "team_size": "small",
            "technical_skills": "basic"
        }
        
        # 从用户输入中识别资源限制
        user_input_lower = user_input.lower()
        
        # 预算相关
        if any(word in user_input_lower for word in ["预算有限", "资金紧张", "成本低"]):
            resources["budget"] = "low"
        elif any(word in user_input_lower for word in ["预算充足", "资金充裕"]):
            resources["budget"] = "high"
        
        # 时间相关
        if any(word in user_input_lower for word in ["时间紧", "急需", "快速"]):
            resources["time"] = "low"
        elif any(word in user_input_lower for word in ["时间充足", "不急"]):
            resources["time"] = "high"
        
        # 从上下文获取更多信息
        if context.get("project_info"):
            project_info = context["project_info"]
            if project_info.get("stage") == "early":
                resources["budget"] = "low"  # 早期阶段通常预算有限
        
        return resources
    
    def _generate_hypothesis_description(self, hypothesis: Dict[str, Any]) -> str:
        """生成假设描述"""
        layer_names = {
            "problem_solution_fit": "需求假设",
            "product_market_fit": "市场假设",
            "business_model_fit": "商业假设",
            "execution_fit": "执行假设"
        }
        
        dimension_names = {
            "pain_point_existence": "痛点存在性",
            "pain_intensity": "痛点强度",
            "solution_effectiveness": "解决方案有效性",
            "alternative_analysis": "替代方案分析",
            "market_size": "市场规模",
            "market_growth": "市场增长",
            "user_acquisition": "用户获取",
            "competitive_positioning": "竞争定位",
            "payment_willingness": "付费意愿",
            "pricing_strategy": "定价策略",
            "revenue_model": "收入模式",
            "profitability": "盈利能力",
            "technical_feasibility": "技术可行性",
            "team_capability": "团队能力",
            "resource_adequacy": "资源充足性",
            "timing_validation": "时机验证"
        }
        
        layer_display = layer_names.get(hypothesis["layer"], hypothesis["layer"])
        dimension_display = dimension_names.get(hypothesis["dimension"], hypothesis["dimension"])
        
        return f"{layer_display}中的{dimension_display}假设"
    
    def _estimate_total_time(self, validation_steps: List) -> str:
        """估算总验证时间"""
        # 简单的时间估算逻辑
        if len(validation_steps) <= 1:
            return "1-2周"
        elif len(validation_steps) <= 2:
            return "2-3周"
        else:
            return "3-4周"
    
    def _estimate_total_cost(self, validation_steps: List) -> str:
        """估算总验证成本"""
        cost_levels = {"低": 1, "中": 2, "高": 3}
        total_cost_score = 0
        
        for step in validation_steps:
            cost = step.estimated_cost if hasattr(step, 'estimated_cost') else "低"
            total_cost_score += cost_levels.get(cost, 1)
        
        avg_cost = total_cost_score / len(validation_steps) if validation_steps else 1
        
        if avg_cost <= 1.3:
            return "低"
        elif avg_cost <= 2.3:
            return "中"
        else:
            return "高"
    
    def _recommend_execution_sequence(self, validation_steps: List) -> List[str]:
        """推荐执行顺序"""
        # 按优先级排序
        sorted_steps = sorted(validation_steps, key=lambda x: x.priority if hasattr(x, 'priority') else 5, reverse=True)
        return [step.id if hasattr(step, 'id') else f"step_{i}" for i, step in enumerate(sorted_steps)]
    
    async def _generate_validation_guidance(
        self, 
        validation_plans: List[Dict[str, Any]], 
        context: Dict[str, Any]
    ) -> str:
        """生成验证指导内容"""
        try:
            if not validation_plans:
                return "暂时没有需要优先验证的假设，您的项目假设相对完善。"
            
            # 构建验证指导的上下文
            guidance_context = {
                "validation_plans": validation_plans,
                "startup_type": context.get("startup_type", "unknown"),
                "user_resources": self._extract_user_resources("", context)
            }
            
            # 使用prompt管理器生成指导
            system_prompt = prompt_manager.get_system_prompt(PromptType.VALIDATION_GUIDANCE, guidance_context)
            user_prompt = prompt_manager.get_user_prompt(PromptType.VALIDATION_GUIDANCE, guidance_context)
            
            # 调用LLM生成指导
            response = await llm_service.generate_response(
                prompt=user_prompt,
                system_prompt=system_prompt,
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.7,
                max_tokens=2000
            )
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"生成验证指导失败: {e}")
            # 返回备用指导
            return self._generate_fallback_guidance(validation_plans)
    
    def _generate_fallback_guidance(self, validation_plans: List[Dict[str, Any]]) -> str:
        """生成备用验证指导"""
        if not validation_plans:
            return "您的假设相对完善，可以考虑进入执行阶段。"
        
        guidance_parts = [
            f"我为您设计了 {len(validation_plans)} 个关键假设的验证方案：",
            ""
        ]
        
        for i, plan in enumerate(validation_plans[:3], 1):  # 只显示前3个
            hypothesis = plan["hypothesis"]
            steps_count = len(plan["validation_steps"])
            
            guidance_parts.extend([
                f"{i}. {self._generate_hypothesis_description(hypothesis)}",
                f"   - 验证方法：{steps_count} 个验证步骤",
                f"   - 预计时间：{plan['estimated_total_time']}",
                f"   - 预计成本：{plan['estimated_total_cost']}",
                ""
            ])
        
        guidance_parts.extend([
            "建议按照优先级顺序进行验证，每完成一个假设的验证后，",
            "我们可以根据结果调整后续的验证计划。"
        ])
        
        return "\n".join(guidance_parts)
    
    def _assess_design_completeness(self, validation_plans: List[Dict[str, Any]]) -> float:
        """评估设计完整性"""
        if not validation_plans:
            return 0.0
        
        # 基于验证计划的数量和质量评估完整性
        completeness_score = 0.0
        
        for plan in validation_plans:
            # 每个计划的基础分数
            plan_score = 0.2
            
            # 验证步骤数量加分
            steps_count = len(plan.get("validation_steps", []))
            if steps_count >= 2:
                plan_score += 0.1
            if steps_count >= 3:
                plan_score += 0.1
            
            # 有推荐执行顺序加分
            if plan.get("recommended_sequence"):
                plan_score += 0.1
            
            completeness_score += plan_score
        
        # 标准化到0-1范围
        return min(1.0, completeness_score)
    
    def _determine_next_action(self, completeness: float, context: Dict[str, Any]) -> Dict[str, Any]:
        """决定下一步行动"""
        if completeness >= 0.8:
            # 验证设计完整，可以进入执行阶段
            return {
                "next_state": "validation_execution",
                "methods_ready": True
            }
        elif completeness >= 0.5:
            # 设计基本完成，但可能需要用户确认或补充
            return {
                "next_state": "validation_design",
                "methods_ready": False
            }
        else:
            # 设计不完整，可能需要更多假设信息
            return {
                "next_state": "hypothesis_formation",
                "methods_ready": False
            }
    
    def get_design_status(self) -> Dict[str, Any]:
        """获取设计状态信息"""
        return {
            "designed_plans_count": len(self.designed_plans),
            "design_attempts": self.design_attempts,
            "validation_engine_status": "active"
        }