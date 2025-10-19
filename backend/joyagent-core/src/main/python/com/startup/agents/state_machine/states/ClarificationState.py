#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
澄清状态
负责判断是否需要澄清以及生成澄清回应
"""

from typing import Dict, Any
from loguru import logger
import json

from .BaseState import BaseState, StateResult
from ...prompts.StartupPromptManager import prompt_manager, PromptType
from ...prompts.stage_guidance_prompts import stage_guidance_prompts, StageType
from ...context.ConversationContextManager import conversation_context_manager
from com.jd.genie.agent.llm.LLMService import llm_service


class ClarificationState(BaseState):
    """澄清状态"""
    
    def __init__(self):
        super().__init__("澄清状态")
        self.clarification_attempts = 0
        self.max_clarification_attempts = 3
    
    async def process(self, user_input: str, context: Dict[str, Any]) -> StateResult:
        """处理澄清逻辑 - 带实时反馈"""
        feedback_messages = []
        
        try:
            logger.info(f"澄清状态处理用户输入: {user_input[:50]}...")
            
            # 创建反馈回调函数
            async def feedback_callback(feedback_data):
                feedback_messages.append(feedback_data)
            
            # 发送处理开始信号
            await feedback_callback({
                "type": "process_start",
                "message": "🚀 开始处理您的输入...",
                "stage": "输入处理"
            })
            
            # 获取或创建会话
            session_id = context.get("session_id", "default_session")
            session = conversation_context_manager.get_session(session_id)
            
            if not session:
                await feedback_callback({
                    "type": "session_create",
                    "message": "📝 创建新的分析会话...",
                    "stage": "会话管理"
                })
                
                # 创建新会话并提取初始信息
                session = conversation_context_manager.create_session(
                    session_id, user_input, context.get("project_description", "")
                )
            else:
                await feedback_callback({
                    "type": "session_update",
                    "message": "🔄 更新现有会话，集成新信息...",
                    "stage": "会话管理"
                })
                
                # 添加用户输入到对话历史，这会自动提取和累积信息
                conversation_context_manager.add_conversation_entry(
                    session_id, "user", user_input
                )
            
            # 检查澄清次数限制
            if self.clarification_attempts >= self.max_clarification_attempts:
                await feedback_callback({
                    "type": "clarification_limit",
                    "message": "⚠️ 已达到澄清次数上限，基于现有信息继续分析",
                    "stage": "决策"
                })
                
                logger.info("达到最大澄清次数，强制进入假设形成阶段")
                return StateResult(
                    success=True,
                    message="基于现有信息开始分析",
                    data={
                        "need_clarification": False,
                        "force_proceed": True,
                        "next_state": "hypothesis_formation",
                        "feedback_messages": feedback_messages
                    }
                )
            
            await feedback_callback({
                "type": "clarification_analysis",
                "message": "🧠 分析信息完整性，判断是否需要进一步澄清...",
                "stage": "澄清判断"
            })
            
            # 1. 使用增强的上下文管理器判断是否需要澄清
            clarification_decision = conversation_context_manager.should_request_clarification(session_id)
            
            if not clarification_decision.get("need_clarification", True):
                # 双重检查 - 确保真的可以跳过澄清
                completeness = clarification_decision.get('completeness', 0)
                accumulated_info = session.get("accumulated_info", {})
                
                # 二次验证：检查关键信息维度
                required_dimensions = ["项目描述", "目标用户", "核心功能", "商业模式"]
                available_dimensions = [dim for dim in required_dimensions if dim in accumulated_info and accumulated_info[dim]]
                
                # 真正的跳过条件：完整度>=60% 且 关键维度>=3个
                can_really_skip = completeness >= 0.6 and len(available_dimensions) >= 3
                
                if can_really_skip:
                    await feedback_callback({
                        "type": "skip_clarification",
                        "message": f"✅ 信息分析完成！完整度: {completeness:.1%}, 关键维度: {len(available_dimensions)}/4",
                        "stage": "决策完成"
                    })
                    
                    logger.info(f"信息充分，确认跳过澄清。完整度: {completeness:.1%}, 维度: {len(available_dimensions)}/4")
                    
                                        # 更新上下文信息到context中，供后续状态使用
                    context.update({
                        "accumulated_info": accumulated_info,
                        "information_completeness": session.get("information_completeness", 0.0),
                        "accumulated_info_summary": conversation_context_manager.get_accumulated_info_summary(session_id)
                    })
                    
                    # 生成详细的跳过澄清说明消息
                    skip_message = self._generate_skip_clarification_message(completeness, accumulated_info)
                    
                    return StateResult(
                        success=True,
                        message=skip_message,
                        data={
                            "need_clarification": False,
                            "clarification_decision": clarification_decision,
                            "accumulated_info": accumulated_info,
                            "next_state": "hypothesis_formation",
                            "state_transition_type": "skip_clarification",
                            "completeness": completeness,
                            "feedback_messages": feedback_messages,
                            "should_stream": True
                        }
                    )
                else:
                    await feedback_callback({
                        "type": "need_clarification",
                        "message": f"📝 需要更多信息：完整度 {completeness:.1%}, 已有 {len(available_dimensions)}/4 个关键维度",
                        "stage": "决策完成"
                    })
                    
                    # 信息仍然不足，继续澄清流程
                    logger.info(f"二次检查：信息仍不足，继续澄清。完整度: {completeness:.1%}, 维度: {len(available_dimensions)}/4")
                    clarification_decision["need_clarification"] = True
                    clarification_decision["reason"] = (
                        f"关键信息不足，仅有{len(available_dimensions)}个维度，完整度{completeness:.1%}"
                    )
            
            # 2. 需要澄清，生成澄清回应
            clarification_response = await self._generate_clarification_response(
                user_input, clarification_decision, session, context
            )
            
            self.clarification_attempts += 1
            
            result = StateResult(
                success=True,
                message=clarification_response,
                data={
                    "need_clarification": True,
                    "clarification_decision": clarification_decision,
                    "clarification_attempts": self.clarification_attempts,
                    "accumulated_info": session.get("accumulated_info", {}),
                    "next_state": "clarification",
                    "stream_type": "clarification_guidance",  # 标记为需要流式输出
                    "should_stream": True,
                    "feedback_messages": feedback_messages  # 包含所有反馈信息
                }
            )
            
            self._record_processing(user_input, result)
            return result
            
        except Exception as e:
            logger.error(f"澄清状态处理失败: {e}")
            return StateResult(
                success=False,
                message=f"澄清处理出现错误: {str(e)}",
                data={"error": str(e)}
            )
    
    async def _should_clarify(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """判断是否需要澄清"""
        try:
            # 构建澄清判断的上下文
            clarification_context = {
                "user_input": user_input,
                "conversation_history": context.get("conversation_history", []),
                "clarification_attempts": self.clarification_attempts
            }
            
            # 验证上下文
            if not prompt_manager.validate_context(PromptType.CLARIFICATION_DECISION, clarification_context):
                logger.warning("澄清判断上下文验证失败，使用默认判断")
                return {"need_clarification": False, "reason": "上下文不足，直接进入分析"}
            
            # 获取prompt
            system_prompt = prompt_manager.get_system_prompt(PromptType.CLARIFICATION_DECISION, clarification_context)
            user_prompt = prompt_manager.get_user_prompt(PromptType.CLARIFICATION_DECISION, clarification_context)
            
            # 调用LLM
            response = await llm_service.generate_response(
                prompt=user_prompt,
                system_prompt=system_prompt,
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.1,
                max_tokens=600
            )
            
            # 解析响应
            decision = self._parse_clarification_decision(response)
            
            if decision:
                logger.info(f"澄清判断完成: {decision.get('need_clarification', False)}")
                return decision
            else:
                logger.warning("澄清判断解析失败，默认不需要澄清")
                return {"need_clarification": False, "reason": "解析失败，直接进入分析"}
                
        except Exception as e:
            logger.error(f"澄清判断失败: {e}")
            return {"need_clarification": False, "reason": f"判断失败: {str(e)}"}
    
    async def _generate_clarification_response(
        self, 
        user_input: str, 
        clarification_decision: Dict[str, Any], 
        session: Dict[str, Any],
        context: Dict[str, Any]
    ) -> str:
        """生成澄清回应"""
        try:
            # 分析澄清类型和需要补充的信息
            clarification_type = self._determine_clarification_type(clarification_decision, session)
            missing_info = session.get("missing_critical_info", [])
            
            # 构建增强的澄清回应上下文
            response_context = {
                "user_input": user_input,
                "clarification_decision": clarification_decision,
                "conversation_history": context.get("conversation_history", []),
                "accumulated_info": session.get("accumulated_info", {}),
                "accumulated_info_summary": conversation_context_manager.get_accumulated_info_summary(session["session_id"]),
                "information_completeness": session.get("information_completeness", 0.0),
                "missing_critical_info": missing_info,
                "missing_details": missing_info,
                "ambiguous_parts": clarification_decision.get("ambiguous_parts", [])
            }
            
            # 优先使用新的阶段引导prompt（即使LLM不可用也能提供有价值的回应）
            if clarification_type in ["insufficient_info", "ambiguous_description", "missing_key_details", 
                                     "need_target_user", "need_business_model", "need_technical_details"]:
                guidance_response = stage_guidance_prompts.get_clarification_guidance(clarification_type, response_context)
                if guidance_response and guidance_response.strip():
                    return guidance_response
            
            # 尝试LLM生成方式（如果LLM可用）
            try:
                system_prompt = prompt_manager.get_system_prompt(PromptType.CLARIFICATION_RESPONSE, response_context)
                user_prompt = prompt_manager.get_user_prompt(PromptType.CLARIFICATION_RESPONSE, response_context)
                
                # 调用LLM
                response = await llm_service.generate_response(
                    prompt=user_prompt,
                    system_prompt=system_prompt,
                    model=llm_service.get_entrepreneurship_model(),
                    temperature=0.7,
                    max_tokens=800
                )
                
                # 检查响应质量
                if response and not response.startswith("Error:") and len(response.strip()) > 10:
                    return response.strip()
                else:
                    logger.warning(f"LLM响应质量不佳: {response[:100] if response else 'None'}")
                    
            except Exception as llm_error:
                logger.warning(f"LLM调用失败，使用备用机制: {llm_error}")
            
            # 使用增强的智能备用回应机制
            return self._generate_intelligent_fallback_response(session, clarification_decision, clarification_type)
            
        except Exception as e:
            logger.error(f"澄清回应生成失败: {e}")
            
            # 最终备用回应
            return self._generate_basic_fallback_response(session, clarification_decision)
    
    def _generate_intelligent_fallback_response(
        self, 
        session: Dict[str, Any], 
        clarification_decision: Dict[str, Any],
        clarification_type: str
    ) -> str:
        """生成智能备用回应"""
        accumulated_info = session.get("accumulated_info", {})
        missing_info = session.get("missing_critical_info", [])
        user_input = clarification_decision.get("user_input", "")
        
        # 分析用户输入内容
        if "平台" in user_input:
            project_type = "平台类项目"
        elif "app" in user_input.lower() or "应用" in user_input:
            project_type = "应用开发项目"
        elif "网站" in user_input or "web" in user_input.lower():
            project_type = "网站项目"
        else:
            project_type = "创业项目"
        
        # 根据澄清类型生成不同的回应
        if clarification_type == "need_target_user":
            return f"""🎯 **目标用户分析**

感谢您分享{project_type}的想法！为了给您提供更精准的指导，我想深入了解您的目标用户：

**👥 用户画像**
• 您希望服务哪个年龄段的用户？
• 他们的职业背景和收入水平如何？
• 他们目前使用什么解决方案？

**💡 使用场景**
• 用户在什么情况下会使用您的产品？
• 他们遇到了什么具体痛点？
• 您的产品如何解决这些问题？

请详细描述一个典型用户的使用情景，这将帮助我为您制定更有针对性的验证策略。"""

        elif clarification_type == "need_business_model":
            return f"""💰 **商业模式探讨**

{project_type}的商业化路径非常关键！让我们一起梳理您的商业模式：

**💸 收入来源**
• 您计划如何从这个项目中获得收入？
• 考虑过哪些收费模式（订阅、一次性付费、广告等）？
• 预期的客单价大概是多少？

**🎯 价值主张**
• 您的产品为用户创造了什么独特价值？
• 与现有解决方案相比有什么优势？
• 用户为什么愿意为此付费？

请分享您对盈利模式的初步想法，我将帮您分析可行性和优化方向。"""

        elif clarification_type == "need_technical_details":
            return f"""⚙️ **技术实现分析**

了解{project_type}的技术架构对制定开发计划很重要：

**🛠️ 技术选型**
• 您计划使用什么技术栈？
• 团队的技术背景如何？
• 有哪些技术难点需要攻克？

**📱 产品形态**
• 是否需要开发多个平台版本？
• 对性能和扩展性有什么要求？
• 预计的开发周期是多久？

**👥 团队资源**
• 目前有多少技术人员？
• 还需要招聘哪些角色？
• 开发预算大概是多少？

请介绍您的技术实力和资源情况，我将为您评估技术可行性。"""

        else:
            # 通用增强回应
            info_summary = ""
            if accumulated_info:
                info_keys = list(accumulated_info.keys())
                info_summary = f"我已经了解到您提到了{', '.join(info_keys[:3])}等信息。"
            
            missing_summary = ""
            if missing_info:
                missing_summary = f"为了提供更准确的指导，我希望进一步了解：{', '.join(missing_info[:2])}。"
            
            return f"""🔍 **深入分析您的创业想法**

{info_summary}

基于精益创业方法论，我需要从四个维度深入分析您的{project_type}：

**📊 四层假设验证**
• **需求假设**：用户真的需要这个产品吗？
• **市场假设**：市场规模和竞争格局如何？
• **商业假设**：能够盈利并可持续发展吗？
• **执行假设**：团队有能力实现这个想法吗？

{missing_summary}

请详细描述您的想法，包括目标用户、解决的问题、商业模式等，我将为您提供专业的创业指导和风险评估。"""
    
    def _generate_basic_fallback_response(
        self, 
        session: Dict[str, Any], 
        clarification_decision: Dict[str, Any]
    ) -> str:
        """生成基础备用回应"""
        missing_info = clarification_decision.get("missing_info", ["项目的具体信息"])
        
        return f"""💡 **创业想法分析**

感谢您分享您的创业想法！为了给您提供专业的指导，我想了解更多详细信息：

• {missing_info[0] if missing_info else "您的目标用户是谁？"}
• 您想解决什么具体问题？
• 您的解决方案有什么独特之处？

请详细描述您的创业计划，我将基于精益创业方法论为您提供四层假设验证指导。"""
    
    def _parse_clarification_decision(self, response: str) -> Dict[str, Any]:
        """解析澄清判断响应"""
        try:
            # 尝试提取JSON
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                result = json.loads(json_str)
                
                # 验证必要字段
                if "need_clarification" in result:
                    return result
            
            # 如果JSON解析失败，尝试简单的文本分析
            if "不需要澄清" in response or "无需澄清" in response or "信息充分" in response:
                return {
                    "need_clarification": False,
                    "reason": "基于文本分析判断信息充分"
                }
            else:
                return {
                    "need_clarification": True,
                    "reason": "基于文本分析判断需要澄清"
                }
            
        except Exception as e:
            logger.error(f"解析澄清判断失败: {e}")
            return {
                "need_clarification": True,
                "reason": "澄清判断解析失败，默认需要澄清"
            }
    
    def _generate_skip_clarification_message(self, completeness: float, accumulated_info: Dict[str, Any]) -> str:
        """生成跳过澄清阶段的详细说明消息"""
        completeness_percent = int(completeness * 100)
        
        # 分析已提供的信息类型
        info_types = []
        if accumulated_info.get("项目描述"):
            info_types.append("项目描述")
        if accumulated_info.get("目标用户"):
            info_types.append("目标用户")
        if accumulated_info.get("商业模式"):
            info_types.append("商业模式")
        if accumulated_info.get("技术方案"):
            info_types.append("技术方案")
        if accumulated_info.get("市场定位"):
            info_types.append("市场定位")
        if accumulated_info.get("核心功能"):
            info_types.append("核心功能")
        
        info_summary = "、".join(info_types) if info_types else "项目信息"
        
        # 只有在真正充分的情况下才跳过澄清
        if completeness_percent >= 60 and len(info_types) >= 3:
            message = f"""🔍 **智能分析完成**

我检测到您提供了较为完善的项目信息（完整度：{completeness_percent}%），包括{info_summary}等关键要素。

✅ **系统决策**：基于信息充分性分析，**自动跳过澄清阶段**，直接进入核心分析环节。

🚀 **接下来**：我将立即开始四层假设验证分析，为您的创业项目提供专业评估和指导建议。"""
        else:
            # 信息不足的情况下，不应该跳过澄清
            message = f"""🔍 **初步分析完成**

我收到了您的项目信息（完整度：{completeness_percent}%），包括{info_summary}。

📝 **需要更多信息**：为了提供精准的创业指导，我需要了解更多关键细节。

🎯 **下一步**：请补充项目的具体信息，让我为您制定更有针对性的验证方案。"""
        
        return message
    
    def _determine_clarification_type(self, clarification_decision: Dict[str, Any], session: Dict[str, Any]) -> str:
        """根据澄清决策和会话信息确定澄清类型"""
        reason = clarification_decision.get("reason", "")
        missing_info = session.get("missing_critical_info", [])
        accumulated_info = session.get("accumulated_info", {})
        
        # 检查是否缺少目标用户信息
        if not accumulated_info.get("目标用户") or "目标用户" in missing_info:
            return "need_target_user"
        
        # 检查是否缺少商业模式信息
        if not accumulated_info.get("商业模式") or "商业模式" in missing_info:
            return "need_business_model"
        
        # 检查是否缺少技术细节
        if not accumulated_info.get("技术方案") or "技术实现" in missing_info:
            return "need_technical_details"
        
        # 根据reason判断其他类型
        if "信息不足" in reason or "信息过少" in reason:
            return "insufficient_info"
        elif "模糊" in reason or "不明确" in reason:
            return "ambiguous_description"
        elif len(missing_info) > 0:
            return "missing_key_details"
        
        return "insufficient_info"  # 默认类型
    
    def _on_enter(self, context: Dict[str, Any]):
        """进入澄清状态时的处理"""
        # 重置澄清次数（如果是新的对话）
        if context.get("new_conversation", False):
            self.clarification_attempts = 0
            logger.info("新对话开始，重置澄清次数")
    
    def get_clarification_status(self) -> Dict[str, Any]:
        """获取澄清状态信息"""
        return {
            "clarification_attempts": self.clarification_attempts,
            "max_attempts": self.max_clarification_attempts,
            "remaining_attempts": self.max_clarification_attempts - self.clarification_attempts
        }