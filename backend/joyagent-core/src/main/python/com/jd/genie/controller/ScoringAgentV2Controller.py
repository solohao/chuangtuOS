#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
评分智能体V2控制器
提供评分智能体的API接口，包括对话和报告生成功能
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

from com.startup.agents_v2.ScoringAgentV2 import ScoringAgentV2


router = APIRouter()


class ScoringRequest(BaseModel):
    """评分请求模型"""
    query: str
    session_id: str = ""
    project_type: str = "startup_scoring"


class ScoringReportRequest(BaseModel):
    """评分报告请求模型"""
    session_id: str
    report_format: str = "html"


class ScoringResponse(BaseModel):
    """评分响应模型"""
    success: bool
    data: Dict[str, Any] = {}
    message: str = ""
    error: str = ""


# 全局智能体实例
scoring_agent = ScoringAgentV2()


@router.post("/scoring/chat")
async def scoring_chat(request: ScoringRequest):
    """评分智能体对话接口（流式）"""
    try:
        # 如果没有提供session_id，生成一个
        session_id = request.session_id or f"scoring_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        
        logger.info(f"[{session_id}] 收到评分智能体请求: {request.query}")
        
        # 流式响应
        async def generate_stream():
            try:
                async for event in scoring_agent.chat_stream(
                    user_input=request.query,
                    session_id=session_id,
                    project_type=request.project_type
                ):
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                logger.error(f"[{session_id}] 评分对话执行错误: {e}")
                error_event = {
                    "type": "error",
                    "error": str(e),
                    "session_id": session_id,
                    "agent": scoring_agent.name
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
        logger.error(f"评分对话接口失败: {e}")
        return ScoringResponse(
            success=False,
            error=str(e),
            message="评分智能体服务异常"
        )


@router.post("/scoring/report")
async def generate_scoring_report(request: ScoringReportRequest):
    """生成评分报告接口（流式）"""
    try:
        session_id = request.session_id
        logger.info(f"[{session_id}] 收到评分报告生成请求")
        
        # 流式响应
        async def generate_report_stream():
            try:
                # 发送初始心跳以保持连接
                yield f"data: {json.dumps({'type': 'ping', 'session_id': session_id})}\n\n"
                
                # 设置心跳计时器
                last_heartbeat = time.time()
                heartbeat_interval = 5  # 每5秒发送一次心跳
                
                # 处理报告生成事件
                event_count = 0
                async for event in scoring_agent.generate_scoring_report(
                    session_id=session_id,
                    report_format=request.report_format
                ):
                    # 发送数据
                    event_json = json.dumps(event, ensure_ascii=False)
                    yield f"data: {event_json}\n\n"
                    event_count += 1
                    
                    # 检查是否需要发送心跳
                    current_time = time.time()
                    if current_time - last_heartbeat > heartbeat_interval:
                        yield f"data: {json.dumps({'type': 'ping', 'timestamp': current_time})}\n\n"
                        last_heartbeat = current_time
                
                # 确保发送了至少一个事件
                if event_count == 0:
                    logger.warning(f"[{session_id}] 未生成任何报告内容")
                    yield f"data: {json.dumps({'type': 'error', 'message': '未能生成报告内容', 'session_id': session_id})}\n\n"
                
                # 发送完成信号
                logger.info(f"[{session_id}] 报告生成完成，发送DONE信号")
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                logger.error(f"[{session_id}] 评分报告生成错误: {str(e)}")
                error_event = {
                    "type": "error",
                    "error": str(e),
                    "session_id": session_id,
                    "agent": scoring_agent.name
                }
                yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"
                yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            generate_report_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "*",
                "X-Accel-Buffering": "no",  # 禁用Nginx缓冲
            }
        )
        
    except Exception as e:
        logger.error(f"评分报告生成接口失败: {e}")
        return ScoringResponse(
            success=False,
            error=str(e),
            message="评分报告生成服务异常"
        )


@router.get("/scoring/report/check/{session_id}")
async def check_scoring_report_readiness(session_id: str):
    """检查评分报告生成准备状态"""
    try:
        readiness_check = scoring_agent.check_conversation_readiness(session_id)
        
        return ScoringResponse(
            success=True,
            data=readiness_check,
            message="检查完成"
        )
    except Exception as e:
        logger.error(f"检查评分报告准备状态失败: {e}")
        return ScoringResponse(
            success=False,
            error=str(e),
            message="检查失败"
        )


@router.get("/scoring/session/{session_id}")
async def get_scoring_session_info(session_id: str):
    """获取评分会话信息"""
    try:
        session_info = scoring_agent.get_session_info(session_id)
        
        if not session_info.get("exists"):
            raise HTTPException(status_code=404, detail="会话不存在")
        
        return ScoringResponse(
            success=True,
            data=session_info,
            message="获取会话信息成功"
        )
    except Exception as e:
        logger.error(f"获取评分会话信息失败: {e}")
        return ScoringResponse(
            success=False,
            error=str(e),
            message="获取会话信息失败"
        )


@router.post("/scoring/chat-simple")
async def scoring_chat_simple(request: ScoringRequest):
    """评分智能体对话接口（非流式，用于测试）"""
    try:
        # 如果没有提供session_id，生成一个
        session_id = request.session_id or f"scoring_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        
        logger.info(f"[{session_id}] 收到简单评分请求: {request.query}")
        
        # 收集所有流式事件
        events = []
        async for event in scoring_agent.chat_stream(
            user_input=request.query,
            session_id=session_id,
            project_type=request.project_type
        ):
            events.append(event)
        
        return ScoringResponse(
            success=True,
            data={
                "session_id": session_id,
                "events": events
            },
            message="评分分析完成"
        )
        
    except Exception as e:
        logger.error(f"简单评分接口失败: {e}")
        return ScoringResponse(
            success=False,
            error=str(e),
            message="评分智能体服务异常"
        )


@router.get("/scoring/health")
async def scoring_health_check():
    """评分智能体健康检查"""
    return ScoringResponse(
        success=True,
        data={
            "status": "healthy",
            "agent_name": scoring_agent.name,
            "version": "2.0.0",
            "features": [
                "四层假设评分",
                "流式对话输出", 
                "会话历史管理",
                "评分报告生成",
                "对话准备状态检查"
            ]
        },
        message="评分智能体V2服务正常"
    )


@router.get("/scoring/test")
async def test_scoring_agent():
    """测试评分智能体"""
    try:
        test_session_id = f"test_{int(time.time())}"
        test_query = "我想做一个面向大学生的二手书交易平台，请帮我评分"
        
        # 收集测试结果
        events = []
        async for event in scoring_agent.chat_stream(
            user_input=test_query,
            session_id=test_session_id,
            project_type="startup_scoring"
        ):
            events.append(event)
            # 只收集前几个事件用于测试
            if len(events) >= 5:
                break
        
        return ScoringResponse(
            success=True,
            data={
                "test_query": test_query,
                "session_id": test_session_id,
                "sample_events": events[:3],  # 只返回前3个事件
                "total_events": len(events)
            },
            message="评分智能体测试成功"
        )
        
    except Exception as e:
        logger.error(f"测试评分智能体失败: {e}")
        return ScoringResponse(
            success=False,
            error=str(e),
            message="评分智能体测试失败"
        ) 