#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
假设管理器
管理假设的生命周期、验证状态和演进历史
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger
from dataclasses import dataclass, asdict
from enum import Enum


class HypothesisStatus(Enum):
    """假设状态枚举"""
    FORMED = "formed"           # 已形成
    VALIDATING = "validating"   # 验证中
    VALIDATED = "validated"     # 已验证
    REJECTED = "rejected"       # 已拒绝
    MODIFIED = "modified"       # 已修改


@dataclass
class HypothesisRecord:
    """假设记录"""
    id: str
    layer: str                  # 假设层级
    dimension: str              # 具体维度
    content: str                # 假设内容
    score: float                # 评分
    status: HypothesisStatus    # 状态
    created_at: datetime
    updated_at: datetime
    validation_history: List[Dict[str, Any]]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "layer": self.layer,
            "dimension": self.dimension,
            "content": self.content,
            "score": self.score,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "validation_history": self.validation_history
        }


class HypothesisManager:
    """假设管理器"""
    
    def __init__(self):
        self.hypotheses: Dict[str, HypothesisRecord] = {}
        self.layer_structure = {
            "problem_solution_fit": {
                "pain_point_existence": "痛点存在性",
                "pain_intensity": "痛点强度",
                "solution_effectiveness": "解决方案有效性",
                "alternative_analysis": "替代方案分析"
            },
            "product_market_fit": {
                "market_size": "市场规模",
                "market_growth": "市场增长",
                "user_acquisition": "用户获取",
                "competitive_positioning": "竞争定位"
            },
            "business_model_fit": {
                "payment_willingness": "付费意愿",
                "pricing_strategy": "定价策略",
                "revenue_model": "收入模式",
                "profitability": "盈利能力"
            },
            "execution_fit": {
                "technical_feasibility": "技术可行性",
                "team_capability": "团队能力",
                "resource_adequacy": "资源充足性",
                "timing_validation": "时机验证"
            }
        }
        
        logger.info("假设管理器初始化完成")
    
    def import_hypothesis_data(self, hypothesis_data: Dict[str, Any], startup_type: str = "unknown") -> List[str]:
        """导入假设数据"""
        imported_ids = []
        
        try:
            for layer_name, layer_data in hypothesis_data.items():
                if layer_name not in self.layer_structure:
                    logger.warning(f"未知的假设层: {layer_name}")
                    continue
                
                if not isinstance(layer_data, dict):
                    logger.warning(f"假设层 {layer_name} 数据格式错误")
                    continue
                
                for dimension, score in layer_data.items():
                    if dimension not in self.layer_structure[layer_name]:
                        logger.warning(f"未知的假设维度: {layer_name}.{dimension}")
                        continue
                    
                    # 创建假设记录
                    hypothesis_id = f"{layer_name}_{dimension}"
                    hypothesis_content = self._generate_hypothesis_content(layer_name, dimension, score, startup_type)
                    
                    record = HypothesisRecord(
                        id=hypothesis_id,
                        layer=layer_name,
                        dimension=dimension,
                        content=hypothesis_content,
                        score=float(score),
                        status=HypothesisStatus.FORMED,
                        created_at=datetime.now(),
                        updated_at=datetime.now(),
                        validation_history=[]
                    )
                    
                    self.hypotheses[hypothesis_id] = record
                    imported_ids.append(hypothesis_id)
            
            logger.info(f"成功导入 {len(imported_ids)} 个假设")
            return imported_ids
            
        except Exception as e:
            logger.error(f"导入假设数据失败: {e}")
            return []
    
    def _generate_hypothesis_content(self, layer: str, dimension: str, score: float, startup_type: str) -> str:
        """生成假设内容描述"""
        dimension_display = self.layer_structure[layer][dimension]
        
        # 基于评分生成假设强度描述
        if score >= 80:
            strength = "强"
        elif score >= 60:
            strength = "中等"
        elif score >= 40:
            strength = "较弱"
        else:
            strength = "很弱"
        
        return f"{dimension_display}假设 - 当前验证强度: {strength} ({score}分)"
    
    def get_hypothesis_by_id(self, hypothesis_id: str) -> Optional[HypothesisRecord]:
        """根据ID获取假设"""
        return self.hypotheses.get(hypothesis_id)
    
    def get_hypotheses_by_layer(self, layer: str) -> List[HypothesisRecord]:
        """获取指定层级的所有假设"""
        return [h for h in self.hypotheses.values() if h.layer == layer]
    
    def get_hypotheses_by_status(self, status: HypothesisStatus) -> List[HypothesisRecord]:
        """获取指定状态的所有假设"""
        return [h for h in self.hypotheses.values() if h.status == status]
    
    def update_hypothesis_score(self, hypothesis_id: str, new_score: float, reason: str = "") -> bool:
        """更新假设评分"""
        if hypothesis_id not in self.hypotheses:
            logger.warning(f"假设不存在: {hypothesis_id}")
            return False
        
        hypothesis = self.hypotheses[hypothesis_id]
        old_score = hypothesis.score
        hypothesis.score = new_score
        hypothesis.updated_at = datetime.now()
        
        # 记录更新历史
        update_record = {
            "action": "score_update",
            "old_score": old_score,
            "new_score": new_score,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        }
        hypothesis.validation_history.append(update_record)
        
        logger.info(f"假设 {hypothesis_id} 评分更新: {old_score} -> {new_score}")
        return True
    
    def update_hypothesis_status(self, hypothesis_id: str, new_status: HypothesisStatus, reason: str = "") -> bool:
        """更新假设状态"""
        if hypothesis_id not in self.hypotheses:
            logger.warning(f"假设不存在: {hypothesis_id}")
            return False
        
        hypothesis = self.hypotheses[hypothesis_id]
        old_status = hypothesis.status
        hypothesis.status = new_status
        hypothesis.updated_at = datetime.now()
        
        # 记录状态变更历史
        status_record = {
            "action": "status_change",
            "old_status": old_status.value,
            "new_status": new_status.value,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        }
        hypothesis.validation_history.append(status_record)
        
        logger.info(f"假设 {hypothesis_id} 状态更新: {old_status.value} -> {new_status.value}")
        return True
    
    def get_validation_progress(self) -> Dict[str, Any]:
        """获取验证进度统计"""
        total_hypotheses = len(self.hypotheses)
        if total_hypotheses == 0:
            return {
                "total": 0,
                "by_status": {},
                "by_layer": {},
                "overall_progress": 0.0
            }
        
        # 按状态统计
        status_counts = {}
        for status in HypothesisStatus:
            status_counts[status.value] = len(self.get_hypotheses_by_status(status))
        
        # 按层级统计
        layer_stats = {}
        for layer in self.layer_structure.keys():
            layer_hypotheses = self.get_hypotheses_by_layer(layer)
            layer_stats[layer] = {
                "total": len(layer_hypotheses),
                "average_score": sum(h.score for h in layer_hypotheses) / len(layer_hypotheses) if layer_hypotheses else 0,
                "validated": len([h for h in layer_hypotheses if h.status == HypothesisStatus.VALIDATED])
            }
        
        # 计算整体进度
        validated_count = status_counts.get(HypothesisStatus.VALIDATED.value, 0)
        overall_progress = validated_count / total_hypotheses if total_hypotheses > 0 else 0
        
        return {
            "total": total_hypotheses,
            "by_status": status_counts,
            "by_layer": layer_stats,
            "overall_progress": overall_progress
        }
    
    def get_weak_hypotheses(self, threshold: float = 50.0) -> List[HypothesisRecord]:
        """获取评分较低的假设"""
        return [h for h in self.hypotheses.values() if h.score < threshold]
    
    def get_hypothesis_summary(self) -> Dict[str, Any]:
        """获取假设摘要"""
        progress = self.get_validation_progress()
        weak_hypotheses = self.get_weak_hypotheses()
        
        return {
            "total_hypotheses": progress["total"],
            "validation_progress": progress["overall_progress"],
            "layer_averages": {
                layer: stats["average_score"] 
                for layer, stats in progress["by_layer"].items()
            },
            "weak_hypotheses_count": len(weak_hypotheses),
            "weak_hypotheses": [
                {
                    "id": h.id,
                    "layer": h.layer,
                    "dimension": h.dimension,
                    "score": h.score
                } for h in weak_hypotheses[:5]  # 只返回前5个
            ]
        }
    
    def export_hypotheses(self) -> Dict[str, Any]:
        """导出所有假设数据"""
        return {
            "hypotheses": [h.to_dict() for h in self.hypotheses.values()],
            "summary": self.get_hypothesis_summary(),
            "export_time": datetime.now().isoformat()
        }
    
    def clear_hypotheses(self):
        """清空所有假设"""
        self.hypotheses.clear()
        logger.info("所有假设已清空")