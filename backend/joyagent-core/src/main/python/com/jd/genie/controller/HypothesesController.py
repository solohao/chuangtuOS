#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
四层假设状态API - FastAPI版本
提供假设驱动系统的REST API接口
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, cast
import json
from datetime import datetime

# 尝试导入loguru，如果失败则使用标准logging
try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

# 导入假设驱动相关组件
import sys
import os
from pathlib import Path

# 确保可以导入项目内的模块
current_dir = Path(__file__).parent
python_src_dir = current_dir.parent.parent.parent
sys.path.insert(0, str(python_src_dir))

from com.startup.agents.context.ConversationContextManager import ConversationContextManager
from com.startup.agents.extractors.InformationFusionEngine import InformationFusionEngine
from com.jd.genie.service.ChatSessionService import ChatSessionService

# 创建路由器
router = APIRouter()

# 全局组件实例
context_manager = ConversationContextManager()
fusion_engine = InformationFusionEngine()
session_service = ChatSessionService()  # 添加会话持久化服务

# Pydantic模型
class HypothesesProcessRequest(BaseModel):
    session_id: str
    user_input: str
    existing_hypotheses: Optional[Dict[str, Any]] = {}

class HypothesesResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    session_id: Optional[str] = None

@router.get("/api/hypotheses/state/{session_id}")
async def get_hypotheses_state(session_id: str):
    """
    获取会话的实时假设状态
    """
    logger.info(f"[假设API] 开始处理获取假设状态请求: {session_id}")
    
    try:
        # 从上下文管理器获取会话信息
        logger.info(f"[假设API] 尝试获取会话: {session_id}")
        session = context_manager.get_session(session_id)
        logger.info(f"[假设API] 会话查询结果: {session is not None}")
        
        if not session:
            logger.info(f"[假设API] 内存中会话不存在，尝试从持久化存储恢复: {session_id}")
            
            # 尝试从持久化存储恢复会话
            persistent_session = session_service.get_session(session_id)
            if persistent_session and isinstance(persistent_session, dict) and persistent_session.get('type') == 'hypotheses_session':
                logger.info(f"[假设API] 从持久化存储恢复会话: {session_id}")
                # 恢复到内存中的ConversationContextManager
                session = context_manager.create_session(
                    session_id=session_id,
                    user_query="",
                    project_description=""
                )
                # 恢复假设状态数据 - 类型已通过isinstance检查确认
                # type: ignore 用于抑制Pylance的误报
                confidence_scores = persistent_session.get('confidence_scores') or {}  # type: ignore
                hypotheses_state = persistent_session.get('hypotheses_state') or {}  # type: ignore
                keywords = persistent_session.get('keywords') or []  # type: ignore
                created_at = persistent_session.get('created_at') or datetime.now().isoformat()  # type: ignore
                
                context_manager.update_session(session_id, {
                    'startup_hypotheses': hypotheses_state,
                    'hypothesis_keywords': keywords,
                    'hypothesis_confidence': confidence_scores.get('extraction_confidence', 0.0),
                    'hypothesis_completeness': confidence_scores.get('hypothesis_completeness', 0.0),
                    'hypothesis_consistency': confidence_scores.get('consistency_score', 0.0),
                    'created_at': created_at
                })
                session = context_manager.get_session(session_id)  # 重新获取更新后的会话
                logger.info(f"[假设API] 会话恢复成功，假设数量: {len(hypotheses_state)}")
            else:
                logger.info(f"[假设API] 持久化存储中也无会话，创建新会话: {session_id}")
                # 如果持久化存储中也没有，创建一个新的会话
                session = context_manager.create_session(
                    session_id=session_id,
                    user_query="",
                    project_description=""
                )
                logger.info(f"[假设API] 新会话创建结果: {session is not None}")
        
        # 获取假设状态
        hypotheses_state = session.get('startup_hypotheses', {})
        keywords = session.get('hypothesis_keywords', [])
        confidence = session.get('hypothesis_confidence', 0.0)
        completeness = session.get('hypothesis_completeness', 0.0)
        consistency = session.get('hypothesis_consistency', 0.0)
        
        response_data = {
            'updated_hypotheses': hypotheses_state,
            'extracted_keywords': keywords,
            'confidence_scores': {
                'extraction_confidence': confidence,
                'hypothesis_completeness': completeness,
                'consistency_score': consistency
            },
            'processing_timestamp': session.get('updated_at', datetime.now().isoformat())
        }
        
        logger.info(f"[假设API] 获取假设状态成功: {session_id}, 假设数量: {len(hypotheses_state)}")
        
        # 持久化会话数据到文件
        try:
            # 构建完整的会话数据
            persistent_session_data = {
                "session_id": session_id,
                "type": "hypotheses_session",
                "hypotheses_state": hypotheses_state,
                "keywords": keywords,
                "confidence_scores": {
                    "extraction_confidence": confidence,
                    "hypothesis_completeness": completeness,
                    "consistency_score": consistency
                },
                "messages": [],  # 假设状态不需要消息历史
                "created_at": session.get('created_at', datetime.now().isoformat()),
                "updated_at": datetime.now().isoformat(),
                "last_accessed": datetime.now().isoformat()
            }
            
            # 同步到持久化存储
            session_service.sync_session(session_id, persistent_session_data)
            logger.info(f"[假设API] 会话持久化成功: {session_id}")
        except Exception as e:
            logger.warning(f"[假设API] 会话持久化失败: {session_id}, 错误: {e}")
        
        return {
            'success': True,
            'data': response_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[假设API] 获取假设状态失败: {session_id}, 错误: {e}")
        logger.error(f"[假设API] 错误详情: {type(e).__name__}: {str(e)}")
        import traceback
        logger.error(f"[假设API] 堆栈跟踪: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail={
                'success': False,
                'error': str(e),
                'session_id': session_id
            }
        )

@router.post("/api/hypotheses/process")
async def process_conversation_for_hypotheses(request: HypothesesProcessRequest):
    """
    处理对话并更新假设状态
    """
    try:
        session_id = request.session_id
        user_input = request.user_input
        existing_hypotheses = request.existing_hypotheses
        
        if not session_id or not user_input:
            raise HTTPException(
                status_code=400,
                detail={
                    'success': False,
                    'error': '缺少必要参数: session_id 或 user_input'
                }
            )
        
        # 确保会话存在
        session = context_manager.get_session(session_id)
        if not session:
            # 创建新会话
            session = context_manager.create_session(
                session_id=session_id,
                user_query=user_input,
                project_description=user_input
            )
        
        # 使用融合引擎处理对话（异步调用）
        result = await fusion_engine.process_conversation_for_hypotheses(
            user_input, existing_hypotheses
        )
        
        if result:
            # 更新会话中的假设状态
            context_manager.update_session(session_id, {
                'startup_hypotheses': result.get('updated_hypotheses', {}),
                'hypothesis_keywords': result.get('extracted_keywords', []),
                'hypothesis_confidence': result.get('confidence_scores', {}).get('extraction_confidence', 0.0),
                'hypothesis_completeness': result.get('confidence_scores', {}).get('hypothesis_completeness', 0.0),
                'hypothesis_consistency': result.get('confidence_scores', {}).get('consistency_score', 0.0)
            })
            
            logger.info(f"处理对话假设成功: {session_id}, 关键词数量: {len(result.get('extracted_keywords', []))}")
            
            # 持久化更新后的会话数据
            try:
                updated_session = context_manager.get_session(session_id)
                if updated_session:
                    persistent_session_data = {
                        "session_id": session_id,
                        "type": "hypotheses_session",
                        "hypotheses_state": result.get('updated_hypotheses', {}),
                        "keywords": result.get('extracted_keywords', []),
                        "confidence_scores": result.get('confidence_scores', {}),
                        "processing_result": result,  # 保存完整的处理结果
                        "messages": [],
                        "created_at": updated_session.get('created_at', datetime.now().isoformat()),
                        "updated_at": datetime.now().isoformat(),
                        "last_processed": datetime.now().isoformat()
                    }
                    session_service.sync_session(session_id, persistent_session_data)
                    logger.info(f"[假设API] 处理结果持久化成功: {session_id}")
            except Exception as e:
                logger.warning(f"[假设API] 处理结果持久化失败: {session_id}, 错误: {e}")
            
            return {
                'success': True,
                'data': result
            }
        else:
            raise HTTPException(
                status_code=500,
                detail={
                    'success': False,
                    'error': '假设处理失败'
                }
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"处理对话假设失败: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                'success': False,
                'error': str(e)
            }
        )

@router.get("/api/hypotheses/history/{session_id}")
async def get_hypotheses_history(session_id: str):
    """
    获取假设演进历史
    """
    try:
        session = context_manager.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=404,
                detail={
                    'success': False,
                    'error': '会话不存在',
                    'session_id': session_id
                }
            )
        
        # 获取历史记录
        history = session.get('hypothesis_history', [])
        
        logger.info(f"获取假设历史成功: {session_id}, 历史记录数量: {len(history)}")
        
        return {
            'success': True,
            'data': {
                'session_id': session_id,
                'history': history,
                'total_count': len(history)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取假设历史失败: {session_id}, 错误: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                'success': False,
                'error': str(e),
                'session_id': session_id
            }
        )

@router.post("/api/hypotheses/reset/{session_id}")
async def reset_hypotheses_state(session_id: str):
    """
    重置会话假设状态
    """
    try:
        session = context_manager.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=404,
                detail={
                    'success': False,
                    'error': '会话不存在',
                    'session_id': session_id
                }
            )
        
        # 重置假设状态
        context_manager.update_session(session_id, {
            'startup_hypotheses': {},
            'hypothesis_keywords': [],
            'hypothesis_confidence': 0.0,
            'hypothesis_completeness': 0.0,
            'hypothesis_consistency': 0.0,
            'hypothesis_history': []
        })
        
        logger.info(f"重置假设状态成功: {session_id}")
        
        return {
            'success': True,
            'data': {
                'session_id': session_id,
                'message': '假设状态已重置'
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"重置假设状态失败: {session_id}, 错误: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                'success': False,
                'error': str(e),
                'session_id': session_id
            }
        )

@router.get("/api/hypotheses/stats")
async def get_hypotheses_stats():
    """
    获取假设系统统计信息
    """
    try:
        # 这里可以添加统计信息的逻辑
        stats = {
            'total_sessions': 0,
            'active_sessions': 0,
            'total_hypotheses': 0,
            'average_confidence': 0.0
        }
        
        logger.info("获取假设统计信息成功")
        
        return {
            'success': True,
            'data': stats
        }
        
    except Exception as e:
        logger.error(f"获取假设统计信息失败: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                'success': False,
                'error': str(e)
            }
        ) 