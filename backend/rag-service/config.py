#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG服务配置管理
"""

import os
from typing import Optional
from pydantic import BaseModel
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class RAGServiceConfig(BaseModel):
    """RAG服务配置"""
    
    # 服务配置
    host: str = os.getenv("RAG_SERVICE_HOST", "0.0.0.0")
    port: int = int(os.getenv("RAG_SERVICE_PORT", "1603"))
    debug: bool = os.getenv("RAG_SERVICE_DEBUG", "false").lower() == "true"
    
    # 嵌入模型配置
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    embedding_device: str = os.getenv("EMBEDDING_DEVICE", "cpu")
    
    # 存储配置
    storage_path: str = os.getenv("STORAGE_PATH", "./storage")
    chroma_db_path: str = os.getenv("CHROMA_DB_PATH", "./storage/chroma")
    
    # 文档处理配置
    default_chunk_size: int = int(os.getenv("DEFAULT_CHUNK_SIZE", "1000"))
    default_chunk_overlap: int = int(os.getenv("DEFAULT_CHUNK_OVERLAP", "200"))
    max_chunk_size: int = int(os.getenv("MAX_CHUNK_SIZE", "4000"))
    max_documents: int = int(os.getenv("MAX_DOCUMENTS", "10000"))
    
    # 搜索配置
    default_top_k: int = int(os.getenv("DEFAULT_TOP_K", "5"))
    similarity_threshold: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.3"))
    min_score: float = float(os.getenv("MIN_SCORE", "0.0"))
    
    # 日志配置
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: Optional[str] = os.getenv("LOG_FILE")
    
    # OpenAI配置
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    openai_embedding_model: str = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-ada-002")
    
    # 性能配置
    batch_size: int = int(os.getenv("BATCH_SIZE", "32"))
    max_concurrent_requests: int = int(os.getenv("MAX_CONCURRENT_REQUESTS", "10"))
    request_timeout: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
    
    # 安全配置
    allowed_origins: str = os.getenv("ALLOWED_ORIGINS", "*")
    allowed_methods: str = os.getenv("ALLOWED_METHODS", "GET,POST,PUT,DELETE")
    allowed_headers: str = os.getenv("ALLOWED_HEADERS", "*")


# 全局配置实例
config = RAGServiceConfig()