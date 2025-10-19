#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG数据模型定义
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class DocumentType(str, Enum):
    """文档类型枚举"""
    TEXT = "text"
    PDF = "pdf"
    DOCX = "docx"
    MARKDOWN = "markdown"
    HTML = "html"
    JSON = "json"


class KnowledgeCategory(str, Enum):
    """知识分类枚举"""
    STARTUP_GUIDANCE = "startup_guidance"  # 创业指导
    MARKET_ANALYSIS = "market_analysis"    # 市场分析
    BUSINESS_MODEL = "business_model"      # 商业模式
    RISK_ASSESSMENT = "risk_assessment"    # 风险评估
    VALIDATION_METHOD = "validation_method" # 验证方法
    FUNDING_POLICY = "funding_policy"      # 资金政策
    STUDENT_POLICY = "student_policy"      # 学生政策
    LIFECYCLE_POLICY = "lifecycle_policy"  # 生命周期政策
    GENERAL = "general"                    # 通用知识


class DocumentMetadata(BaseModel):
    """文档元数据"""
    title: Optional[str] = None
    author: Optional[str] = None
    source: Optional[str] = None
    category: KnowledgeCategory = KnowledgeCategory.GENERAL
    tags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    language: str = "zh"
    priority: int = Field(default=1, ge=1, le=10)  # 优先级1-10


class DocumentChunk(BaseModel):
    """文档分块"""
    chunk_id: str
    document_id: str
    content: str
    metadata: DocumentMetadata
    chunk_index: int
    chunk_size: int
    overlap_size: int = 0


class AddDocumentRequest(BaseModel):
    """添加文档请求"""
    content: str = Field(..., min_length=1, description="文档内容")
    document_type: DocumentType = DocumentType.TEXT
    metadata: Optional[DocumentMetadata] = None
    chunk_size: int = Field(default=1000, ge=100, le=4000)
    chunk_overlap: int = Field(default=200, ge=0, le=1000)


class SearchRequest(BaseModel):
    """搜索请求"""
    query: str = Field(..., min_length=1, description="搜索查询")
    top_k: int = Field(default=5, ge=1, le=20, description="返回结果数量")
    category_filter: Optional[KnowledgeCategory] = None
    min_score: float = Field(default=0.0, ge=0.0, le=1.0, description="最小相似度分数")
    include_metadata: bool = Field(default=True, description="是否包含元数据")


class SearchResult(BaseModel):
    """搜索结果"""
    chunk_id: str
    document_id: str
    content: str
    score: float
    metadata: Optional[DocumentMetadata] = None
    chunk_index: int


class SearchResponse(BaseModel):
    """搜索响应"""
    query: str
    results: List[SearchResult]
    total_results: int
    search_time_ms: float
    timestamp: datetime = Field(default_factory=datetime.now)


class DocumentInfo(BaseModel):
    """文档信息"""
    document_id: str
    metadata: DocumentMetadata
    chunk_count: int
    total_size: int
    created_at: datetime
    updated_at: datetime


class RAGStatus(BaseModel):
    """RAG引擎状态"""
    status: str
    total_documents: int
    total_chunks: int
    index_size: int
    last_updated: Optional[datetime] = None
    categories: Dict[str, int] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)


class BatchAddRequest(BaseModel):
    """批量添加文档请求"""
    documents: List[AddDocumentRequest]
    batch_id: Optional[str] = None


class BatchAddResponse(BaseModel):
    """批量添加响应"""
    batch_id: str
    total_documents: int
    successful: int
    failed: int
    errors: List[Dict[str, Any]] = Field(default_factory=list)
    processing_time_ms: float


class DeleteDocumentRequest(BaseModel):
    """删除文档请求"""
    document_id: str


class UpdateDocumentRequest(BaseModel):
    """更新文档请求"""
    document_id: str
    content: Optional[str] = None
    metadata: Optional[DocumentMetadata] = None
    chunk_size: Optional[int] = None
    chunk_overlap: Optional[int] = None


class RAGConfig(BaseModel):
    """RAG配置"""
    embedding_model: str = "all-MiniLM-L6-v2"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    max_documents: int = 10000
    max_chunk_size: int = 4000
    similarity_threshold: float = 0.1  # 降低阈值以获取更多相关结果
    storage_path: str = "./storage"