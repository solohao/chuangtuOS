#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创业工具包
包含创业项目评估、报告生成等工具
"""

# 导出主要功能
from .report import generate_html_report
from .report.structured_report_generator import generate_structured_report
from .suggestions.suggestions_generator import generate_structured_suggestions
from .util.html_utils import clean_html_content

__all__ = [
    "generate_html_report",
    "generate_structured_report", 
    "generate_structured_suggestions",
    "clean_html_content"
] 