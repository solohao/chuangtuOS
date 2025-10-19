#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG知识服务 - 主入口
轻量级RAG微服务，为智能体提供知识检索支持
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 加载环境变量配置
project_root = Path(__file__).parent.parent.parent
env_files = [
    project_root / ".env",  # 使用根目录下的.env文件（由配置构建脚本生成）
]

for env_file in env_files:
    if env_file.exists():
        logger.info(f"📄 加载配置文件: {env_file}")
        load_dotenv(env_file, override=True)
        break

# 验证ModelScope配置
modelscope_token = os.getenv("MODELSCOPE_ACCESS_TOKEN")
if modelscope_token and modelscope_token != "your_modelscope_api_key_here":
    logger.info(f"✅ ModelScope API Token已配置")
else:
    logger.warning("⚠️ ModelScope API Token未配置或使用默认值")

# 在导入服务之前确保环境变量已加载
from api.rag_api import router
from services.rag_engine import rag_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    logger.info("🚀 RAG知识服务启动中...")
    await rag_engine.initialize()
    logger.info("✅ RAG引擎初始化完成")
    
    yield
    
    # 关闭时清理
    logger.info("🔄 RAG知识服务关闭中...")
    await rag_engine.cleanup()
    logger.info("✅ RAG服务已关闭")


# 创建FastAPI应用
app = FastAPI(
    title="RAG Knowledge Service",
    description="轻量级RAG知识检索服务，为智能体提供知识库支持",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(router, prefix="/api/v1", tags=["RAG"])


@app.get("/")
async def root():
    """根路径健康检查"""
    return {
        "service": "RAG Knowledge Service",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查接口"""
    engine_status = await rag_engine.get_status()
    return {
        "status": "healthy",
        "engine": engine_status,
        "timestamp": engine_status.timestamp
    }


if __name__ == "__main__":
    # 配置日志
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    
    logger.info("🎯 启动RAG知识服务...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=1603,
        reload=True,
        log_level="info"
    )