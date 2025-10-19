 #!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成器
生成HTML、Markdown等格式的报告
"""
import os
import asyncio
import re
from datetime import datetime
from typing import Dict, Any, AsyncGenerator, Optional, List

import logging
logger = logging.getLogger(__name__)

# 导入工具函数
from ..util.html_utils import (
    clean_html_content, 
    ensure_html_structure, 
    update_html_timestamp,
    remove_loading_indicator,
    extract_scoring_data,
    update_chart_data_in_html
)

# 导入提示词
from .prompt import build_html_report_prompt, build_markdown_report_prompt

# 导入LLM服务
try:
    from com.jd.genie.agent.llm.LLMService import llm_service
except ImportError:
    logger.warning("无法导入JDAgent的LLM服务，将使用备用服务")
    llm_service = None


# 调试目录
DEBUG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug")
os.makedirs(DEBUG_DIR, exist_ok=True)


def save_html_for_debug(content: str, prefix: str = "report") -> str:
    """将HTML内容保存到文件中，用于调试"""
    try:
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{timestamp}.html"
        filepath = os.path.join(DEBUG_DIR, filename)
        
        # 写入文件
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        logger.info(f"已保存HTML内容到文件: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"保存HTML内容到文件失败: {e}")
        return ""


# 会话级生成锁，防止重复并发生成
GENERATING_SESSIONS: set[str] = set()


async def generate_html_report(
    conversation_content: str,
    session_id: Optional[str] = None,
    report_format: str = "html"
) -> AsyncGenerator[Dict[str, Any], None]:
    """生成HTML格式的报告"""
    try:
        # 简单的去重并发保护
        if session_id:
            if session_id in GENERATING_SESSIONS:
                yield {
                    "type": "warning",
                    "message": "report_generation_in_progress",
                    "session_id": session_id
                }
                return
            GENERATING_SESSIONS.add(session_id)
        if not llm_service:
            yield {
                "type": "error",
                "message": "LLM服务未初始化，无法生成报告",
                "session_id": session_id
            }
            return
        
        # 保存对话历史到文件，用于调试
        save_html_for_debug(conversation_content, "conversation_content")
        
        # 发送报告开始事件
        yield {
            "type": "report_start",
            "session_id": session_id,
            "format": report_format
        }
        
        # 生成报告任务描述
        report_task = f"""⚠️ 重要提醒：你现在正在生成HTML格式的专业评分报告，不是日常对话！

任务说明：
基于以下创业项目对话历史，生成一份专业的HTML格式评分报告。

对话历史：
{conversation_content}

🚫 严格禁止：
- 不要使用任何Markdown语法（#、##、**、-、```等）
- 不要输出Markdown代码块标记（```html和```）
- 不要使用文本格式，必须是纯HTML

✅ 必须输出：
- HTML内容片段（不需要完整的DOCTYPE和html标签）
- 使用HTML标签构建所有内容
- 不要包含报告标题头部（已在基础模板中提供）
- 不要包含图表容器（雷达图和柱状图容器已在基础模板中提供）
- 包含以下报告内容：
  1. 项目概述和核心信息提取
  2. 四层假设详细分析（需求假设、市场假设、商业假设、执行假设）
  3. 每层假设的评分和评分依据（使用实际分析的分数，不是示例数据）
  4. 项目整体评级和综合分析
  5. 具体改进建议和行动计划
  6. 风险评估和应对策略

📊 图表要求：
- 必须包含雷达图展示四层假设评分（使用实际评分数据）
- 必须包含柱状图展示各项评分详情（使用实际评分数据）
- ECharts库已引入，直接使用即可
- 图表数据必须基于你的实际分析结果，不能使用示例数据

🎨 样式要求：
- 使用Bootstrap类名美化界面
- 使用专业的颜色方案和布局
- 确保响应式设计
- 内容结构清晰，逻辑严密

输出格式示例：
<!-- 项目概述 -->
<div class="card mb-4">
  <div class="card-header">
    <h2>项目概述</h2>
  </div>
  <div class="card-body">
    <p>项目基本信息和概述...</p>
    <!-- 评分概览 -->
    <div class="row mt-3">
      <div class="col-md-3 text-center">
        <div class="score-badge score-low">需求假设：X.X/10</div>
      </div>
      <!-- 其他评分... -->
    </div>
  </div>
</div>

<!-- 四层假设详细分析 -->
<div class="card mb-4">
  <div class="card-header">
    <h2>四层假设详细分析</h2>
  </div>
  <div class="card-body">
    <!-- 具体分析内容 -->
  </div>
</div>"""
        
        # 使用报告生成提示词
        accumulated_content = ""
        
        # 使用适当的流式输出缓冲
        token_count = 0
        buffer = ""
        max_buffer_size = 50  # 增加缓冲区大小，避免过度分块破坏HTML结构
        
        try:
            # 预先发送HTML基础结构，确保前端有稳定的渲染基础
            base_html = """
            <!DOCTYPE html>
            <html lang="zh-CN">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>创业项目评分报告</title>
                <!-- 引入Bootstrap CSS -->
                <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
                <!-- 引入本地ECharts库 -->
                <script src="/js/echarts.min.js"></script>
                <style>
                    .report-container {
                        font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                        line-height: 1.6;
                        color: #333;
                        max-width: 100%;
                        margin: 0 auto;
                        padding: 0;
                    }
                    .report-section {
                        margin-bottom: 2rem;
                        min-height: 100px;
                    }
                    .report-header {
                        background: linear-gradient(135deg, #3b82f6, #1e40af);
                        color: white;
                        padding: 2rem;
                        border-radius: 0.5rem;
                        margin-bottom: 2rem;
                        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    }
                    .chart-container {
                        height: 400px;
                        width: 100%;
                        margin: 1.5rem 0;
                        background-color: #f9fafb;
                        border-radius: 0.5rem;
                        padding: 1rem;
                        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.05);
                    }
                    table {
                        width: 100%;
                        border-collapse: collapse;
                        margin: 1.5rem 0;
                    }
                    th, td {
                        padding: 0.75rem;
                        border: 1px solid #e5e7eb;
                    }
                    th {
                        background-color: #f3f4f6;
                    }
                    .score-badge {
                        display: inline-block;
                        padding: 0.25rem 0.75rem;
                        border-radius: 9999px;
                        font-weight: 600;
                        text-align: center;
                        min-width: 3rem;
                    }
                    .score-high {
                        background-color: #d1fae5;
                        color: #065f46;
                    }
                    .score-medium {
                        background-color: #fef3c7;
                        color: #92400e;
                    }
                    .score-low {
                        background-color: #fee2e2;
                        color: #b91c1c;
                    }
                </style>
            </head>
            <body>
                <div class="container report-container">
                    <div class="report-header">
                        <h1>创业项目评分报告</h1>
                        <p>生成时间：正在分析中...</p>
                    </div>
                    <div class="report-content">
                        <!-- 图表占位区域 -->
                        <div class="row mb-4">
                            <div class="col-md-6">
                                <div class="card">
                                    <div class="card-header">
                                        <h3>四层假设评分雷达图</h3>
                                    </div>
                                    <div class="card-body">
                                        <div id="radar-chart" class="chart-container"></div>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="card">
                                    <div class="card-header">
                                        <h3>各维度评分详情</h3>
                                    </div>
                                    <div class="card-body">
                                        <div id="bar-chart" class="chart-container"></div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <!-- 报告内容占位符 -->
                        <div id="report-content-placeholder">
                            <div class="loading-indicator">正在生成报告内容，请稍候...</div>
                        </div>
                    </div>
                </div>
                
                <!-- 基础图表初始化脚本 -->
                <script>
                    // 确保ECharts已加载（带本地脚本动态注入）
                    function ensureEChartsLoaded(callback, attempts) {
                        attempts = attempts || 0;
                        if (typeof echarts !== 'undefined') {
                            try { callback(); } catch (e) { console.error(e); }
                            return;
                        }
                        // 动态注入本地脚本（只注入一次）
                        if (!document.querySelector('script[data-echarts]')) {
                            var s = document.createElement('script');
                            s.src = '/js/echarts.min.js';
                            s.setAttribute('data-echarts','1');
                            s.onload = function(){ try { callback(); } catch(e){ console.error(e);} };
                            document.head.appendChild(s);
                        }
                        if (attempts < 100) {
                            setTimeout(function(){ ensureEChartsLoaded(callback, attempts+1); }, 100);
                        }
                    }
                    
                    // 初始化示例图表
                    function initializeCharts() {
                        console.log('初始化图表...');
                        try {
                            // 初始化雷达图
                            if (document.getElementById('radar-chart')) {
                                var radarChart = echarts.init(document.getElementById('radar-chart'));
                                var radarOption = {
                                    title: {
                                        text: '四层假设评分雷达图',
                                        textStyle: {
                                            fontSize: 16
                                        }
                                    },
                                    tooltip: {},
                                    legend: {
                                        data: ['评分']
                                    },
                                    radar: {
                                        indicator: [
                                            { name: '需求假设', max: 10 },
                                            { name: '市场假设', max: 10 },
                                            { name: '商业假设', max: 10 },
                                            { name: '执行假设', max: 10 }
                                        ]
                                    },
                                    series: [{
                                        name: '评分详情',
                                        type: 'radar',
                                        data: [
                                            {
                                                value: [7.5, 6.8, 8.2, 7.0], // 示例评分
                                                name: '评分',
                                                areaStyle: {
                                                    color: 'rgba(59, 130, 246, 0.3)'
                                                },
                                                lineStyle: {
                                                    color: 'rgba(59, 130, 246, 0.8)'
                                                }
                                            }
                                        ]
                                    }]
                                };
                                radarChart.setOption(radarOption);
                                console.log('雷达图初始化成功');
                            }
                            
                            // 初始化柱状图
                            if (document.getElementById('bar-chart')) {
                                var barChart = echarts.init(document.getElementById('bar-chart'));
                                var barOption = {
                                    title: {
                                        text: '各维度评分详情',
                                        textStyle: {
                                            fontSize: 16
                                        }
                                    },
                                    tooltip: {},
                                    legend: {
                                        data: ['评分']
                                    },
                                    xAxis: {
                                        data: ['需求假设', '市场假设', '商业假设', '执行假设']
                                    },
                                    yAxis: {
                                        max: 10
                                    },
                                    series: [{
                                        name: '评分',
                                        type: 'bar',
                                        data: [7.5, 6.8, 8.2, 7.0], // 示例评分
                                        itemStyle: {
                                            color: function(params) {
                                                // 根据分数设置不同的颜色
                                                var value = params.value;
                                                if (value >= 8) return '#10b981'; // 高分绿色
                                                if (value >= 6) return '#f59e0b'; // 中分黄色
                                                return '#ef4444'; // 低分红色
                                            }
                                        },
                                        label: {
                                            show: true,
                                            position: 'top',
                                            formatter: '{c}'
                                        }
                                    }]
                                };
                                barChart.setOption(barOption);
                                console.log('柱状图初始化成功');
                            }
                            
                            // 处理窗口大小变化
                            window.addEventListener('resize', function() {
                                if (radarChart) radarChart.resize();
                                if (barChart) barChart.resize();
                            });
                        } catch (e) {
                            console.error('图表初始化失败:', e);
                        }
                    }
                    
                    // 等待页面加载完成
                    document.addEventListener('DOMContentLoaded', function() {
                        ensureEChartsLoaded(initializeCharts);
                    });
                    
                    // 备用初始化 - 如果DOMContentLoaded已经触发
                    if (document.readyState === 'complete' || document.readyState === 'interactive') {
                        setTimeout(function() {
                            ensureEChartsLoaded(initializeCharts);
                        }, 1000);
                    }
                </script>
            </body>
            </html>
            """
            
            # 保存基础HTML结构到文件，用于调试
            save_html_for_debug(base_html, "base_template")
            
            # 发送基础HTML结构
            yield {
                "type": "report_stream",
                "content": base_html,
                "session_id": session_id,
                "format": report_format
            }
            
            # 记录基础结构
            accumulated_content = base_html
            
            # 延迟一下，让前端有时间渲染基础结构
            await asyncio.sleep(0.2)
            
            # 记录每个chunk，用于调试
            chunk_log = []
            
            async for chunk in llm_service.generate_response_stream(
                prompt=report_task,
                system_prompt=build_html_report_prompt(),
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.1,  # 报告生成需要更稳定
                max_tokens=4000,  # 报告需要更多内容
            ):
                if not chunk:
                    continue
                    
                # 处理HTML内容，清理可能的Markdown代码块标记
                chunk = clean_html_content(chunk)
                buffer += chunk
                token_count += 1
                
                # 记录chunk，用于调试
                chunk_log.append(chunk)
                
                # 当缓冲区达到一定大小时发送
                if token_count >= max_buffer_size:
                    try:
                        yield {
                            "type": "report_stream",
                            "content": buffer,
                            "session_id": session_id,
                            "format": report_format
                        }
                        accumulated_content += buffer
                        buffer = ""
                        token_count = 0
                    except Exception as e:
                        logger.error(f"流式输出错误: {e}")
                        # 继续执行，不中断整个流程
                
                # 添加小延迟以确保流畅的流式体验
                await asyncio.sleep(0.01)
            
            # 保存chunk日志，用于调试
            save_html_for_debug("\n".join(chunk_log), "chunks_log")
            
            # 发送剩余的缓冲区内容
            if buffer:
                try:
                    yield {
                        "type": "report_stream",
                        "content": buffer,
                        "session_id": session_id,
                        "format": report_format
                    }
                    accumulated_content += buffer
                except Exception as e:
                    logger.error(f"发送剩余缓冲区内容错误: {e}")
            
            # 处理最终内容
            # 分离基础模板和LLM生成的内容
            llm_generated_content = accumulated_content.replace(base_html, "").strip()
            llm_generated_content = clean_html_content(llm_generated_content)
            
            # 如果LLM生成的内容是完整的HTML文档，提取body内容
            if llm_generated_content.strip().startswith("<!DOCTYPE") or llm_generated_content.strip().startswith("<html"):
                # 提取body标签内的内容
                body_match = re.search(r'<body[^>]*>(.*?)</body>', llm_generated_content, re.DOTALL | re.IGNORECASE)
                if body_match:
                    llm_generated_content = body_match.group(1).strip()
                    logger.info("提取了LLM生成的完整HTML文档中的body内容")
            
            # 移除重复的报告头部（如果LLM生成了的话）
            llm_generated_content = re.sub(
                r'<div[^>]*class[^>]*report-header[^>]*>.*?</div>', 
                '', 
                llm_generated_content, 
                flags=re.DOTALL | re.IGNORECASE
            )
            
            # 移除重复的图表容器（如果LLM生成了的话）
            llm_generated_content = re.sub(
                r'<div[^>]*id[^>]*radar-chart[^>]*>.*?</div>', 
                '', 
                llm_generated_content, 
                flags=re.DOTALL | re.IGNORECASE
            )
            llm_generated_content = re.sub(
                r'<div[^>]*id[^>]*bar-chart[^>]*>.*?</div>', 
                '', 
                llm_generated_content, 
                flags=re.DOTALL | re.IGNORECASE
            )
            
            # 将LLM生成的内容插入到基础模板的占位符位置
            final_content = base_html.replace(
                '<div id="report-content-placeholder">\n                            <div class="loading-indicator">正在生成报告内容，请稍候...</div>\n                        </div>',
                llm_generated_content
            )
            
            # 如果LLM仍输出Markdown，进行简易降级转换
            try:
                from ..util.html_utils import extract_scoring_data, update_chart_data_in_html, markdown_to_html_simple
            except Exception:
                # 已在顶部导入，忽略
                pass
            if '<' not in llm_generated_content[:200] or re.search(r'^(#|\*\*|\-\s)', llm_generated_content, re.MULTILINE):
                try:
                    converted = markdown_to_html_simple(llm_generated_content)
                    final_content = base_html.replace(
                        '<div id="report-content-placeholder">\n                            <div class="loading-indicator">正在生成报告内容，请稍候...</div>\n                        </div>',
                        converted
                    )
                except Exception as _merr:
                    logger.warning(f"Markdown转换失败: {_merr}")

            # 提取评分数据并更新图表
            try:
                chart_data = extract_scoring_data(llm_generated_content)
                if chart_data:
                    logger.info(f"提取到评分数据: {chart_data['scores']}")
                    final_content = update_chart_data_in_html(final_content, chart_data)
                    
                    # 保存提取的评分数据到调试文件
                    save_html_for_debug(str(chart_data), "extracted_scores")
                else:
                    logger.warning("未能从LLM生成的内容中提取到评分数据，将使用默认图表数据")
            except Exception as e:
                logger.error(f"提取或更新图表数据时出错: {e}")
            
            # 更新生成时间
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            final_content = update_html_timestamp(final_content, current_time)
            
            # 保存最终HTML内容到文件，用于调试
            save_html_for_debug(final_content, "final_report")
            
            # 发送报告完成事件
            yield {
                "type": "report_complete",
                "final_content": final_content,
                "session_id": session_id,
                "format": report_format,
                "generated_at": datetime.now().isoformat()
            }
            
        except asyncio.CancelledError:
            logger.warning(f"[{session_id}] 报告生成被取消")
            yield {
                "type": "error",
                "message": "报告生成被取消",
                "session_id": session_id,
            }
        except Exception as stream_error:
            logger.error(f"[{session_id}] 报告生成流式处理错误: {stream_error}")
            yield {
                "type": "error",
                "message": f"流式处理错误: {str(stream_error)}",
                "session_id": session_id,
            }

    except Exception as e:
        logger.error(f"[{session_id}] LLM报告生成失败: {e}")
        yield {
            "type": "error",
            "message": f"LLM报告生成失败: {str(e)}",
            "session_id": session_id,
        }
    finally:
        if session_id and session_id in GENERATING_SESSIONS:
            GENERATING_SESSIONS.discard(session_id)


async def generate_markdown_report(
    conversation_content: str,
    session_id: Optional[str] = None
) -> AsyncGenerator[Dict[str, Any], None]:
    """生成Markdown格式的报告"""
    try:
        if not llm_service:
            yield {
                "type": "error",
                "message": "LLM服务未初始化，无法生成报告",
                "session_id": session_id
            }
            return
        
        # 发送报告开始事件
        yield {
            "type": "report_start",
            "session_id": session_id,
            "format": "markdown"
        }
        
        # 生成报告任务描述
        report_task = f"""基于以下创业项目对话历史，生成一份专业的创业项目评分报告：

对话历史：
{conversation_content}

请生成一份包含以下内容的评分报告：
1. 项目概述和核心信息提取
2. 四层假设详细分析（需求假设、市场假设、商业假设、执行假设）
3. 每层假设的评分和评分依据
4. 项目整体评级和综合分析
5. 具体改进建议和行动计划
6. 风险评估和应对策略

报告要求：
- 使用Markdown格式
- 使用表格展示评分结果
- 使用列表和分级标题组织内容
- 内容结构清晰，逻辑严密
- 提供具体可操作的建议"""
        
        # 使用报告生成提示词
        accumulated_content = ""
        
        # 使用更细粒度的流式输出
        token_count = 0
        buffer = ""
        max_buffer_size = 10
        
        try:
            async for chunk in llm_service.generate_response_stream(
                prompt=report_task,
                system_prompt=build_markdown_report_prompt(),
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.1,
                max_tokens=4000,
            ):
                if not chunk:
                    continue
                    
                buffer += chunk
                token_count += 1
                accumulated_content += chunk
                
                # 当缓冲区达到一定大小时发送
                if token_count >= max_buffer_size:
                    yield {
                        "type": "report_stream",
                        "content": buffer,
                        "session_id": session_id,
                        "format": "markdown"
                    }
                    buffer = ""
                    token_count = 0
                
                await asyncio.sleep(0.01)
            
            # 发送剩余的缓冲区内容
            if buffer:
                yield {
                    "type": "report_stream",
                    "content": buffer,
                    "session_id": session_id,
                    "format": "markdown"
                }
            
            # 发送报告完成事件
            yield {
                "type": "report_complete",
                "final_content": accumulated_content,
                "session_id": session_id,
                "format": "markdown",
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"[{session_id}] Markdown报告生成失败: {e}")
            yield {
                "type": "error",
                "message": f"Markdown报告生成失败: {str(e)}",
                "session_id": session_id,
            }
            
    except Exception as e:
        logger.error(f"[{session_id}] 报告生成失败: {e}")
        yield {
            "type": "error",
            "message": f"报告生成失败: {str(e)}",
            "session_id": session_id,
        }