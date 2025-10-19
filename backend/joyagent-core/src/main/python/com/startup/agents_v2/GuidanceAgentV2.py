#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版创业引导智能体 V2
"""
from __future__ import annotations

import asyncio
from typing import AsyncGenerator, Dict, Any, Optional
from datetime import datetime
import logging
logger = logging.getLogger(__name__)

from com.jd.genie.agent.llm.LLMService import llm_service
from com.startup.agents.context.ConversationContextManager import conversation_context_manager
from com.jd.genie.service.ChatSessionService import chat_session_service

# 导入建议生成工具
try:
    from com.startup.tools.suggestions.suggestions_generator import generate_structured_suggestions
    logger.info("成功导入改进建议生成工具")
    SUGGESTIONS_TOOLS_AVAILABLE = True
except ImportError as e:
    logger.warning(f"无法导入改进建议生成工具: {e}")
    generate_structured_suggestions = None
    SUGGESTIONS_TOOLS_AVAILABLE = False


class GuidanceAgentV2:
    """简化版创业引导智能体 V2"""

    def __init__(self) -> None:
        self.name = "创业引导智能体V2"
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        return """你是一位经验丰富的创业引导教练，专门帮助创业者梳理想法、形成假设、验证市场并制定执行计划。

你的工作方式：
1. 根据对话历史，自动识别用户当前处于哪个创业阶段
2. 用温和、具体、循序渐进的方式提供指导
3. 基于用户的具体情况给出针对性建议

创业指导的四个核心阶段：
- 信息收集阶段：了解项目基本信息
- 假设形成阶段：帮助用户形成核心假设
- 验证指导阶段：提供验证方法和建议
- 执行规划阶段：制定具体行动计划

对话原则：
- 用自然的句式，一次只聚焦一个重点
- 多用具体例子来解释概念
- 鼓励用户思考，保持积极乐观的语调
- 不要强制按顺序进行，让对话自然流动"""

    async def chat_stream(
        self,
        user_input: str,
        session_id: str,
        project_type: str = "startup_guidance"
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """流式对话接口"""
        try:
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

            # V2版本：跳过开始分析的状态消息

            # 构建对话上下文
            conversation_context = self._build_conversation_context(session_id)

            # 生成流式响应
            accumulated_content = ""
            async for chunk in llm_service.generate_response_stream(
                prompt=f"用户说：{user_input}",
                system_prompt=self.system_prompt + f"\n\n对话历史：\n{conversation_context}",
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.7,
                max_tokens=1500,
            ):
                if not chunk:
                    continue
                    
                accumulated_content += chunk
                
                yield {
                    "type": "stream",
                    "content": chunk,
                    "accumulated_content": accumulated_content,
                    "state": "guidance",
                }
                
                await asyncio.sleep(0.01)

            # 发送完成事件
            yield {
                "type": "stream_complete",
                "final_content": accumulated_content,
                "state": "guidance",
            }

            # 保存AI回复到会话历史
            if accumulated_content:
                conversation_context_manager.add_conversation_entry(
                    session_id, "assistant", accumulated_content, self.name
                )

            # V2版本：跳过会话完成事件，让对话更自然

            # 持久化会话
            await self._persist_session(session_id)

        except Exception as e:
            logger.error(f"对话流处理失败: {e}")
            yield {
                "type": "error",
                "message": f"处理过程中发生错误: {str(e)}",
                "agent": self.name,
                "session_id": session_id,
            }

    def _build_conversation_context(self, session_id: str) -> str:
        """构建对话上下文"""
        try:
            session = conversation_context_manager.get_session(session_id)
            if not session:
                return "这是对话的开始。"

            history = session.get("conversation_history", [])
            if not history:
                return "这是对话的开始。"

            # 构建对话历史文本
            context_lines = []
            for entry in history[-10:]:  # 只取最近10条消息
                role = entry.get("role", "unknown")
                content = entry.get("content", "")
                if role == "user":
                    context_lines.append(f"用户：{content}")
                elif role == "assistant":
                    context_lines.append(f"助手：{content}")

            return "\n".join(context_lines) if context_lines else "这是对话的开始。"

        except Exception as e:
            logger.warning(f"构建对话上下文失败: {e}")
            return "这是对话的开始。"

    async def _persist_session(self, session_id: str) -> bool:
        """持久化会话"""
        try:
            session = conversation_context_manager.get_session(session_id)
            if not session:
                return False

            messages = session.get("conversation_history", [])
            
            # 映射为后端通用消息格式
            mapped_messages = []
            for i, message in enumerate(messages):
                mapped_message = {
                    "id": message.get("messageId") or message.get("id") or f"msg_{i}",
                    "role": message.get("role", "assistant"),
                    "content": message.get("content", ""),
                    "timestamp": message.get("timestamp", datetime.now().isoformat())
                }
                mapped_messages.append(mapped_message)

            # 保存到数据库
            chat_session_service.save_session_messages(
                session_id, 
                mapped_messages, 
                {"agentId": "entrepreneurship_guidance_v2"}
            )
            
            logger.info(f"会话 {session_id} 持久化成功，消息数量: {len(mapped_messages)}")
            return True
            
        except Exception as e:
            logger.error(f"持久化会话 {session_id} 失败: {e}")
            return False

    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """获取会话信息"""
        try:
            session = conversation_context_manager.get_session(session_id)
            if not session:
                return {"exists": False}

            history = session.get("conversation_history", [])
            
            return {
                "exists": True,
                "session_id": session_id,
                "message_count": len(history),
                "agent_name": self.name,
                "last_updated": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"获取会话信息失败: {e}")
            return {"exists": False, "error": str(e)}

    async def generate_improvement_suggestions(
        self,
        session_id: str,
        conversation_history: Optional[list] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """生成改进建议"""
        try:
            logger.info(f"[{session_id}] 开始生成改进建议")

            # 检查建议生成工具可用性
            if not SUGGESTIONS_TOOLS_AVAILABLE or not generate_structured_suggestions:
                logger.warning(f"[{session_id}] 改进建议生成工具不可用")
                yield {
                    "type": "error",
                    "message": "改进建议生成工具不可用，请检查系统配置",
                    "session_id": session_id
                }
                return

            # 优先使用传入的对话历史，否则从会话管理器获取
            if conversation_history:
                history = conversation_history
                logger.info(f"[{session_id}] 使用传入的对话历史，消息数量: {len(history)}")
            else:
                # 检查会话是否存在
                session = conversation_context_manager.get_session(session_id)
                if not session:
                    logger.warning(f"[{session_id}] 会话不存在，无法生成建议")
                    yield {
                        "type": "error", 
                        "message": "会话不存在，请先进行项目对话",
                        "session_id": session_id
                    }
                    return
                history = session.get("conversation_history", [])

            # 检查对话历史
            if len(history) < 2:  # 至少需要一轮完整对话
                logger.warning(f"[{session_id}] 对话历史不足，无法生成建议")
                yield {
                    "type": "warning",
                    "message": "对话内容不足，请先描述您的创业项目，AI将基于对话内容生成个性化建议",
                    "session_id": session_id
                }
                return

            # 构建完整对话内容
            if conversation_history:
                conversation_content = self._build_conversation_content_from_history(history)
            else:
                conversation_content = self._build_full_conversation_context(session_id)
            
            logger.info(f"[{session_id}] 开始调用结构化建议生成器")
            
            # 调用结构化建议生成器
            async for event in generate_structured_suggestions(
                conversation_content=conversation_content,
                session_id=session_id
            ):
                yield event

        except Exception as e:
            logger.error(f"[{session_id}] 改进建议生成失败: {e}")
            yield {
                "type": "error",
                "message": f"改进建议生成失败: {str(e)}",
                "session_id": session_id
            }

    def _build_full_conversation_context(self, session_id: str) -> str:
        """构建完整的对话上下文用于建议生成"""
        try:
            session = conversation_context_manager.get_session(session_id)
            if not session:
                return ""

            history = session.get("conversation_history", [])
            context_lines = []

            for message in history:
                content = message.get("content", "").strip()
                role = message.get("role", "")
                
                if content and role:
                    if role == "user":
                        context_lines.append(f"创业者：{content}")
                    elif role == "assistant":
                        context_lines.append(f"引导教练：{content}")

            return "\n".join(context_lines)

        except Exception as e:
            logger.warning(f"构建完整对话上下文失败: {e}")
            return ""

    def _build_conversation_content_from_history(self, history: list) -> str:
        """从传入的对话历史构建对话内容"""
        try:
            context_lines = []

            for message in history:
                content = message.get("content", "").strip()
                role = message.get("role", "")
                
                if content and role:
                    if role == "user":
                        context_lines.append(f"创业者：{content}")
                    elif role == "assistant":
                        context_lines.append(f"引导教练：{content}")

            return "\n".join(context_lines)

        except Exception as e:
            logger.warning(f"从历史构建对话内容失败: {e}")
            return ""