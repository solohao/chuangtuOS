#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证引擎
设计和执行假设验证方法
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger
from dataclasses import dataclass
from enum import Enum


class ValidationMethod(Enum):
    """验证方法类型"""
    USER_INTERVIEW = "user_interview"           # 用户访谈
    SURVEY = "survey"                          # 问卷调研
    MVP_TEST = "mvp_test"                      # MVP测试
    MARKET_RESEARCH = "market_research"        # 市场调研
    COMPETITOR_ANALYSIS = "competitor_analysis" # 竞品分析
    PRICING_TEST = "pricing_test"              # 定价测试
    TECHNICAL_PROTOTYPE = "technical_prototype" # 技术原型
    EXPERT_REVIEW = "expert_review"            # 专家评审


@dataclass
class ValidationStep:
    """验证步骤"""
    id: str
    hypothesis_id: str
    method: ValidationMethod
    description: str
    expected_outcome: str
    success_criteria: str
    estimated_time: str
    estimated_cost: str
    resources_needed: List[str]
    priority: int  # 1-10, 10最高
    status: str = "planned"  # planned, in_progress, completed, failed
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "hypothesis_id": self.hypothesis_id,
            "method": self.method.value,
            "description": self.description,
            "expected_outcome": self.expected_outcome,
            "success_criteria": self.success_criteria,
            "estimated_time": self.estimated_time,
            "estimated_cost": self.estimated_cost,
            "resources_needed": self.resources_needed,
            "priority": self.priority,
            "status": self.status
        }


class ValidationEngine:
    """验证引擎"""
    
    def __init__(self):
        self.validation_steps: Dict[str, ValidationStep] = {}
        self.validation_templates = self._initialize_templates()
        
        logger.info("验证引擎初始化完成")
    
    def _initialize_templates(self) -> Dict[str, Dict[str, Any]]:
        """初始化验证方法模板"""
        return {
            ValidationMethod.USER_INTERVIEW.value: {
                "description_template": "通过深度访谈{target_users}，验证{hypothesis_aspect}",
                "default_time": "1-2周",
                "default_cost": "低",
                "default_resources": ["访谈大纲", "目标用户联系方式", "访谈记录工具"],
                "success_criteria_template": "至少{percentage}%的受访者确认{expected_result}"
            },
            ValidationMethod.SURVEY.value: {
                "description_template": "通过问卷调研{sample_size}人，验证{hypothesis_aspect}",
                "default_time": "1周",
                "default_cost": "低",
                "default_resources": ["问卷设计", "发放渠道", "数据分析工具"],
                "success_criteria_template": "问卷回收率达到{response_rate}%，{percentage}%受访者支持假设"
            },
            ValidationMethod.MVP_TEST.value: {
                "description_template": "开发最小可行产品测试{core_feature}，验证{hypothesis_aspect}",
                "default_time": "2-4周",
                "default_cost": "中",
                "default_resources": ["开发资源", "测试用户", "数据收集工具"],
                "success_criteria_template": "用户留存率达到{retention_rate}%，满意度超过{satisfaction_score}分"
            },
            ValidationMethod.MARKET_RESEARCH.value: {
                "description_template": "通过市场调研分析{market_aspect}，验证{hypothesis_aspect}",
                "default_time": "1-2周",
                "default_cost": "低",
                "default_resources": ["行业报告", "数据分析工具", "专业数据库"],
                "success_criteria_template": "市场数据支持假设，{key_metrics}达到预期"
            },
            ValidationMethod.PRICING_TEST.value: {
                "description_template": "通过定价实验测试{price_points}，验证{hypothesis_aspect}",
                "default_time": "2-3周",
                "default_cost": "中",
                "default_resources": ["测试平台", "目标用户群", "支付系统"],
                "success_criteria_template": "最优价格点的转化率达到{conversion_rate}%"
            }
        }
    
    def design_validation_plan(
        self, 
        hypothesis_id: str, 
        hypothesis_content: str,
        layer: str,
        dimension: str,
        user_resources: Dict[str, Any] = None
    ) -> List[ValidationStep]:
        """为假设设计验证计划"""
        try:
            logger.info(f"为假设 {hypothesis_id} 设计验证计划")
            
            # 根据假设层级和维度选择合适的验证方法
            recommended_methods = self._recommend_validation_methods(layer, dimension)
            
            validation_steps = []
            for i, method_info in enumerate(recommended_methods):
                step = self._create_validation_step(
                    hypothesis_id=hypothesis_id,
                    hypothesis_content=hypothesis_content,
                    method_info=method_info,
                    step_index=i,
                    user_resources=user_resources
                )
                validation_steps.append(step)
                self.validation_steps[step.id] = step
            
            logger.info(f"为假设 {hypothesis_id} 生成了 {len(validation_steps)} 个验证步骤")
            return validation_steps
            
        except Exception as e:
            logger.error(f"设计验证计划失败: {e}")
            return []
    
    def _recommend_validation_methods(self, layer: str, dimension: str) -> List[Dict[str, Any]]:
        """根据假设层级和维度推荐验证方法"""
        recommendations = []
        
        if layer == "problem_solution_fit":
            if dimension in ["pain_point_existence", "pain_intensity"]:
                recommendations.extend([
                    {
                        "method": ValidationMethod.USER_INTERVIEW,
                        "priority": 9,
                        "rationale": "深度访谈最适合验证痛点真实性和强度"
                    },
                    {
                        "method": ValidationMethod.SURVEY,
                        "priority": 7,
                        "rationale": "问卷调研可以验证痛点的普遍性"
                    }
                ])
            elif dimension == "solution_effectiveness":
                recommendations.extend([
                    {
                        "method": ValidationMethod.MVP_TEST,
                        "priority": 9,
                        "rationale": "MVP测试直接验证解决方案有效性"
                    },
                    {
                        "method": ValidationMethod.USER_INTERVIEW,
                        "priority": 8,
                        "rationale": "用户访谈收集解决方案反馈"
                    }
                ])
        
        elif layer == "product_market_fit":
            if dimension == "market_size":
                recommendations.extend([
                    {
                        "method": ValidationMethod.MARKET_RESEARCH,
                        "priority": 9,
                        "rationale": "市场调研是验证市场规模的最佳方法"
                    }
                ])
            elif dimension == "competitive_positioning":
                recommendations.extend([
                    {
                        "method": ValidationMethod.COMPETITOR_ANALYSIS,
                        "priority": 8,
                        "rationale": "竞品分析明确竞争定位"
                    }
                ])
        
        elif layer == "business_model_fit":
            if dimension == "payment_willingness":
                recommendations.extend([
                    {
                        "method": ValidationMethod.PRICING_TEST,
                        "priority": 9,
                        "rationale": "定价测试直接验证付费意愿"
                    },
                    {
                        "method": ValidationMethod.USER_INTERVIEW,
                        "priority": 7,
                        "rationale": "访谈了解用户付费心理"
                    }
                ])
        
        elif layer == "execution_fit":
            if dimension == "technical_feasibility":
                recommendations.extend([
                    {
                        "method": ValidationMethod.TECHNICAL_PROTOTYPE,
                        "priority": 9,
                        "rationale": "技术原型验证可行性"
                    },
                    {
                        "method": ValidationMethod.EXPERT_REVIEW,
                        "priority": 7,
                        "rationale": "专家评审技术方案"
                    }
                ])
        
        # 如果没有特定推荐，提供通用方法
        if not recommendations:
            recommendations.append({
                "method": ValidationMethod.USER_INTERVIEW,
                "priority": 6,
                "rationale": "用户访谈是通用的验证方法"
            })
        
        return sorted(recommendations, key=lambda x: x["priority"], reverse=True)
    
    def _create_validation_step(
        self,
        hypothesis_id: str,
        hypothesis_content: str,
        method_info: Dict[str, Any],
        step_index: int,
        user_resources: Dict[str, Any] = None
    ) -> ValidationStep:
        """创建验证步骤"""
        method = method_info["method"]
        template = self.validation_templates[method.value]
        
        step_id = f"{hypothesis_id}_step_{step_index + 1}"
        
        # 生成描述
        description = self._generate_step_description(method, hypothesis_content, template)
        
        # 生成成功标准
        success_criteria = self._generate_success_criteria(method, template)
        
        # 调整资源和时间估算
        estimated_time, estimated_cost, resources = self._adjust_for_user_resources(
            template, user_resources
        )
        
        return ValidationStep(
            id=step_id,
            hypothesis_id=hypothesis_id,
            method=method,
            description=description,
            expected_outcome=f"验证{hypothesis_content}的有效性",
            success_criteria=success_criteria,
            estimated_time=estimated_time,
            estimated_cost=estimated_cost,
            resources_needed=resources,
            priority=method_info["priority"]
        )
    
    def _generate_step_description(self, method: ValidationMethod, hypothesis_content: str, template: Dict[str, Any]) -> str:
        """生成步骤描述"""
        desc_template = template["description_template"]
        
        # 简单的模板填充
        if method == ValidationMethod.USER_INTERVIEW:
            return desc_template.format(
                target_users="10-15位目标用户",
                hypothesis_aspect=hypothesis_content
            )
        elif method == ValidationMethod.SURVEY:
            return desc_template.format(
                sample_size="100-200",
                hypothesis_aspect=hypothesis_content
            )
        else:
            return desc_template.format(
                hypothesis_aspect=hypothesis_content,
                core_feature="核心功能",
                market_aspect="相关市场",
                price_points="不同价格点",
                key_metrics="关键指标"
            )
    
    def _generate_success_criteria(self, method: ValidationMethod, template: Dict[str, Any]) -> str:
        """生成成功标准"""
        criteria_template = template["success_criteria_template"]
        
        if method == ValidationMethod.USER_INTERVIEW:
            return criteria_template.format(
                percentage="70",
                expected_result="假设成立"
            )
        elif method == ValidationMethod.SURVEY:
            return criteria_template.format(
                response_rate="30",
                percentage="60"
            )
        elif method == ValidationMethod.MVP_TEST:
            return criteria_template.format(
                retention_rate="20",
                satisfaction_score="4"
            )
        elif method == ValidationMethod.PRICING_TEST:
            return criteria_template.format(
                conversion_rate="5"
            )
        else:
            return criteria_template.format(
                key_metrics="关键指标"
            )
    
    def _adjust_for_user_resources(self, template: Dict[str, Any], user_resources: Dict[str, Any] = None) -> tuple:
        """根据用户资源调整估算"""
        estimated_time = template["default_time"]
        estimated_cost = template["default_cost"]
        resources = template["default_resources"].copy()
        
        if user_resources:
            # 根据用户预算调整
            budget = user_resources.get("budget", "medium")
            if budget == "low":
                estimated_cost = "低"
                estimated_time = estimated_time.replace("1-2周", "2-3周")  # 预算低可能需要更多时间
            elif budget == "high":
                estimated_cost = "中"
                resources.append("专业咨询服务")
        
        return estimated_time, estimated_cost, resources
    
    def get_validation_step(self, step_id: str) -> Optional[ValidationStep]:
        """获取验证步骤"""
        return self.validation_steps.get(step_id)
    
    def update_step_status(self, step_id: str, new_status: str, notes: str = "") -> bool:
        """更新验证步骤状态"""
        if step_id not in self.validation_steps:
            logger.warning(f"验证步骤不存在: {step_id}")
            return False
        
        step = self.validation_steps[step_id]
        old_status = step.status
        step.status = new_status
        
        logger.info(f"验证步骤 {step_id} 状态更新: {old_status} -> {new_status}")
        if notes:
            logger.info(f"更新说明: {notes}")
        
        return True
    
    def get_steps_by_hypothesis(self, hypothesis_id: str) -> List[ValidationStep]:
        """获取指定假设的所有验证步骤"""
        return [step for step in self.validation_steps.values() if step.hypothesis_id == hypothesis_id]
    
    def get_steps_by_status(self, status: str) -> List[ValidationStep]:
        """获取指定状态的所有验证步骤"""
        return [step for step in self.validation_steps.values() if step.status == status]
    
    def get_validation_summary(self) -> Dict[str, Any]:
        """获取验证摘要"""
        total_steps = len(self.validation_steps)
        if total_steps == 0:
            return {
                "total_steps": 0,
                "by_status": {},
                "by_method": {},
                "completion_rate": 0.0
            }
        
        # 按状态统计
        status_counts = {}
        for step in self.validation_steps.values():
            status_counts[step.status] = status_counts.get(step.status, 0) + 1
        
        # 按方法统计
        method_counts = {}
        for step in self.validation_steps.values():
            method = step.method.value
            method_counts[method] = method_counts.get(method, 0) + 1
        
        # 计算完成率
        completed_count = status_counts.get("completed", 0)
        completion_rate = completed_count / total_steps if total_steps > 0 else 0
        
        return {
            "total_steps": total_steps,
            "by_status": status_counts,
            "by_method": method_counts,
            "completion_rate": completion_rate
        }
    
    def export_validation_plan(self) -> Dict[str, Any]:
        """导出验证计划"""
        return {
            "validation_steps": [step.to_dict() for step in self.validation_steps.values()],
            "summary": self.get_validation_summary(),
            "export_time": datetime.now().isoformat()
        }
    
    def clear_validation_steps(self):
        """清空所有验证步骤"""
        self.validation_steps.clear()
        logger.info("所有验证步骤已清空")