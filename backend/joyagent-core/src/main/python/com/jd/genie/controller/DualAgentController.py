#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双智能体协作控制器
提供创业引导智能体和评分智能体的协作API接口
"""

import json
import uuid
import asyncio
from typing import Dict, Any, Optional, AsyncGenerator
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from loguru import logger
import time

# 移除不存在的导入，这些导入会导致服务崩溃
# from com.startup.agents.workflow.StartupWorkflow import startup_workflow
# from com.startup.agents.workflow.ConversationState import enable_collaboration_mode


class DualAgentRequest(BaseModel):
    """双智能体协作请求模型"""
    query: str = Field(..., description="用户查询内容")
    project_description: str = Field(default="", description="项目描述")
    project_type: str = Field(default="", description="项目类型")
    collaboration_mode: str = Field(default="dual_agent", description="协作模式：dual_agent, guidance_only, scoring_only")
    session_id: Optional[str] = Field(default=None, description="会话ID")
    user_id: Optional[str] = Field(default=None, description="用户ID")
    streaming: bool = Field(default=True, description="是否使用流式输出")


class DualAgentResponse(BaseModel):
    """双智能体协作响应模型"""
    success: bool = Field(description="是否成功")
    session_id: str = Field(description="会话ID")
    request_id: str = Field(description="请求ID")
    guidance_result: Optional[Dict[str, Any]] = Field(default=None, description="创业引导智能体结果")
    scoring_result: Optional[Dict[str, Any]] = Field(default=None, description="评分智能体结果")
    collaboration_summary: Optional[Dict[str, Any]] = Field(default=None, description="协作摘要")

    error: Optional[str] = Field(default=None, description="错误信息")


# 创建路由器
router = APIRouter(prefix="/api/dual-agent", tags=["双智能体协作"])


@router.post("/collaboration", response_model=DualAgentResponse)
async def dual_agent_collaboration(request: DualAgentRequest):
    """双智能体协作分析接口（非流式）"""
    try:
        # 生成会话和请求ID
        session_id = request.session_id or str(uuid.uuid4())
        request_id = str(uuid.uuid4())
        
        logger.info(f"[{request_id}] 开始双智能体协作分析")
        
        # 导入并初始化双智能体V2
        from com.startup.agents_v2.GuidanceAgentV2 import GuidanceAgentV2
        from com.startup.agents_v2.ScoringAgentV2 import ScoringAgentV2
        
        guidance_agent = GuidanceAgentV2()
        scoring_agent = ScoringAgentV2()
        
        logger.info(f"[{request_id}] 双智能体初始化完成 - 创业引导智能体 + 评分智能体")
        
        # 构建上下文
        analysis_context = {
            "project_info": {
                "description": request.project_description,
                "type": request.project_type
            },
            "request_id": request_id,
            "collaboration_mode": request.collaboration_mode
        }
        
        # 执行分析 - 收集所有流式结果
        results = []
        async for chunk in guidance_agent.chat_stream(
            request.query, 
            session_id
        ):
            results.append(chunk)
        
        # 构建最终结果
        guidance_result = {
            "success": True,
            "results": results,
            "session_id": session_id,
            "request_id": request_id
        }
        
        # 执行评分智能体V2分析
        scoring_result = await _execute_scoring_agent_v2(scoring_agent, session_id, request.query, request_id)
        
        # 生成协作摘要
        collaboration_summary = _generate_collaboration_summary(
            guidance_result.get("results", []), 
            [scoring_result] if scoring_result else []
        )
        
        logger.info(f"[{request_id}] 双智能体协作分析完成")
        
        return DualAgentResponse(
            success=True,
            session_id=session_id,
            request_id=request_id,
            guidance_result=guidance_result,
            scoring_result=scoring_result,
            collaboration_summary=collaboration_summary
        )
        
    except Exception as e:
        logger.error(f"双智能体协作分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/collaboration/stream")
async def dual_agent_collaboration_stream(request: DualAgentRequest):
    """双智能体协作分析接口（流式）"""
    try:
        # 生成会话和请求ID
        session_id = request.session_id or str(uuid.uuid4())
        request_id = str(uuid.uuid4())
        
        logger.info(f"[{request_id}] 开始双智能体协作流式分析")
        
        async def generate_collaboration_stream():
            try:
                # V2版本：跳过启动消息的输出
                
                # 导入会话管理组件
                from com.startup.agents.context.ConversationContextManager import conversation_context_manager
                
                # 根据协作模式初始化不同的智能体
                guidance_agent = None
                scoring_agent = None
                agents_list = []
                
                if request.collaboration_mode in ['guidance_only', 'dual_agent']:
                    from com.startup.agents_v2.GuidanceAgentV2 import GuidanceAgentV2
                    guidance_agent = GuidanceAgentV2()
                    agents_list.append('创业引导智能体')
                    # V2版本：简化日志输出
                
                if request.collaboration_mode in ['scoring_only', 'dual_agent']:
                    # 统一使用V2版本评分智能体
                    from com.startup.agents_v2.ScoringAgentV2 import ScoringAgentV2
                    scoring_agent = ScoringAgentV2()
                    agents_list.append('评分智能体V2')
                    # V2版本：简化日志输出
                
                # 只有在双智能体模式下才启动协作组件
                if request.collaboration_mode == 'dual_agent':
                    from com.startup.agents.collaboration.CollaborationSignalProcessor import collaboration_signal_processor
                    from com.startup.agents.collaboration.StateSync import state_sync
                    collaboration_signal_processor.start()
                    logger.info(f"[协作系统] 信号处理器启动")
                
                # V2版本：简化初始化消息，不显示重复的状态信息
                collaboration_enabled = request.collaboration_mode == 'dual_agent'
                
                # 获取或创建会话
                session = conversation_context_manager.get_session(session_id)
                if not session:
                    session = conversation_context_manager.create_session(
                        session_id, 
                        request.query, 
                        request.project_description or request.query,
                        request.project_type
                    )
                    logger.info(f"[{request_id}] 创建新会话进行协作分析")
                else:
                    logger.info(f"[{request_id}] 使用现有会话进行协作分析")
                
                # 添加用户查询到对话历史
                conversation_context_manager.add_conversation_entry(session_id, "user", request.query, "dual_agent_collaboration")
                
                # 获取对话历史
                conversation_history = session.get("conversation_history", [])
                
                # V2版本：简化分析开始消息
                if request.collaboration_mode == 'guidance_only':
                    logger.info(f"[创业引导智能体] 开始单独分析用户输入")
                    primary_agent = '创业引导智能体'
                    secondary_agent = None
                elif request.collaboration_mode == 'scoring_only':
                    logger.info(f"[评分智能体] 开始单独分析用户输入")
                    primary_agent = '评分智能体'
                    secondary_agent = None
                else:
                    logger.info(f"[创业引导智能体] 开始分析用户输入")
                    logger.info(f"[评分智能体] 准备接收协作信号")
                    analysis_message = '🔍 开始智能分析'
                    primary_agent = '创业引导智能体'
                    secondary_agent = '评分智能体'

                # V2版本：跳过分析开始消息的输出
                
                # 构建分析输入 - 直接使用当前查询
                current_input = request.query
                
                # 构建上下文
                analysis_context = {
                    "project_info": {
                        "description": session.get("project_description", ""),
                        "type": session.get("project_type", "")
                    },
                    "session_data": session,
                    "conversation_history": conversation_history,
                    "request_id": request_id,
                    "collaboration_mode": request.collaboration_mode,
                    "scoring_agent": scoring_agent  # 传递评分智能体实例
                }
                
                # 根据协作模式执行不同的智能体
                guidance_results = []
                scoring_results = []
                
                if request.collaboration_mode == 'guidance_only':
                    # 只执行创业引导智能体
                    if 'guidance_agent' in locals() and guidance_agent is not None:
                        async for chunk in guidance_agent.chat_stream(current_input, session_id):
                            chunk["agent_source"] = "创业引导智能体"
                            chunk["agent_type"] = "guidance"
                            chunk["collaboration_mode"] = request.collaboration_mode
                            chunk["session_id"] = session_id
                            chunk["request_id"] = request_id
                            guidance_results.append(chunk)
                            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
                
                elif request.collaboration_mode == 'scoring_only':
                    # 只执行评分智能体V2
                    from com.startup.agents_v2.ScoringAgentV2 import ScoringAgentV2
                    scoring_agent_v2 = ScoringAgentV2()
                    
                    async for chunk in scoring_agent_v2.chat_stream(current_input, session_id):
                        chunk["agent_source"] = "评分智能体V2"
                        chunk["agent_type"] = "scoring"
                        chunk["collaboration_mode"] = request.collaboration_mode
                        chunk["session_id"] = session_id
                        chunk["request_id"] = request_id
                        scoring_results.append(chunk)
                        yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
                
                else:
                    # 双智能体协作模式 - 使用V2版本
                    guidance_task = asyncio.create_task(
                        _stream_guidance_agent_v2(guidance_agent, current_input, session_id, request_id)
                    )
                    
                    scoring_task = asyncio.create_task(
                        _stream_scoring_agent_v2(scoring_agent, current_input, session_id, request_id)
                    )
                    
                    # 处理双智能体的流式输出
                    async for chunk in _merge_agent_streams_v2(guidance_task, scoring_task, request_id):
                        chunk["collaboration_mode"] = request.collaboration_mode
                        chunk["session_id"] = session_id
                        chunk["request_id"] = request_id
                        yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
                    
                    # 等待两个智能体都完成
                    guidance_results, scoring_results = await asyncio.gather(guidance_task, scoring_task)
                
                # V2版本：跳过所有摘要生成和状态消息输出，让对话更简洁
                
                logger.info(f"[{request_id}] 双智能体协作流式分析完成")
                
            except Exception as e:
                logger.error(f"[{request_id}] 双智能体协作流式分析失败: {e}")
                yield f"data: {json.dumps({'type': 'error','error': str(e),'session_id': session_id,'request_id': request_id}, ensure_ascii=False)}\n\n"

        
        return StreamingResponse(
            generate_collaboration_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream; charset=utf-8",
                "X-Accel-Buffering": "no"
            }
        )
        
    except Exception as e:
        logger.error(f"双智能体协作流式分析初始化失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _stream_guidance_agent(
    guidance_agent, 
    user_input: str, 
    context: Dict[str, Any], 
    session_id: str, 
    request_id: str
) -> list:
    """流式执行创业引导智能体"""
    results = []
    try:
        logger.info(f"[创业引导智能体] 开始流式分析")
        async for chunk in guidance_agent.chat_stream(user_input, session_id):
            # 添加智能体标识
            chunk["agent_source"] = "创业引导智能体"
            chunk["agent_type"] = "guidance"
            results.append(chunk)
            logger.debug(f"[创业引导智能体] 产生分析结果: {chunk.get('type', 'unknown')}")
        
        logger.info(f"[创业引导智能体] 分析完成，共产生 {len(results)} 个结果")
    except Exception as e:
        logger.error(f"[创业引导智能体] 执行失败: {e}")
        results.append({
            "type": "error",
            "agent_source": "创业引导智能体",
            "error": str(e)
        })
    
    return results


async def _stream_scoring_agent(
    scoring_agent, 
    context: Dict[str, Any], 
    session_id: str, 
    request_id: str
) -> list:
    """流式执行评分智能体（旧版，已废弃）"""
    results = []
    try:
        logger.info(f"[评分智能体] 开始流式分析")
        
        # 等待一段时间让创业引导智能体先产生一些假设数据
        await asyncio.sleep(2)
        
        # 构建评分智能体的参数
        scoring_parameters = {
            "hypothesis_layers": context.get("session_data", {}).get("hypothesis_layers", {}),
            "startup_type": context.get("session_data", {}).get("project_type", "unknown"),
            "project_stage": "early",
            "session_id": session_id,
            "request_id": request_id
        }
        
        # 执行评分智能体流式分析
        async for chunk in scoring_agent.execute_stream(scoring_parameters):
            # 添加智能体标识
            chunk["agent_source"] = "评分智能体"
            chunk["agent_type"] = "scoring"
            results.append(chunk)
            logger.debug(f"[评分智能体] 产生分析结果: {chunk.get('type', 'unknown')}")
        
        logger.info(f"[评分智能体] 分析完成，共产生 {len(results)} 个结果")
    except Exception as e:
        logger.error(f"[评分智能体] 执行失败: {e}")
        results.append({
            "type": "error",
            "agent_source": "评分智能体",
            "error": str(e)
        })
    
    return results


async def _stream_guidance_agent_v2(
    guidance_agent, 
    user_input: str, 
    session_id: str, 
    request_id: str
) -> list:
    """流式执行创业引导智能体V2"""
    results = []
    try:
        logger.info(f"[创业引导智能体V2] 开始流式分析")
        async for chunk in guidance_agent.chat_stream(user_input, session_id):
            # 添加智能体标识
            chunk["agent_source"] = "创业引导智能体V2"
            chunk["agent_type"] = "guidance"
            results.append(chunk)
            logger.debug(f"[创业引导智能体V2] 产生分析结果: {chunk.get('type', 'unknown')}")
        
        logger.info(f"[创业引导智能体V2] 分析完成，共产生 {len(results)} 个结果")
    except Exception as e:
        logger.error(f"[创业引导智能体V2] 执行失败: {e}")
        results.append({
            "type": "error",
            "agent_source": "创业引导智能体V2",
            "error": str(e)
        })
    
    return results


async def _stream_scoring_agent_v2(
    scoring_agent, 
    user_input: str, 
    session_id: str, 
    request_id: str
) -> list:
    """流式执行评分智能体V2"""
    results = []
    try:
        logger.info(f"[评分智能体V2] 开始流式分析")
        
        # 等待一段时间让创业引导智能体先产生一些内容
        await asyncio.sleep(2)
        
        # 执行评分智能体V2流式分析
        async for chunk in scoring_agent.chat_stream(user_input, session_id):
            # 添加智能体标识
            chunk["agent_source"] = "评分智能体V2"
            chunk["agent_type"] = "scoring"
            results.append(chunk)
            logger.debug(f"[评分智能体V2] 产生分析结果: {chunk.get('type', 'unknown')}")
        
        logger.info(f"[评分智能体V2] 分析完成，共产生 {len(results)} 个结果")
    except Exception as e:
        logger.error(f"[评分智能体V2] 执行失败: {e}")
        results.append({
            "type": "error",
            "agent_source": "评分智能体V2",
            "error": str(e)
        })
    
    return results


async def _merge_agent_streams(
    guidance_task: asyncio.Task, 
    scoring_task: asyncio.Task, 
    request_id: str
) -> AsyncGenerator[Dict[str, Any], None]:
    """合并双智能体的流式输出"""
    guidance_done = False
    scoring_done = False
    
    while not (guidance_done and scoring_done):
        # 检查创业引导智能体任务
        if not guidance_done and guidance_task.done():
            try:
                guidance_results = await guidance_task
                for result in guidance_results:
                    yield result
                guidance_done = True
                logger.info(f"[协作系统] 创业引导智能体完成")
            except Exception as e:
                logger.error(f"[协作系统] 创业引导智能体异常: {e}")
                guidance_done = True
        
        # 检查评分智能体任务
        if not scoring_done and scoring_task.done():
            try:
                scoring_results = await scoring_task
                for result in scoring_results:
                    yield result
                scoring_done = True
                logger.info(f"[协作系统] 评分智能体完成")
            except Exception as e:
                logger.error(f"[协作系统] 评分智能体异常: {e}")
                scoring_done = True
        
        # 发送协作状态更新
        if not guidance_done or not scoring_done:
            yield {
                "type": "collaboration_status",
                "message": "双智能体协作进行中...",
                "guidance_status": "完成" if guidance_done else "进行中",
                "scoring_status": "完成" if scoring_done else "进行中"
            }
        
        await asyncio.sleep(0.5)  # 短暂等待


async def _merge_agent_streams_v2(
    guidance_task: asyncio.Task, 
    scoring_task: asyncio.Task, 
    request_id: str
) -> AsyncGenerator[Dict[str, Any], None]:
    """合并双智能体V2的流式输出"""
    guidance_done = False
    scoring_done = False
    
    while not (guidance_done and scoring_done):
        # 检查创业引导智能体任务
        if not guidance_done and guidance_task.done():
            try:
                guidance_results = await guidance_task
                for result in guidance_results:
                    yield result
                guidance_done = True
                logger.info(f"[协作系统V2] 创业引导智能体V2完成")
            except Exception as e:
                logger.error(f"[协作系统V2] 创业引导智能体V2异常: {e}")
                guidance_done = True
        
        # 检查评分智能体任务
        if not scoring_done and scoring_task.done():
            try:
                scoring_results = await scoring_task
                for result in scoring_results:
                    yield result
                scoring_done = True
                logger.info(f"[协作系统V2] 评分智能体V2完成")
            except Exception as e:
                logger.error(f"[协作系统V2] 评分智能体V2异常: {e}")
                scoring_done = True
        
        # 发送协作状态更新
        if not guidance_done or not scoring_done:
            yield {
                "type": "collaboration_status",
                "message": "双智能体V2协作进行中...",
                "guidance_status": "完成" if guidance_done else "进行中",
                "scoring_status": "完成" if scoring_done else "进行中"
            }
        
        await asyncio.sleep(0.5)  # 短暂等待


async def _execute_scoring_agent(scoring_agent, guidance_results: list, request_id: str) -> Dict[str, Any]:
    """执行评分智能体分析"""
    try:
        logger.info(f"[评分智能体] 开始执行分析")
        
        # 从创业引导智能体结果中提取假设数据
        hypothesis_layers = {}
        startup_type = "unknown"
        
        for result in guidance_results:
            if result.get("type") == "hypothesis_formation_complete":
                hypothesis_layers = result.get("data", {}).get("hypothesis_layers", {})
            elif result.get("type") == "startup_type_identified":
                startup_type = result.get("data", {}).get("startup_type", "unknown")
        
        # 构建评分参数
        parameters = {
            "hypothesis_layers": hypothesis_layers,
            "startup_type": startup_type,
            "project_stage": "early",
            "request_id": request_id
        }
        
        # 执行评分分析
        scoring_result = await scoring_agent.execute(parameters)
        
        logger.info(f"[评分智能体] 分析完成")
        return scoring_result
        
    except Exception as e:
        logger.error(f"[评分智能体] 执行失败: {e}")
        return {"success": False, "error": str(e)}


async def _execute_scoring_agent_v2(scoring_agent_v2, session_id: str, user_input: str, request_id: str) -> Dict[str, Any]:
    """执行评分智能体V2分析"""
    try:
        logger.info(f"[评分智能体V2] 开始执行分析")
        
        # 收集所有流式结果
        results = []
        async for chunk in scoring_agent_v2.chat_stream(user_input, session_id):
            results.append(chunk)
        
        # 构建结果
        scoring_result = {
            "success": True,
            "results": results,
            "session_id": session_id,
            "request_id": request_id,
            "agent_version": "v2"
        }
        
        logger.info(f"[评分智能体V2] 分析完成，共产生 {len(results)} 个结果")
        return scoring_result
        
    except Exception as e:
        logger.error(f"[评分智能体V2] 执行失败: {e}")
        return {"success": False, "error": str(e), "agent_version": "v2"}


def _generate_collaboration_summary(guidance_results: list, scoring_results: list) -> Dict[str, Any]:
    """生成协作摘要"""
    return {
        "collaboration_success": True,
        "guidance_agent": {
            "total_outputs": len(guidance_results),
            "key_insights": [r for r in guidance_results if r.get("type") in ["hypothesis_formation_complete", "validation_design_complete"]],
            "status": "completed"
        },
        "scoring_agent": {
            "total_outputs": len(scoring_results),
            "key_insights": [r for r in scoring_results if r.get("type") in ["scoring_complete", "risk_alert"]],
            "status": "completed"
        },
        "collaboration_quality": "high" if len(guidance_results) > 0 and len(scoring_results) > 0 else "medium"
    }


@router.post("/guidance", response_model=DualAgentResponse)
async def entrepreneurship_guidance_only(request: DualAgentRequest):
    """仅创业引导智能体分析接口"""
    try:
        # 生成会话和请求ID
        session_id = request.session_id or str(uuid.uuid4())
        request_id = str(uuid.uuid4())
        
        logger.info(f"[{request_id}] 开始创业引导智能体单独分析")
        
        # 导入并初始化创业引导智能体V2
        from com.startup.agents_v2.GuidanceAgentV2 import GuidanceAgentV2
        
        guidance_agent = GuidanceAgentV2()
        
        # 构建上下文
        analysis_context = {
            "project_info": {
                "description": request.project_description,
                "type": request.project_type
            },
            "request_id": request_id,
            "collaboration_mode": "guidance_only"
        }
        
        # 执行分析
        results = []
        async for chunk in guidance_agent.chat_stream(
            request.query, 
            session_id
        ):
            results.append(chunk)
        
        guidance_result = {
            "success": True,
            "results": results,
            "session_id": session_id,
            "request_id": request_id
        }
        
        logger.info(f"[{request_id}] 创业引导智能体分析完成")
        
        return DualAgentResponse(
            success=True,
            session_id=session_id,
            request_id=request_id,
            guidance_result=guidance_result,
            scoring_result=None,
            collaboration_summary=None
        )
        
    except Exception as e:
        logger.error(f"创业引导智能体分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/scoring", response_model=DualAgentResponse)
async def scoring_analysis_only(request: DualAgentRequest):
    """仅评分智能体分析接口"""
    try:
        # 强制设置为评分模式
        request.collaboration_mode = "scoring_only"
        
        # 调用协作接口
        return await dual_agent_collaboration(request)
        
    except Exception as e:
        logger.error(f"评分分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/collaboration/status/{session_id}")
async def get_collaboration_status(session_id: str):
    """获取协作状态"""
    try:
        # 使用会话管理器获取状态
        from com.startup.agents.context.ConversationContextManager import conversation_context_manager
        
        session = conversation_context_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="会话不存在")
        
        # 提取协作相关状态
        collaboration_status = {
            "session_id": session_id,
            "active_collaboration": True,  # 如果会话存在，说明正在协作
            "collaboration_mode": "dual_agent",
            "workflow_stage": "analysis",
            "current_agent": "entrepreneurship_guidance_agent",
            "completed_agents": [],
            "guidance_state": {},
            "scoring_state": {},
            "collaboration_summary": conversation_context_manager.get_session_summary(session_id),
            "last_updated": session.get("updated_at", "")
        }
        
        return collaboration_status
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取协作状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/collaboration/history/{session_id}")
async def get_collaboration_history(session_id: str):
    """获取协作历史"""
    try:
        # 使用会话管理器获取历史
        from com.startup.agents.context.ConversationContextManager import conversation_context_manager
        
        session = conversation_context_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="会话历史不存在")
        
        # 从会话中提取对话历史
        conversation_history = session.get("conversation_history", [])
        
        # 构建协作历史
        collaboration_history = []
        for entry in conversation_history:
            collaboration_history.append({
                "timestamp": entry.get("timestamp", ""),
                "role": entry.get("role", ""),
                "content": entry.get("content", ""),
                "agent": entry.get("agent", ""),
                "metadata": entry.get("metadata", {})
            })
        
        return {
            "session_id": session_id,
            "history": collaboration_history,
            "total_entries": len(collaboration_history)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取协作历史失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/collaboration/{session_id}")
async def clear_collaboration_session(session_id: str):
    """清除协作会话"""
    try:
        # 使用会话管理器清除会话
        from com.startup.agents.context.ConversationContextManager import conversation_context_manager
        
        success = conversation_context_manager.clear_session(session_id)
        
        return {
            "success": success,
            "message": f"会话 {session_id} {'已清除' if success else '不存在或清除失败'}",
            "session_id": session_id
        }
        
    except Exception as e:
        logger.error(f"清除协作会话失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# 健康检查
@router.post("/clarification/stream")
async def process_clarification_stream(request: DualAgentRequest):
    """处理澄清回应的流式接口 - 利用会话管理组件"""
    try:
        # 生成会话和请求ID
        session_id = request.session_id or str(uuid.uuid4())
        request_id = str(uuid.uuid4())
        
        logger.info(f"[{request_id}] 开始处理澄清回应，会话ID: {session_id}")
        
        async def generate_clarification_stream():
            try:
                # 导入会话管理组件
                from com.startup.agents.context.ConversationContextManager import conversation_context_manager
                from com.startup.agents_v2.GuidanceAgentV2 import GuidanceAgentV2
                
                # 获取会话信息
                session = conversation_context_manager.get_session(session_id)
                if not session:
                    # 如果会话不存在，创建新会话
                    original_query = request.project_description or request.query
                    session = conversation_context_manager.create_session(
                        session_id, original_query, request.project_description, request.project_type
                    )
                    logger.info(f"[{request_id}] 创建新会话: {session_id}")
                else:
                    logger.info(f"[{request_id}] 使用现有会话: {session_id}")
                
                # 获取原始查询
                original_query = session.get("user_query", "") or session.get("project_description", "")
                clarification_response = request.query
                
                # 构建上下文
                context = {
                    "project_info": {
                        "description": session.get("project_description", ""),
                        "type": session.get("project_type", "")
                    },
                    "session_data": session
                }
                
                # 发送开始处理事件
                yield f"data: {json.dumps({'type': 'clarification_processing_start', 'message': '🔄 基于会话历史处理澄清回应...', 'session_id': session_id, 'request_id': request_id, 'original_query_preview': original_query[:100] + '...' if len(original_query) > 100 else original_query}, ensure_ascii=False)}\n\n"
                
                # 创建智能体实例
                guidance_agent = GuidanceAgentV2()
                
                # 处理澄清回应 - 使用chat_stream方法
                # 将澄清回应作为新的用户输入进行分析
                async for chunk in guidance_agent.chat_stream(
                    clarification_response, 
                    session_id
                ):
                    # 添加协作相关信息
                    chunk["collaboration_mode"] = request.collaboration_mode
                    chunk["session_id"] = session_id
                    chunk["request_id"] = request_id
                    
                    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
                
                # 发送完成事件
                yield f"data: {json.dumps({'type': 'clarification_complete', 'message': '✅ 基于累积上下文的澄清处理完成', 'session_id': session_id, 'request_id': request_id, 'session_summary': conversation_context_manager.get_session_summary(session_id)}, ensure_ascii=False)}\n\n"
                
                logger.info(f"[{request_id}] 澄清回应处理完成，会话已更新")
                
            except Exception as e:
                logger.error(f"[{request_id}] 澄清回应处理失败: {e}")
                yield f"data: {json.dumps({'type': 'error', 'error': str(e), 'session_id': session_id, 'request_id': request_id}, ensure_ascii=False)}\n\n"
        
        return StreamingResponse(
            generate_clarification_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream; charset=utf-8",
                "X-Accel-Buffering": "no"
            }
        )
        
    except Exception as e:
        logger.error(f"澄清回应处理初始化失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/scoring/report")
async def generate_scoring_report(request: DualAgentRequest):
    """生成评分报告接口"""
    try:
        # 生成请求ID
        request_id = f"scoring_report_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        session_id = request.session_id or f"scoring_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        
        logger.info(f"[{request_id}] 收到评分报告生成请求，会话ID: {session_id}")
        
        # 初始化评分智能体
        from com.startup.agents_v2.ScoringAgentV2 import ScoringAgentV2
        scoring_agent = ScoringAgentV2()
        
        # 检查对话准备状态
        readiness_check = scoring_agent.check_conversation_readiness(session_id)
        if not readiness_check.get("ready", False):
                    return DualAgentResponse(
            success=False,
            session_id=session_id,
            request_id=request_id,
            error=readiness_check.get("message", "对话内容不足")
        )
        
        # 流式响应生成器
        async def generate_report_stream():
            try:
                yield f"data: {json.dumps({'type': 'report_init', 'message': '开始生成评分报告...', 'session_id': session_id, 'request_id': request_id}, ensure_ascii=False)}\n\n"
                
                async for event in scoring_agent.generate_scoring_report(
                    session_id=session_id,
                    report_format="html"
                ):
                    event["request_id"] = request_id
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                logger.error(f"[{request_id}] 评分报告生成错误: {e}")
                error_event = {
                    "type": "error",
                    "error": str(e),
                    "session_id": session_id,
                    "request_id": request_id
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
            }
        )
        
    except Exception as e:
        logger.error(f"评分报告生成接口失败: {e}")
        return DualAgentResponse(
            success=False,
            session_id=session_id,
            request_id=request_id,
            error=str(e)
        )


@router.get("/scoring/report/check/{session_id}")
async def check_scoring_report_readiness(session_id: str):
    """检查评分报告生成准备状态"""
    try:
        # 初始化评分智能体
        from com.startup.agents_v2.ScoringAgentV2 import ScoringAgentV2
        scoring_agent = ScoringAgentV2()
        
        readiness_check = scoring_agent.check_conversation_readiness(session_id)
        
        return {
            "success": True,
            "data": readiness_check,
            "session_id": session_id
        }
    except Exception as e:
        logger.error(f"检查评分报告准备状态失败: {e}")
        return {
            "success": False,
            "error": str(e),
            "session_id": session_id
        }


@router.get("/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": "dual_agent_collaboration",
        "version": "1.0.0",
        "timestamp": str(uuid.uuid4())
    }