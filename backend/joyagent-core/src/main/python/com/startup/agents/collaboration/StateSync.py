#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
状态同步组件
管理双智能体间的状态同步
"""

import asyncio
import json
from typing import Dict, Any, Optional, Set, List
from datetime import datetime

# 尝试导入loguru，如果失败则使用标准logging
try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

from .CollaborationSignalProcessor import CollaborationSignal, SignalType, SignalPriority


class StateConflict:
    """状态冲突"""
    
    def __init__(
        self,
        field_path: str,
        guidance_value: Any,
        scoring_value: Any,
        conflict_type: str = "value_mismatch"
    ):
        self.conflict_id = f"conflict_{int(datetime.now().timestamp() * 1000)}"
        self.field_path = field_path
        self.guidance_value = guidance_value
        self.scoring_value = scoring_value
        self.conflict_type = conflict_type
        self.created_at = datetime.now()
        self.resolved = False
        self.resolution_strategy = None
        self.resolved_value = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "conflict_id": self.conflict_id,
            "field_path": self.field_path,
            "guidance_value": self.guidance_value,
            "scoring_value": self.scoring_value,
            "conflict_type": self.conflict_type,
            "created_at": self.created_at.isoformat(),
            "resolved": self.resolved,
            "resolution_strategy": self.resolution_strategy,
            "resolved_value": self.resolved_value
        }


class StateSync:
    """状态同步管理器"""
    
    def __init__(self):
        self.guidance_state = {}
        self.scoring_state = {}
        self.shared_state = {}
        self.conflicts = []
        self.sync_lock = asyncio.Lock()
        
        # 同步配置
        self.config = {
            "conflict_resolution_strategy": "scoring_priority",  # scoring_priority, guidance_priority, merge
            "sync_interval": 1.0,  # 秒
            "max_conflicts": 50,
            "auto_resolve": True
        }
        
        # 需要同步的字段
        self.sync_fields = {
            "hypothesis_scores",
            "validation_progress", 
            "risk_alerts",
            "current_stage",
            "user_context",
            "project_info"
        }
        
        # 同步统计
        self.stats = {
            "sync_count": 0,
            "conflict_count": 0,
            "resolved_conflicts": 0,
            "last_sync": None
        }
    
    async def update_guidance_state(self, state_updates: Dict[str, Any]):
        """更新创业引导智能体状态"""
        async with self.sync_lock:
            self.guidance_state.update(state_updates)
            await self._trigger_sync("guidance_agent")
    
    async def update_scoring_state(self, state_updates: Dict[str, Any]):
        """更新评分智能体状态"""
        async with self.sync_lock:
            self.scoring_state.update(state_updates)
            await self._trigger_sync("scoring_agent")
    
    async def _trigger_sync(self, source_agent: str):
        """触发状态同步"""
        try:
            # 检测冲突
            conflicts = self._detect_conflicts()
            
            if conflicts:
                logger.warning(f"检测到 {len(conflicts)} 个状态冲突")
                self.conflicts.extend(conflicts)
                self.stats["conflict_count"] += len(conflicts)
                
                # 自动解决冲突
                if self.config["auto_resolve"]:
                    await self._resolve_conflicts(conflicts)
            
            # 更新共享状态
            await self._update_shared_state()
            
            # 更新统计
            self.stats["sync_count"] += 1
            self.stats["last_sync"] = datetime.now().isoformat()
            
            logger.debug(f"状态同步完成，来源: {source_agent}")
            
        except Exception as e:
            logger.error(f"状态同步失败: {e}")
    
    def _detect_conflicts(self) -> List[StateConflict]:
        """检测状态冲突"""
        conflicts = []
        
        # 检查同步字段中的冲突
        for field in self.sync_fields:
            guidance_value = self.guidance_state.get(field)
            scoring_value = self.scoring_state.get(field)
            
            if guidance_value is not None and scoring_value is not None:
                if self._values_conflict(guidance_value, scoring_value):
                    conflict = StateConflict(
                        field_path=field,
                        guidance_value=guidance_value,
                        scoring_value=scoring_value,
                        conflict_type=self._classify_conflict(guidance_value, scoring_value)
                    )
                    conflicts.append(conflict)
        
        return conflicts
    
    def _values_conflict(self, value1: Any, value2: Any) -> bool:
        """判断两个值是否冲突"""
        # 类型不同
        if type(value1) != type(value2):
            return True
        
        # 字典类型的深度比较
        if isinstance(value1, dict) and isinstance(value2, dict):
            return self._dict_conflicts(value1, value2)
        
        # 列表类型的比较
        if isinstance(value1, list) and isinstance(value2, list):
            return set(value1) != set(value2)
        
        # 基础类型的比较
        return value1 != value2
    
    def _dict_conflicts(self, dict1: Dict[str, Any], dict2: Dict[str, Any]) -> bool:
        """检查字典是否有冲突"""
        all_keys = set(dict1.keys()) | set(dict2.keys())
        
        for key in all_keys:
            val1 = dict1.get(key)
            val2 = dict2.get(key)
            
            if val1 is not None and val2 is not None and val1 != val2:
                return True
        
        return False
    
    def _classify_conflict(self, value1: Any, value2: Any) -> str:
        """分类冲突类型"""
        if type(value1) != type(value2):
            return "type_mismatch"
        elif isinstance(value1, dict):
            return "dict_conflict"
        elif isinstance(value1, list):
            return "list_conflict"
        else:
            return "value_mismatch" 
   
    async def _resolve_conflicts(self, conflicts: List[StateConflict]):
        """解决状态冲突"""
        for conflict in conflicts:
            try:
                resolved_value = await self._resolve_single_conflict(conflict)
                
                if resolved_value is not None:
                    # 更新共享状态
                    self.shared_state[conflict.field_path] = resolved_value
                    
                    # 标记冲突已解决
                    conflict.resolved = True
                    conflict.resolved_value = resolved_value
                    conflict.resolution_strategy = self.config["conflict_resolution_strategy"]
                    
                    self.stats["resolved_conflicts"] += 1
                    logger.info(f"冲突已解决: {conflict.field_path}")
                
            except Exception as e:
                logger.error(f"解决冲突失败: {conflict.conflict_id}, {e}")
    
    async def _resolve_single_conflict(self, conflict: StateConflict) -> Any:
        """解决单个冲突"""
        strategy = self.config["conflict_resolution_strategy"]
        
        if strategy == "scoring_priority":
            # 评分智能体优先
            return conflict.scoring_value
        elif strategy == "guidance_priority":
            # 引导智能体优先
            return conflict.guidance_value
        elif strategy == "merge":
            # 尝试合并
            return self._merge_values(conflict.guidance_value, conflict.scoring_value)
        else:
            # 默认使用评分智能体的值
            return conflict.scoring_value
    
    def _merge_values(self, guidance_value: Any, scoring_value: Any) -> Any:
        """合并两个值"""
        # 字典合并
        if isinstance(guidance_value, dict) and isinstance(scoring_value, dict):
            merged = guidance_value.copy()
            merged.update(scoring_value)
            return merged
        
        # 列表合并
        if isinstance(guidance_value, list) and isinstance(scoring_value, list):
            return list(set(guidance_value + scoring_value))
        
        # 其他情况使用评分智能体的值
        return scoring_value
    
    async def _update_shared_state(self):
        """更新共享状态"""
        # 合并两个智能体的状态
        for field in self.sync_fields:
            guidance_value = self.guidance_state.get(field)
            scoring_value = self.scoring_state.get(field)
            
            # 如果没有冲突，直接使用可用的值
            if guidance_value is not None and scoring_value is None:
                self.shared_state[field] = guidance_value
            elif scoring_value is not None and guidance_value is None:
                self.shared_state[field] = scoring_value
            elif guidance_value is not None and scoring_value is not None:
                # 如果有冲突但未解决，使用评分智能体的值
                if field not in self.shared_state:
                    self.shared_state[field] = scoring_value
    
    def get_shared_state(self) -> Dict[str, Any]:
        """获取共享状态"""
        return self.shared_state.copy()
    
    def get_conflicts(self, resolved: Optional[bool] = None) -> List[StateConflict]:
        """获取冲突列表"""
        if resolved is None:
            return self.conflicts.copy()
        else:
            return [c for c in self.conflicts if c.resolved == resolved]
    
    def clear_resolved_conflicts(self):
        """清除已解决的冲突"""
        self.conflicts = [c for c in self.conflicts if not c.resolved]
    
    def get_sync_stats(self) -> Dict[str, Any]:
        """获取同步统计"""
        return {
            **self.stats,
            "active_conflicts": len([c for c in self.conflicts if not c.resolved]),
            "total_conflicts": len(self.conflicts),
            "guidance_state_size": len(self.guidance_state),
            "scoring_state_size": len(self.scoring_state),
            "shared_state_size": len(self.shared_state)
        }
    
    async def force_sync(self):
        """强制同步"""
        async with self.sync_lock:
            await self._trigger_sync("manual")
    
    def set_sync_fields(self, fields: Set[str]):
        """设置需要同步的字段"""
        self.sync_fields = fields
        logger.info(f"更新同步字段: {fields}")
    
    def add_sync_field(self, field: str):
        """添加同步字段"""
        self.sync_fields.add(field)
        logger.info(f"添加同步字段: {field}")
    
    def remove_sync_field(self, field: str):
        """移除同步字段"""
        self.sync_fields.discard(field)
        logger.info(f"移除同步字段: {field}")
    
    def configure(self, **kwargs):
        """配置同步器"""
        for key, value in kwargs.items():
            if key in self.config:
                self.config[key] = value
                logger.info(f"更新配置: {key} = {value}")
    
    def reset(self):
        """重置状态同步器"""
        self.guidance_state.clear()
        self.scoring_state.clear()
        self.shared_state.clear()
        self.conflicts.clear()
        self.stats = {
            "sync_count": 0,
            "conflict_count": 0,
            "resolved_conflicts": 0,
            "last_sync": None
        }
        logger.info("状态同步器已重置")


# 全局状态同步器实例
state_sync = StateSync()