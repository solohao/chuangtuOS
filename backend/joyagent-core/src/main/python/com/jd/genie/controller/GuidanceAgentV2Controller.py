#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创业引导智能体V2控制器
提供简化版创业引导智能体的API接口
"""

import json
import uuid
import time
from typing import Dict, Any
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import logging
logger = logging.getLogger(__name__)

from com.startup.agents_v2.GuidanceAgentV2 import GuidanceAgentV2


router = APIRouter()


class GuidanceRequest(BaseModel):
    """创业引导请求模型"""
    query: str
    session_id: str = ""
    project_type: str = "startup_guidance"


class GuidanceResponse(BaseModel):
    """创业引导响应模型"""
    success: bool
    data: Dict[str, Any] = {}
    message: str = ""
    error: str = ""


# 全局智能体实例
guidance_agent = GuidanceAgentV2()


@router.post("/guidance/chat")
async def guidance_chat(request: GuidanceRequest):
    """创业引导对话接口（流式）"""
    try:
        # 如果没有提供session_id，生成一个
        session_id = request.session_id or f"guidance_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        
        logger.info(f"[{session_id}] 收到创业引导请求: {request.query}")
        
        # 流式响应
        async def generate_stream():
            try:
                async for event in guidance_agent.chat_stream(
                    user_input=request.query,
                    session_id=session_id,
                    project_type=request.project_type
                ):
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                logger.error(f"[{session_id}] 创业引导执行错误: {e}")
                error_event = {
                    "type": "error",
                    "error": str(e),
                    "session_id": session_id,
                    "agent": guidance_agent.name
                }
                yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"
                yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "*",
            }
        )
        
    except Exception as e:
        logger.error(f"创业引导接口失败: {e}")
        return GuidanceResponse(
            success=False,
            error=str(e),
            message="创业引导服务异常"
        )


@router.get("/guidance/session/{session_id}")
async def get_session_info(session_id: str):
    """获取会话信息"""
    try:
        session_info = guidance_agent.get_session_info(session_id)
        
        if not session_info.get("exists"):
            raise HTTPException(status_code=404, detail="会话不存在")
        
        return GuidanceResponse(
            success=True,
            data=session_info,
            message="获取会话信息成功"
        )
    except Exception as e:
        logger.error(f"获取会话信息失败: {e}")
        return GuidanceResponse(
            success=False,
            error=str(e),
            message="获取会话信息失败"
        )


@router.post("/guidance/chat-simple")
async def guidance_chat_simple(request: GuidanceRequest):
    """创业引导对话接口（非流式，用于测试）"""
    try:
        # 如果没有提供session_id，生成一个
        session_id = request.session_id or f"guidance_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        
        logger.info(f"[{session_id}] 收到简单创业引导请求: {request.query}")
        
        # 收集所有流式事件
        events = []
        async for event in guidance_agent.chat_stream(
            user_input=request.query,
            session_id=session_id,
            project_type=request.project_type
        ):
            events.append(event)
        
        return GuidanceResponse(
            success=True,
            data={
                "session_id": session_id,
                "events": events
            },
            message="创业引导完成"
        )
        
    except Exception as e:
        logger.error(f"简单创业引导接口失败: {e}")
        return GuidanceResponse(
            success=False,
            error=str(e),
            message="创业引导服务异常"
        )


@router.get("/guidance/health")
async def guidance_health_check():
    """创业引导智能体健康检查"""
    return GuidanceResponse(
        success=True,
        data={
            "status": "healthy",
            "agent_name": guidance_agent.name,
            "version": "2.0.0",
            "features": [
                "智能阶段判断",
                "流式对话输出", 
                "会话历史管理",
                "自然语言引导"
            ]
        },
        message="创业引导智能体V2服务正常"
    )


@router.get("/guidance/test")
async def test_guidance_agent():
    """测试创业引导智能体"""
    try:
        test_session_id = f"test_{int(time.time())}"
        test_query = "我想做一个面向大学生的二手书交易平台"
        
        # 收集测试结果
        events = []
        async for event in guidance_agent.chat_stream(
            user_input=test_query,
            session_id=test_session_id,
            project_type="startup_guidance"
        ):
            events.append(event)
            # 只收集前几个事件用于测试
            if len(events) >= 5:
                break
        
        return GuidanceResponse(
            success=True,
            data={
                "test_query": test_query,
                "session_id": test_session_id,
                "sample_events": events[:3],  # 只返回前3个事件
                "total_events": len(events)
            },
            message="创业引导智能体测试成功"
        )
        
    except Exception as e:
        logger.error(f"测试创业引导智能体失败: {e}")
        return GuidanceResponse(
            success=False,
            error=str(e),
            message="创业引导智能体测试失败"
        )


class SuggestionsRequest(BaseModel):
    """改进建议生成请求模型"""
    session_id: str
    conversation_history: list = []  # 新增：直接传递对话历史


@router.post("/guidance/suggestions")
async def generate_suggestions(request: SuggestionsRequest):
    """生成改进建议（流式）"""
    try:
        logger.info(f"[{request.session_id}] 收到改进建议生成请求")
        
        # 流式响应
        async def generate_stream():
            try:
                async for event in guidance_agent.generate_improvement_suggestions(
                    session_id=request.session_id,
                    conversation_history=request.conversation_history
                ):
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                logger.error(f"[{request.session_id}] 改进建议生成错误: {e}")
                error_event = {
                    "type": "error",
                    "error": str(e),
                    "session_id": request.session_id,
                    "agent": guidance_agent.name
                }
                yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"
                yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "*",
                "X-Accel-Buffering": "no"
            }
        )
        
    except Exception as e:
        logger.error(f"改进建议生成接口失败: {e}")
        return GuidanceResponse(
            success=False,
            error=str(e),
            message="改进建议生成服务异常"
        )


@router.post("/guidance/suggestions-simple")
async def generate_suggestions_simple(request: SuggestionsRequest):
    """生成改进建议（非流式，用于测试）"""
    try:
        logger.info(f"[{request.session_id}] 收到简单改进建议生成请求")
        
        # 收集所有流式事件
        events = []
        async for event in guidance_agent.generate_improvement_suggestions(
            session_id=request.session_id,
            conversation_history=request.conversation_history
        ):
            events.append(event)
        
        return GuidanceResponse(
            success=True,
            data={
                "session_id": request.session_id,
                "events": events
            },
            message="改进建议生成完成"
        )
        
    except Exception as e:
        logger.error(f"简单改进建议生成接口失败: {e}")
        return GuidanceResponse(
            success=False,
            error=str(e),
            message="改进建议生成服务异常"
        )