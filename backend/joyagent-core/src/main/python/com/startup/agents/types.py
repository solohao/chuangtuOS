#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创业智能体类型定义
从旧版智能体中提取的类型定义，用于兼容性
"""

from enum import Enum
from typing import Dict, Any, List


class StartupType(Enum):
    """创业项目类型"""
    UNKNOWN = "unknown"
    TECH_STARTUP = "tech_startup"
    TRADITIONAL_BUSINESS = "traditional_business"
    SOCIAL_ENTERPRISE = "social_enterprise"
    PLATFORM_BUSINESS = "platform_business"


class HypothesisLayer(Enum):
    """假设层级"""
    NEED = "need"
    MARKET = "market"
    BUSINESS = "business"
    EXECUTION = "execution"


class ValidationStage(Enum):
    """验证阶段"""
    INITIAL = "initial"
    PROTOTYPE = "prototype"
    MVP = "mvp"
    MARKET_TEST = "market_test"
    SCALE = "scale"