#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
状态基类
定义所有状态的通用接口和行为
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Tuple
from loguru import logger
from datetime import datetime


class StateResult:
    """状态处理结果"""
    
    def __init__(self, success: bool = True, message: str = "", data: Dict[str, Any] = None):
        self.success = success
        self.message = message
        self.data = data or {}
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "message": self.message,
            "data": self.data,
            "timestamp": self.timestamp.isoformat()
        }


class BaseState(ABC):
    """状态基类"""
    
    def __init__(self, name: str):
        self.name = name
        self.entry_time = None
        self.exit_time = None
        self.processing_history = []
        
    def enter(self, context: Dict[str, Any]):
        """进入状态时的处理"""
        self.entry_time = datetime.now()
        logger.info(f"进入状态: {self.name}")
        self._on_enter(context)
    
    def exit(self, context: Dict[str, Any]):
        """退出状态时的处理"""
        self.exit_time = datetime.now()
        duration = (self.exit_time - self.entry_time).total_seconds() if self.entry_time else 0
        logger.info(f"退出状态: {self.name} (停留时间: {duration:.2f}秒)")
        self._on_exit(context)
    
    @abstractmethod
    async def process(self, user_input: str, context: Dict[str, Any]) -> StateResult:
        """处理用户输入的核心方法"""
        pass
    
    def _on_enter(self, context: Dict[str, Any]):
        """子类可重写的进入状态处理"""
        pass
    
    def _on_exit(self, context: Dict[str, Any]):
        """子类可重写的退出状态处理"""
        pass
    
    def get_processing_history(self) -> list:
        """获取处理历史"""
        return self.processing_history.copy()
    
    def _record_processing(self, user_input: str, result: StateResult):
        """记录处理过程"""
        record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input[:100] + "..." if len(user_input) > 100 else user_input,
            "result": result.to_dict()
        }
        self.processing_history.append(record)
        
        # 保持历史记录在合理范围内
        if len(self.processing_history) > 10:
            self.processing_history = self.processing_history[-10:]
    
    def validate_context(self, context: Dict[str, Any], required_fields: list) -> bool:
        """验证上下文是否包含必要字段"""
        missing_fields = []
        for field in required_fields:
            if field not in context:
                missing_fields.append(field)
        
        if missing_fields:
            logger.warning(f"状态 {self.name} 缺少必要的上下文字段: {missing_fields}")
            return False
        
        return True
    
    def get_state_info(self) -> Dict[str, Any]:
        """获取状态信息"""
        return {
            "name": self.name,
            "entry_time": self.entry_time.isoformat() if self.entry_time else None,
            "exit_time": self.exit_time.isoformat() if self.exit_time else None,
            "processing_count": len(self.processing_history)
        }