#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTML工具函数
处理HTML内容的工具函数  主要用于处理AI生成报告时附带的的HTML标记以及提出相关数据
"""
import re
from typing import Optional


def clean_html_content(content: str) -> str:
    """清理HTML内容，移除Markdown代码块标记等"""
    # 移除开头的Markdown代码块标记
    if content.startswith("```html"):
        content = content[len("```html"):]
    elif content.startswith("```\nhtml"):
        content = content[len("```\nhtml"):]
    elif content.startswith("```"):
        content = content[len("```"):]
    
    # 移除结尾的Markdown代码块标记
    if content.endswith("```"):
        content = content[:-3]
    
    # 移除可能的HTML注释
    content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)
    
    # 修复可能的HTML标签问题
    content = content.replace('&lt;', '<').replace('&gt;', '>')
    
    # 修复HTML标签格式问题 - 确保标签和属性之间有空格
    content = re.sub(r'<(\w+)([A-Za-z-]+=)', r'<\1 \2', content)  # <divclass= -> <div class=
    content = re.sub(r'>([A-Za-z-]+=)', r'> \1', content)  # >class= -> > class=
    
    # 修复连续的标签问题
    content = re.sub(r'></([^>]+)><', r'></\1> <', content)  # ></div><div -> ></div> <div
    
    # 确保自闭合标签正确格式化
    content = re.sub(r'<(input|img|br|hr)([^>]*?)([^/])>', r'<\1\2\3 />', content)
    
    return content.strip()


def ensure_html_structure(content: str) -> str:
    """确保HTML内容具有完整的结构"""
    if not content.strip().startswith("<!DOCTYPE") and not content.strip().startswith("<html"):
        # 如果不是完整的HTML文档，则包装为HTML文档
        if not content.strip().startswith("<"):
            # 如果不是以HTML标签开头，则包装为div
            content = f"<div>{content}</div>"
        
        # 包装为完整的HTML文档
        content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>创业项目评分报告</title>
</head>
<body>
    {content}
</body>
</html>
"""
    
    return content


def update_html_timestamp(content: str, timestamp: str) -> str:
    """更新HTML内容中的时间戳"""
    # 替换生成时间占位符
    return content.replace(
        '<p>生成时间：正在分析中...</p>', 
        f'<p>生成时间：{timestamp}</p>'
    )


def remove_loading_indicator(content: str) -> str:
    """移除加载指示器"""
    return content.replace(
        '<div class="loading-indicator">正在生成报告内容，请稍候...</div>', 
        ''
    )


def markdown_to_html_simple(md: str) -> str:
    """极简Markdown->HTML转换，避免引入外部依赖。
    仅转换常用标题、加粗、列表与段落。
    """
    html_lines = []
    for line in md.splitlines():
        line = line.rstrip()
        if not line:
            continue
        # 标题
        if line.startswith('### '):
            html_lines.append(f"<h3>{line[4:]}</h3>")
        elif line.startswith('## '):
            html_lines.append(f"<h2>{line[3:]}</h2>")
        elif line.startswith('# '):
            html_lines.append(f"<h1>{line[2:]}</h1>")
        # 列表
        elif line.startswith('- '):
            # 简单将连续的列表项包一层<ul>
            if not html_lines or not html_lines[-1].startswith('<ul'):
                html_lines.append('<ul>')
            html_lines.append(f"<li>{line[2:]}</li>")
        else:
            # 加粗替换
            text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', line)
            html_lines.append(f"<p>{text}</p>")
    # 结束未闭合的<ul>
    if html_lines and html_lines[-1].startswith('<li'):
        html_lines.append('</ul>')
    return '\n'.join(html_lines)


def extract_charts_data(content: str) -> Optional[dict]:
    """从HTML内容中提取图表数据"""
    # 尝试提取雷达图数据
    radar_match = re.search(r'value:\s*\[([\d\.\s,]+)\]', content)
    if radar_match:
        try:
            radar_values = [float(v.strip()) for v in radar_match.group(1).split(',')]
            return {
                "radar": radar_values
            }
        except (ValueError, IndexError):
            pass
    
    return None


def extract_scoring_data(content: str) -> Optional[dict]:
    """从LLM生成的内容中提取四层假设评分数据"""
    import re
    
    scores = {}
    
    # 定义评分模式的正则表达式
    patterns = [
        # 匹配 "评分：XX分"
        (r'需求假设.*?评分[：:]?\s*(\d+(?:\.\d+)?)', 'demand'),
        (r'市场假设.*?评分[：:]?\s*(\d+(?:\.\d+)?)', 'market'), 
        (r'商业假设.*?评分[：:]?\s*(\d+(?:\.\d+)?)', 'business'),
        (r'执行假设.*?评分[：:]?\s*(\d+(?:\.\d+)?)', 'execution'),
        
        # 匹配 "XX/10" 格式（10分制）
        (r'需求假设[：:]?\s*(\d+(?:\.\d+)?)/10', 'demand'),
        (r'市场假设[：:]?\s*(\d+(?:\.\d+)?)/10', 'market'),
        (r'商业假设[：:]?\s*(\d+(?:\.\d+)?)/10', 'business'),
        (r'执行假设[：:]?\s*(\d+(?:\.\d+)?)/10', 'execution'),
        
        # 匹配 "XX/100" 格式（百分制）
        (r'需求假设.*?(\d+(?:\.\d+)?)/100', 'demand'),
        (r'市场假设.*?(\d+(?:\.\d+)?)/100', 'market'),
        (r'商业假设.*?(\d+(?:\.\d+)?)/100', 'business'),
        (r'执行假设.*?(\d+(?:\.\d+)?)/100', 'execution'),
        
        # 匹配HTML标签中的评分
        (r'需求假设.*?<.*?>(\d+(?:\.\d+)?)', 'demand'),
        (r'市场假设.*?<.*?>(\d+(?:\.\d+)?)', 'market'),
        (r'商业假设.*?<.*?>(\d+(?:\.\d+)?)', 'business'),
        (r'执行假设.*?<.*?>(\d+(?:\.\d+)?)', 'execution'),
        
        # 英文模式
        (r'Problem-Solution.*?(\d+(?:\.\d+)?)', 'demand'),
        (r'Product-Market.*?(\d+(?:\.\d+)?)', 'market'),
        (r'Business Model.*?(\d+(?:\.\d+)?)', 'business'),
        (r'Execution.*?(\d+(?:\.\d+)?)', 'execution'),
    ]
    
    for pattern, key in patterns:
        if key not in scores:  # 只取第一个匹配的值
            match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
            if match:
                try:
                    score = float(match.group(1))
                    # 如果分数大于10，假设是百分制，转换为10分制
                    if score > 10:
                        score = score / 10
                    scores[key] = round(score, 1)
                except (ValueError, IndexError):
                    continue
    
    # 如果提取到了评分数据，返回结构化数据
    if scores:
        return {
            'scores': scores,
            'radar_data': [
                scores.get('demand', 5.0),
                scores.get('market', 5.0), 
                scores.get('business', 5.0),
                scores.get('execution', 5.0)
            ],
            'bar_data': [
                scores.get('demand', 5.0),
                scores.get('market', 5.0),
                scores.get('business', 5.0), 
                scores.get('execution', 5.0)
            ]
        }
    
    return None


def update_chart_data_in_html(html_content: str, chart_data: dict) -> str:
    """更新HTML内容中的图表数据"""
    if not chart_data:
        return html_content
    
    radar_data = chart_data.get('radar_data', [7.5, 6.8, 8.2, 7.0])
    bar_data = chart_data.get('bar_data', [7.5, 6.8, 8.2, 7.0])
    
    # 更新雷达图数据（精确匹配）
    html_content = re.sub(
        r'value:\s*\[[\d\.\s,]+\],\s*//\s*示例评分',
        f'value: {radar_data}, // 实际评分',
        html_content
    )
    
    # 更新柱状图数据（精确匹配）
    html_content = re.sub(
        r'data:\s*\[[\d\.\s,]+\],\s*//\s*示例评分',
        f'data: {bar_data}, // 实际评分',
        html_content
    )
    
    # 备用模式：直接替换包含示例数据的行
    html_content = html_content.replace(
        'value: [7.5, 6.8, 8.2, 7.0], // 示例评分',
        f'value: {radar_data}, // 实际评分'
    )
    
    html_content = html_content.replace(
        'data: [7.5, 6.8, 8.2, 7.0], // 示例评分',
        f'data: {bar_data}, // 实际评分'
    )
    
    return html_content 