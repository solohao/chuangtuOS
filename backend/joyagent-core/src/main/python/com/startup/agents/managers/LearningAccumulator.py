#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学习积累器
积累和整合验证学习成果
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger
from dataclasses import dataclass
from enum import Enum


class LearningType(Enum):
    """学习类型"""
    HYPOTHESIS_VALIDATION = "hypothesis_validation"    # 假设验证学习
    USER_INSIGHT = "user_insight"                      # 用户洞察
    MARKET_DISCOVERY = "market_discovery"              # 市场发现
    BUSINESS_MODEL_LEARNING = "business_model_learning" # 商业模式学习
    EXECUTION_LEARNING = "execution_learning"          # 执行学习


@dataclass
class LearningRecord:
    """学习记录"""
    id: str
    type: LearningType
    title: str
    content: str
    source: str                    # 学习来源
    confidence: float              # 置信度 0-1
    impact_level: str             # high, medium, low
    related_hypotheses: List[str]  # 相关假设ID
    actionable_insights: List[str] # 可行动的洞察
    created_at: datetime
    tags: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type.value,
            "title": self.title,
            "content": self.content,
            "source": self.source,
            "confidence": self.confidence,
            "impact_level": self.impact_level,
            "related_hypotheses": self.related_hypotheses,
            "actionable_insights": self.actionable_insights,
            "created_at": self.created_at.isoformat(),
            "tags": self.tags
        }


class LearningAccumulator:
    """学习积累器"""
    
    def __init__(self):
        self.learning_records: Dict[str, LearningRecord] = {}
        self.learning_patterns = {}
        self.insight_counter = 0
        
        logger.info("学习积累器初始化完成")
    
    def add_learning(
        self,
        title: str,
        content: str,
        learning_type: LearningType,
        source: str,
        confidence: float = 0.8,
        impact_level: str = "medium",
        related_hypotheses: List[str] = None,
        actionable_insights: List[str] = None,
        tags: List[str] = None
    ) -> str:
        """添加学习记录"""
        try:
            self.insight_counter += 1
            learning_id = f"learning_{self.insight_counter}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            record = LearningRecord(
                id=learning_id,
                type=learning_type,
                title=title,
                content=content,
                source=source,
                confidence=confidence,
                impact_level=impact_level,
                related_hypotheses=related_hypotheses or [],
                actionable_insights=actionable_insights or [],
                created_at=datetime.now(),
                tags=tags or []
            )
            
            self.learning_records[learning_id] = record
            
            # 更新学习模式
            self._update_learning_patterns(record)
            
            logger.info(f"添加学习记录: {title} (ID: {learning_id})")
            return learning_id
            
        except Exception as e:
            logger.error(f"添加学习记录失败: {e}")
            return ""
    
    def _update_learning_patterns(self, record: LearningRecord):
        """更新学习模式"""
        # 按类型统计
        type_key = record.type.value
        if type_key not in self.learning_patterns:
            self.learning_patterns[type_key] = {
                "count": 0,
                "high_impact_count": 0,
                "average_confidence": 0.0,
                "common_tags": {}
            }
        
        pattern = self.learning_patterns[type_key]
        pattern["count"] += 1
        
        if record.impact_level == "high":
            pattern["high_impact_count"] += 1
        
        # 更新平均置信度
        all_records_of_type = [r for r in self.learning_records.values() if r.type == record.type]
        pattern["average_confidence"] = sum(r.confidence for r in all_records_of_type) / len(all_records_of_type)
        
        # 统计常见标签
        for tag in record.tags:
            pattern["common_tags"][tag] = pattern["common_tags"].get(tag, 0) + 1
    
    def get_learning_by_id(self, learning_id: str) -> Optional[LearningRecord]:
        """根据ID获取学习记录"""
        return self.learning_records.get(learning_id)
    
    def get_learnings_by_type(self, learning_type: LearningType) -> List[LearningRecord]:
        """获取指定类型的学习记录"""
        return [r for r in self.learning_records.values() if r.type == learning_type]
    
    def get_learnings_by_hypothesis(self, hypothesis_id: str) -> List[LearningRecord]:
        """获取与指定假设相关的学习记录"""
        return [r for r in self.learning_records.values() if hypothesis_id in r.related_hypotheses]
    
    def get_high_impact_learnings(self) -> List[LearningRecord]:
        """获取高影响力的学习记录"""
        return [r for r in self.learning_records.values() if r.impact_level == "high"]
    
    def get_actionable_insights(self) -> List[str]:
        """获取所有可行动的洞察"""
        insights = []
        for record in self.learning_records.values():
            insights.extend(record.actionable_insights)
        return list(set(insights))  # 去重
    
    def search_learnings(self, query: str, tags: List[str] = None) -> List[LearningRecord]:
        """搜索学习记录"""
        results = []
        query_lower = query.lower()
        
        for record in self.learning_records.values():
            # 文本匹配
            text_match = (
                query_lower in record.title.lower() or 
                query_lower in record.content.lower()
            )
            
            # 标签匹配
            tag_match = True
            if tags:
                tag_match = any(tag in record.tags for tag in tags)
            
            if text_match and tag_match:
                results.append(record)
        
        # 按置信度和影响力排序
        return sorted(results, key=lambda r: (
            {"high": 3, "medium": 2, "low": 1}[r.impact_level],
            r.confidence
        ), reverse=True)
    
    def generate_learning_summary(self) -> Dict[str, Any]:
        """生成学习摘要"""
        total_learnings = len(self.learning_records)
        if total_learnings == 0:
            return {
                "total_learnings": 0,
                "by_type": {},
                "by_impact": {},
                "key_insights": [],
                "learning_patterns": {}
            }
        
        # 按类型统计
        type_counts = {}
        for learning_type in LearningType:
            type_counts[learning_type.value] = len(self.get_learnings_by_type(learning_type))
        
        # 按影响力统计
        impact_counts = {"high": 0, "medium": 0, "low": 0}
        for record in self.learning_records.values():
            impact_counts[record.impact_level] += 1
        
        # 提取关键洞察
        key_insights = []
        high_impact_learnings = self.get_high_impact_learnings()
        for record in high_impact_learnings[:5]:  # 取前5个
            key_insights.append({
                "title": record.title,
                "content": record.content[:100] + "..." if len(record.content) > 100 else record.content,
                "confidence": record.confidence,
                "source": record.source
            })
        
        return {
            "total_learnings": total_learnings,
            "by_type": type_counts,
            "by_impact": impact_counts,
            "key_insights": key_insights,
            "learning_patterns": self.learning_patterns,
            "actionable_insights_count": len(self.get_actionable_insights())
        }
    
    def suggest_next_hypotheses(self, current_hypotheses: List[str]) -> List[Dict[str, Any]]:
        """基于学习历史建议下一轮假设"""
        suggestions = []
        
        # 分析高影响力学习
        high_impact_learnings = self.get_high_impact_learnings()
        
        for record in high_impact_learnings:
            # 如果学习记录包含可行动洞察，转化为假设建议
            for insight in record.actionable_insights:
                if len(insight) > 10:  # 过滤太短的洞察
                    suggestions.append({
                        "suggested_hypothesis": insight,
                        "rationale": f"基于{record.source}的学习：{record.title}",
                        "confidence": record.confidence,
                        "priority": {"high": 3, "medium": 2, "low": 1}[record.impact_level],
                        "related_learning_id": record.id
                    })
        
        # 按优先级和置信度排序
        suggestions.sort(key=lambda x: (x["priority"], x["confidence"]), reverse=True)
        
        return suggestions[:3]  # 返回前3个建议
    
    def identify_learning_gaps(self, hypothesis_layers: List[str]) -> List[str]:
        """识别学习空白"""
        gaps = []
        
        # 检查每个假设层的学习覆盖度
        layer_learning_counts = {}
        for record in self.learning_records.values():
            for hypothesis_id in record.related_hypotheses:
                layer = hypothesis_id.split('_')[0] if '_' in hypothesis_id else 'unknown'
                layer_learning_counts[layer] = layer_learning_counts.get(layer, 0) + 1
        
        # 识别学习不足的层级
        for layer in hypothesis_layers:
            learning_count = layer_learning_counts.get(layer, 0)
            if learning_count < 2:  # 少于2个学习记录认为是空白
                gaps.append(f"{layer}层级的学习记录不足，建议加强验证")
        
        return gaps
    
    def export_learnings(self) -> Dict[str, Any]:
        """导出所有学习记录"""
        return {
            "learning_records": [record.to_dict() for record in self.learning_records.values()],
            "summary": self.generate_learning_summary(),
            "learning_patterns": self.learning_patterns,
            "export_time": datetime.now().isoformat()
        }
    
    def clear_learnings(self):
        """清空所有学习记录"""
        self.learning_records.clear()
        self.learning_patterns.clear()
        self.insight_counter = 0
        logger.info("所有学习记录已清空")