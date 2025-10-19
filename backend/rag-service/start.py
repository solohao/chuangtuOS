#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG服务启动脚本
"""

import sys
import os
import asyncio
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from loguru import logger
from config import config


def setup_logging():
    """设置日志配置"""
    # 移除默认处理器
    logger.remove()
    
    # 控制台输出
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=config.log_level,
        colorize=True
    )
    
    # 文件输出（如果配置了）
    if config.log_file:
        log_dir = Path(config.log_file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        logger.add(
            config.log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=config.log_level,
            rotation="1 day",
            retention="7 days",
            compression="zip"
        )


def setup_directories():
    """设置必要的目录"""
    directories = [
        config.storage_path,
        config.chroma_db_path,
        f"{config.storage_path}/uploads",
        f"{config.storage_path}/temp"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"📁 目录已创建: {directory}")


async def check_dependencies():
    """检查依赖项"""
    try:
        import chromadb
        import sentence_transformers
        import fastapi
        import uvicorn
        logger.info("✅ 所有依赖项检查通过")
        return True
    except ImportError as e:
        logger.error(f"❌ 缺少依赖项: {e}")
        logger.error("请运行: pip install -r requirements.txt")
        return False


async def initialize_services():
    """初始化服务"""
    try:
        from services.rag_engine import rag_engine
        
        logger.info("🚀 初始化RAG引擎...")
        await rag_engine.initialize()
        logger.info("✅ RAG引擎初始化完成")
        
        return True
    except Exception as e:
        logger.error(f"❌ 服务初始化失败: {e}")
        return False


def main():
    """主函数"""
    logger.info("🎯 启动RAG知识服务...")
    
    # 设置日志
    setup_logging()
    
    # 设置目录
    setup_directories()
    
    # 检查依赖
    if not asyncio.run(check_dependencies()):
        sys.exit(1)
    
    # 显示配置信息
    logger.info(f"📊 服务配置:")
    logger.info(f"  - 主机: {config.host}:{config.port}")
    logger.info(f"  - 调试模式: {config.debug}")
    logger.info(f"  - 嵌入模型: {config.embedding_model}")
    logger.info(f"  - 存储路径: {config.storage_path}")
    logger.info(f"  - 分块大小: {config.default_chunk_size}")
    logger.info(f"  - 重叠大小: {config.default_chunk_overlap}")
    
    # 启动服务
    try:
        import uvicorn
        from main import app
        
        uvicorn.run(
            app,
            host=config.host,
            port=config.port,
            reload=config.debug,
            log_level=config.log_level.lower(),
            access_log=True
        )
    except KeyboardInterrupt:
        logger.info("👋 服务已停止")
    except Exception as e:
        logger.error(f"❌ 服务启动失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()