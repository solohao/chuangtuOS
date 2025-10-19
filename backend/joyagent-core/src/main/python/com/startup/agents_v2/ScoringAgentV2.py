#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版评分智能体 V2 - 模块化版本
使用新的模块化组件进行报告生成
"""
from __future__ import annotations

import asyncio
import uuid
import sys
import os
from typing import AsyncGenerator, Dict, Any, Optional
from datetime import datetime
import logging
logger = logging.getLogger(__name__)

# 基础服务导入
from com.jd.genie.agent.llm.LLMService import llm_service
from com.jd.genie.service.ChatSessionService import chat_session_service

# 上下文管理器导入
# 注意：避免循环导入
try:
    from com.startup.agents.context.ConversationContextManager import conversation_context_manager
except ImportError as e:
    logger.warning(f"无法导入ConversationContextManager: {e}")
    conversation_context_manager = None

# 导入模块化工具
# 确保Python路径包含模块路径
try:
    # 导入结构化报告生成工具（优先）
    from com.startup.tools.report.structured_report_generator import generate_structured_report
    logger.info("成功导入结构化报告生成工具")
    STRUCTURED_TOOLS_AVAILABLE = True
except ImportError as e:
    logger.warning(f"无法导入结构化报告生成工具: {e}")
    generate_structured_report = None
    STRUCTURED_TOOLS_AVAILABLE = False

try:
    # 导入HTML工具作为备用
    from com.startup.tools.report import generate_html_report
    from com.startup.tools.util.html_utils import clean_html_content
    logger.info("成功导入HTML报告生成工具")
    HTML_TOOLS_AVAILABLE = True
except ImportError as e:
    logger.warning(f"无法导入HTML报告生成工具: {e}")
    generate_html_report = None
    clean_html_content = None
    HTML_TOOLS_AVAILABLE = False


class ScoringAgentV2:
    """简化版评分智能体 V2 - 模块化版本"""

    def __init__(self) -> None:
        """初始化评分智能体"""
        self.name = "评分智能体V2"
        self.system_prompt = self._build_system_prompt()
        logger.info(f"初始化{self.name}")

    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        return """你是一位专业的创业项目评估专家，专门对创业项目进行四层假设分析和评分。

你的核心任务：
1. 基于对话历史，分析项目的四层假设状态
2. 为每层假设提供具体评分（0-100分）
3. 指出每层假设的改进方向和具体建议

四层假设评估框架：

1. 需求假设（Problem-Solution Fit）
   - 评估标准：问题真实性、痛点强度、解决方案匹配度
   - 关键指标：目标用户明确度、需求验证程度、解决方案有效性

2. 市场假设（Product-Market Fit）
   - 评估标准：市场规模、竞争态势、差异化优势
   - 关键指标：市场容量、用户获取成本、产品竞争力

3. 商业假设（Business Model Fit）
   - 评估标准：盈利模式、成本结构、收入来源
   - 关键指标：单位经济效益、现金流预测、商业模式可持续性

4. 执行假设（Execution Fit）
   - 评估标准：团队能力、资源配置、执行计划
   - 关键指标：团队完整性、资金充足度、里程碑设定

输出格式要求（日常对话）：
- 使用Markdown格式进行结构化输出
- 为每层假设提供评分（0-100分）
- 说明评分依据和关键问题
- 提供具体的改进建议
- 给出整体项目评级（A/B/C/D级）
- 使用标题（#、##）、列表（-）、加粗（**）等Markdown语法组织内容

分析原则：
- 基于客观事实进行评估
- 指出具体的不足和风险点
- 提供可操作的改进建议
- 保持专业和建设性的语调

注意：这是日常对话模式，使用Markdown格式。报告生成时会使用专门的HTML格式。"""

    async def chat_stream(
        self,
        user_input: str,
        session_id: str,
        project_type: str = "startup_scoring"
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """流式对话接口"""
        try:
            if conversation_context_manager is None:
                yield {
                    "type": "error",
                    "message": "上下文管理器未初始化",
                    "agent": self.name,
                    "session_id": session_id,
                }
                return
                
            # 获取或创建会话
            session = conversation_context_manager.get_session(session_id)
            if not session:
                session = conversation_context_manager.create_session(
                    session_id, user_input, user_input
                )

            # 添加用户消息到会话历史
            conversation_context_manager.add_conversation_entry(
                session_id, "user", user_input, self.name
            )

            # 构建对话上下文
            conversation_context = self._build_conversation_context(session_id)

            # 生成流式响应
            accumulated_content = ""
            async for chunk in llm_service.generate_response_stream(
                prompt=f"用户说：{user_input}",
                system_prompt=self.system_prompt + f"\n\n对话历史：\n{conversation_context}",
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.3,  # 评分需要更稳定，降低温度
                max_tokens=2000,  # 评分分析需要更多内容
            ):
                if not chunk:
                    continue
                    
                accumulated_content += chunk
                
                yield {
                    "type": "stream",
                    "content": chunk,
                    "accumulated_content": accumulated_content,
                    "state": "scoring",
                }
                
                await asyncio.sleep(0.01)

            # 发送完成事件
            yield {
                "type": "stream_complete",
                "final_content": accumulated_content,
                "state": "scoring",
            }

            # 保存AI回复到会话历史
            if accumulated_content:
                conversation_context_manager.add_conversation_entry(
                    session_id, "assistant", accumulated_content, self.name
                )

                # 会话已经通过conversation_context_manager保存，无需额外保存
                logger.debug(f"[{session_id}] 消息已保存到会话管理器")

        except Exception as e:
            logger.error(f"[{session_id}] 评分智能体对话失败: {e}")
            yield {
                "type": "error",
                "message": f"对话失败: {str(e)}",
                "agent": self.name,
                "session_id": session_id,
            }

    async def generate_scoring_report(
        self,
        session_id: str,
        report_format: str = "html"
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """生成评分报告 - 使用模块化组件"""
        try:
            # 检查会话是否存在
            session_info = self.get_session_info(session_id)
            if not session_info.get("exists", False):
                logger.warning(f"[{session_id}] 会话不存在，无法生成报告")
                yield {
                    "type": "error",
                    "message": "会话不存在，无法生成报告",
                    "session_id": session_id
                }
                return

            # 检查是否有足够的对话内容
            readiness = self.check_conversation_readiness(session_id)
            if not readiness.get("ready", False):
                logger.warning(f"[{session_id}] 对话内容不足，无法生成报告: {readiness.get('reason')}")
                yield {
                    "type": "error",
                    "message": readiness.get("reason", "对话内容不足，无法生成报告"),
                    "session_id": session_id
                }
                return

            # 获取对话历史
            conversation_content = self._build_full_conversation_context(session_id)
            
            # 优先使用结构化报告生成器
            if STRUCTURED_TOOLS_AVAILABLE and generate_structured_report:
                logger.info(f"[{session_id}] 使用结构化报告生成器")
                try:
                    async for event in generate_structured_report(
                        conversation_content=conversation_content,
                        session_id=session_id
                    ):
                        yield event
                    return
                except Exception as e:
                    logger.error(f"[{session_id}] 结构化报告生成器失败: {e}")
                    # 继续使用备用方案
            
            # 备用方案：HTML报告生成器
            if HTML_TOOLS_AVAILABLE and generate_html_report:
                logger.info(f"[{session_id}] 使用HTML报告生成器作为备用")
                try:
                    async for event in generate_html_report(
                        conversation_content=conversation_content,
                        session_id=session_id,
                        report_format=report_format
                    ):
                        yield event
                    return
                except Exception as e:
                    logger.error(f"[{session_id}] HTML报告生成器失败: {e}")
            
            # 最后备用方案：简单错误提示
            logger.warning(f"[{session_id}] 没有可用的报告生成器")
            yield {
                "type": "error",
                "message": "报告生成器不可用，请检查系统配置",
                "session_id": session_id
            }
                    
        except Exception as e:
            logger.error(f"[{session_id}] 生成评分报告失败: {e}")
            yield {
                "type": "error",
                "message": f"生成评分报告失败: {str(e)}",
                "session_id": session_id
            }

    def _build_conversation_context(self, session_id: str) -> str:
        """构建对话上下文"""
        try:
            if conversation_context_manager is None:
                return ""
                
            session = conversation_context_manager.get_session(session_id)
            if not session:
                return ""

            history = session.get("conversation_history", [])
            context_parts = []

            for entry in history[-10:]:  # 只取最近10条对话
                role = entry.get("role", "unknown")
                content = entry.get("content", "")
                if role == "user":
                    context_parts.append(f"用户: {content}")
                elif role == "assistant":
                    context_parts.append(f"评分智能体: {content}")

            return "\n".join(context_parts)
        except Exception as e:
            logger.error(f"构建对话上下文失败: {e}")
            return ""

    def _build_full_conversation_context(self, session_id: str) -> str:
        """构建完整对话上下文（用于报告生成）"""
        try:
            if conversation_context_manager is None:
                return ""
                
            session = conversation_context_manager.get_session(session_id)
            if not session:
                return ""

            history = session.get("conversation_history", [])
            context_parts = []
            
            for entry in history:
                role = entry.get("role", "unknown")
                content = entry.get("content", "")
                timestamp = entry.get("timestamp", "")
                
                if role == "user":
                    context_parts.append(f"【用户 {timestamp}】: {content}")
                elif role == "assistant":
                    context_parts.append(f"【评分智能体 {timestamp}】: {content}")
            
            return "\n\n".join(context_parts)
        except Exception as e:
            logger.error(f"构建完整对话上下文失败: {e}")
            return ""

    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """获取会话信息"""
        try:
            if conversation_context_manager is None:
                return {"exists": False, "message": "上下文管理器未初始化"}
                
            session = conversation_context_manager.get_session(session_id)
            if not session:
                return {"exists": False, "message": "会话不存在"}

            history = session.get("conversation_history", [])
            return {
                "exists": True,
                "session_id": session_id,
                "message": "会话存在",
                "history_length": len(history),
                "last_updated": session.get("last_updated", "")
            }
        except Exception as e:
            logger.error(f"获取会话信息失败: {e}")
            return {"exists": False, "message": f"获取会话信息失败: {str(e)}"}
    
    def check_conversation_readiness(self, session_id: str) -> Dict[str, Any]:
        """检查是否有足够的对话内容来生成报告"""
        try:
            if conversation_context_manager is None:
                return {
                    "ready": False,
                    "reason": "context_manager_not_available",
                    "message": "上下文管理器未初始化"
                }
                
            session = conversation_context_manager.get_session(session_id)
            if not session:
                return {
                    "ready": False,
                    "reason": "no_session",
                    "message": "未找到会话信息"
                }

            history = session.get("conversation_history", [])
            user_messages = [msg for msg in history if msg.get("role") == "user"]
            assistant_messages = [msg for msg in history if msg.get("role") == "assistant"]

            if len(user_messages) == 0:
                return {
                    "ready": False,
                    "reason": "no_user_input",
                    "message": "请先描述您的创业项目"
                }

            if len(assistant_messages) == 0:
                return {
                    "ready": False,
                    "reason": "no_assistant_response",
                    "message": "请先与评分智能体进行对话"
                }

            # 检查对话内容长度
            total_content_length = sum(len(msg.get("content", "")) for msg in history)
            if total_content_length < 50:
                return {
                    "ready": False,
                    "reason": "insufficient_content",
                    "message": "对话内容太少，请提供更多项目信息"
                }

            return {
                "ready": True,
                "reason": "sufficient_content",
                "message": "对话内容充足，可以生成报告",
                "user_messages": len(user_messages),
                "assistant_messages": len(assistant_messages),
                "total_length": total_content_length
            }

        except Exception as e:
            logger.error(f"检查对话准备状态失败: {e}")
            return {
                "ready": False,
                "reason": "check_error",
                "message": f"检查失败: {str(e)}"
            } 