#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学习总结状态
负责总结验证学习成果并规划下一轮验证循环
"""

from typing import Dict, Any, List, Optional
from loguru import logger
from datetime import datetime

from .BaseState import BaseState, StateResult
from ...managers.LearningAccumulator import LearningAccumulator, LearningType
from ...managers.HypothesisManager import HypothesisManager, HypothesisStatus
from com.jd.genie.agent.llm.LLMService import llm_service


class LearningSummaryState(BaseState):
    """学习总结状态"""
    
    def __init__(self):
        super().__init__("学习总结状态")
        self.learning_accumulator = LearningAccumulator()
        self.hypothesis_manager = HypothesisManager()
        self.summary_generated = False
        self.next_cycle_planned = False
    
    async def process(self, user_input: str, context: Dict[str, Any]) -> StateResult:
        """处理学习总结逻辑"""
        try:
            logger.info(f"学习总结状态处理用户输入: {user_input[:50]}...")
            
            # 1. 收集验证学习成果
            learning_summary = self._collect_learning_outcomes(context)
            
            # 2. 更新假设状态
            hypothesis_updates = self._update_hypothesis_status(learning_summary, context)
            
            # 3. 生成学习总结报告
            summary_report = await self._generate_learning_summary(
                learning_summary, hypothesis_updates, user_input, context
            )
            
            # 4. 识别学习空白和改进机会
            learning_gaps = self._identify_learning_gaps(context)
            improvement_opportunities = self._identify_improvement_opportunities(learning_summary)
            
            # 5. 规划下一轮验证循环
            next_cycle_plan = await self._plan_next_validation_cycle(
                learning_summary, user_input, context
            )
            
            # 6. 决定下一步行动
            next_action = self._determine_next_action(next_cycle_plan, context)
            
            result = StateResult(
                success=True,
                message=summary_report,
                data={
                    "learning_summary": learning_summary,
                    "hypothesis_updates": hypothesis_updates,
                    "learning_gaps": learning_gaps,
                    "improvement_opportunities": improvement_opportunities,
                    "next_cycle_plan": next_cycle_plan,
                    "next_state": next_action["next_state"],
                    "need_new_cycle": next_action["need_new_cycle"]
                }
            )
            
            self._record_processing(user_input, result)
            return result
            
        except Exception as e:
            logger.error(f"学习总结状态处理失败: {e}")
            return StateResult(
                success=False,
                message=f"学习总结处理出现错误: {str(e)}",
                data={"error": str(e)}
            )
    
    def _collect_learning_outcomes(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """收集验证学习成果"""
        # 从学习积累器获取学习记录
        all_learnings = list(self.learning_accumulator.learning_records.values())
        
        # 按类型分类学习成果
        learning_by_type = {}
        for learning_type in LearningType:
            learning_by_type[learning_type.value] = self.learning_accumulator.get_learnings_by_type(learning_type)
        
        # 获取高影响力学习
        high_impact_learnings = self.learning_accumulator.get_high_impact_learnings()
        
        # 获取可行动洞察
        actionable_insights = self.learning_accumulator.get_actionable_insights()
        
        # 计算学习统计
        learning_stats = {
            "total_learnings": len(all_learnings),
            "high_impact_count": len(high_impact_learnings),
            "actionable_insights_count": len(actionable_insights),
            "average_confidence": sum(l.confidence for l in all_learnings) / len(all_learnings) if all_learnings else 0
        }
        
        return {
            "all_learnings": [l.to_dict() for l in all_learnings],
            "learning_by_type": {k: [l.to_dict() for l in v] for k, v in learning_by_type.items()},
            "high_impact_learnings": [l.to_dict() for l in high_impact_learnings],
            "actionable_insights": actionable_insights,
            "learning_stats": learning_stats
        }
    
    def _update_hypothesis_status(self, learning_summary: Dict[str, Any], context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """基于学习成果更新假设状态"""
        updates = []
        
        # 获取所有学习记录
        all_learnings = learning_summary["all_learnings"]
        
        # 按假设ID分组学习记录
        learnings_by_hypothesis = {}
        for learning in all_learnings:
            for hypothesis_id in learning.get("related_hypotheses", []):
                if hypothesis_id not in learnings_by_hypothesis:
                    learnings_by_hypothesis[hypothesis_id] = []
                learnings_by_hypothesis[hypothesis_id].append(learning)
        
        # 更新每个假设的状态
        for hypothesis_id, related_learnings in learnings_by_hypothesis.items():
            if not related_learnings:
                continue
            
            # 计算平均置信度
            avg_confidence = sum(l.get("confidence", 0.5) for l in related_learnings) / len(related_learnings)
            
            # 分析支持程度
            support_levels = [l.get("support_level", "中性") for l in related_learnings if "support_level" in l]
            support_count = sum(1 for level in support_levels if level == "支持")
            oppose_count = sum(1 for level in support_levels if level == "反对")
            
            # 决定新状态
            if avg_confidence >= 0.8 and support_count > oppose_count:
                new_status = HypothesisStatus.VALIDATED
                new_score = min(100, 60 + avg_confidence * 40)  # 基于置信度调整分数
            elif avg_confidence >= 0.8 and oppose_count > support_count:
                new_status = HypothesisStatus.REJECTED
                new_score = max(0, 40 - avg_confidence * 40)
            else:
                new_status = HypothesisStatus.VALIDATING
                new_score = 50 + (avg_confidence - 0.5) * 50  # 中性调整
            
            # 更新假设管理器中的状态
            status_updated = self.hypothesis_manager.update_hypothesis_status(
                hypothesis_id, new_status, f"基于{len(related_learnings)}个验证学习更新"
            )
            score_updated = self.hypothesis_manager.update_hypothesis_score(
                hypothesis_id, new_score, f"基于验证结果调整，平均置信度: {avg_confidence:.2f}"
            )
            
            if status_updated or score_updated:
                updates.append({
                    "hypothesis_id": hypothesis_id,
                    "old_status": "unknown",  # 实际应该从历史记录获取
                    "new_status": new_status.value,
                    "new_score": new_score,
                    "confidence": avg_confidence,
                    "learning_count": len(related_learnings)
                })
        
        return updates
    
    def _identify_learning_gaps(self, context: Dict[str, Any]) -> List[str]:
        """识别学习空白"""
        hypothesis_layers = ["problem_solution_fit", "product_market_fit", "business_model_fit", "execution_fit"]
        return self.learning_accumulator.identify_learning_gaps(hypothesis_layers)
    
    def _identify_improvement_opportunities(self, learning_summary: Dict[str, Any]) -> List[str]:
        """识别改进机会"""
        opportunities = []
        
        stats = learning_summary.get("learning_stats", {})
        
        # 基于学习统计识别机会
        if stats.get("average_confidence", 0) < 0.7:
            opportunities.append("提高验证方法的可信度，收集更多客观数据")
        
        if stats.get("high_impact_count", 0) < 2:
            opportunities.append("寻找更多高影响力的验证机会")
        
        if stats.get("actionable_insights_count", 0) < 3:
            opportunities.append("从验证结果中提取更多可行动的洞察")
        
        return opportunities
    
    async def _generate_learning_summary(
        self, 
        learning_summary: Dict[str, Any], 
        hypothesis_updates: List[Dict[str, Any]], 
        user_input: str, 
        context: Dict[str, Any]
    ) -> str:
        """生成学习总结报告"""
        try:
            summary_prompt = f"""
基于以下验证学习成果，生成一份专业的学习总结报告：

学习统计：
- 总学习记录：{learning_summary['learning_stats']['total_learnings']}
- 高影响力学习：{learning_summary['learning_stats']['high_impact_count']}
- 平均置信度：{learning_summary['learning_stats']['average_confidence']:.2f}

假设更新：
{len(hypothesis_updates)} 个假设状态已更新

关键洞察：
{chr(10).join(learning_summary['actionable_insights'][:5])}

用户当前关注：{user_input}

请生成包含以下内容的总结：
1. 主要学习成果
2. 假设验证结果
3. 关键洞察和发现
4. 对项目的影响
5. 下一步建议
"""
            
            response = await llm_service.generate_response(
                prompt=summary_prompt,
                system_prompt="你是一个专业的创业导师，擅长总结验证学习成果并提供战略建议。",
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.7,
                max_tokens=2000
            )
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"生成学习总结失败: {e}")
            return self._generate_fallback_summary(learning_summary, hypothesis_updates)
    
    def _generate_fallback_summary(self, learning_summary: Dict[str, Any], hypothesis_updates: List[Dict[str, Any]]) -> str:
        """生成备用总结"""
        stats = learning_summary.get("learning_stats", {})
        
        summary_parts = [
            "## 验证学习总结",
            "",
            f"在这轮验证中，我们收集了 {stats.get('total_learnings', 0)} 个学习记录，",
            f"其中 {stats.get('high_impact_count', 0)} 个具有高影响力。",
            "",
            "### 主要成果：",
        ]
        
        # 添加关键洞察
        insights = learning_summary.get("actionable_insights", [])
        for i, insight in enumerate(insights[:3], 1):
            summary_parts.append(f"{i}. {insight}")
        
        summary_parts.extend([
            "",
            f"### 假设更新：",
            f"基于验证结果，我们更新了 {len(hypothesis_updates)} 个假设的状态。",
            "",
            "### 下一步建议：",
            "建议根据学习成果调整策略，继续验证关键假设。"
        ])
        
        return "\n".join(summary_parts)
    
    async def _plan_next_validation_cycle(self, learning_summary: Dict[str, Any], user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """规划下一轮验证循环"""
        # 基于学习历史建议下一轮假设
        next_hypotheses = self.learning_accumulator.suggest_next_hypotheses([])
        
        # 识别需要重点关注的领域
        focus_areas = []
        stats = learning_summary.get("learning_stats", {})
        
        if stats.get("average_confidence", 0) < 0.6:
            focus_areas.append("提高验证可信度")
        
        if len(next_hypotheses) > 0:
            focus_areas.append("验证新发现的假设")
        
        return {
            "need_new_cycle": len(next_hypotheses) > 0 or len(focus_areas) > 0,
            "suggested_hypotheses": next_hypotheses[:3],
            "focus_areas": focus_areas,
            "recommended_approach": "基于学习成果的迭代验证"
        }
    
    def _determine_next_action(self, next_cycle_plan: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """决定下一步行动"""
        if next_cycle_plan.get("need_new_cycle", False):
            return {
                "next_state": "hypothesis_formation",
                "need_new_cycle": True
            }
        else:
            return {
                "next_state": "learning_summary",
                "need_new_cycle": False
            }
    
    def can_transition_to(self, target_state: str) -> bool:
        """检查是否可以转换到目标状态"""
        valid_transitions = ["hypothesis_formation", "learning_summary"]
        return target_state in valid_transitions
    
    def get_completion_percentage(self) -> float:
        """获取状态完成度"""
        completion_factors = []
        
        # 检查是否生成了总结
        if self.summary_generated:
            completion_factors.append(0.4)
        
        # 检查是否规划了下一轮
        if self.next_cycle_planned:
            completion_factors.append(0.4)
        
        # 检查学习记录数量
        learning_count = len(self.learning_accumulator.learning_records)
        if learning_count > 0:
            completion_factors.append(min(0.2, learning_count * 0.05))
        
        return sum(completion_factors)
    
    def get_state_summary(self) -> Dict[str, Any]:
        """获取状态摘要"""
        learning_count = len(self.learning_accumulator.learning_records)
        high_impact_count = len(self.learning_accumulator.get_high_impact_learnings())
        
        return {
            "state_name": self.state_name,
            "completion_percentage": self.get_completion_percentage(),
            "learning_records_count": learning_count,
            "high_impact_learnings": high_impact_count,
            "summary_generated": self.summary_generated,
            "next_cycle_planned": self.next_cycle_planned,
            "processing_history": len(self.processing_history)
        }