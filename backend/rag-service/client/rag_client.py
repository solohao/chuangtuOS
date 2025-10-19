#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG服务客户端SDK
供其他服务调用RAG知识库
"""

import httpx
import asyncio
import os
from typing import List, Dict, Any, Optional
from loguru import logger


class RAGClient:
    """RAG服务客户端"""
    
    def __init__(self, base_url: str = None, timeout: int = 120):
        if base_url is None:
            base_url = os.getenv('RAG_SERVICE_URL', 'http://localhost:1603')
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.client = None
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.client = httpx.AsyncClient(timeout=self.timeout)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.client:
            await self.client.aclose()
    
    async def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送HTTP请求"""
        if not self.client:
            self.client = httpx.AsyncClient(timeout=self.timeout)
        
        url = f"{self.base_url}/api/v1{endpoint}"
        
        try:
            response = await self.client.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"❌ RAG客户端请求失败: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ RAG客户端未知错误: {e}")
            raise
    
    async def add_document(
        self, 
        content: str, 
        title: Optional[str] = None,
        category: str = "general",
        source: Optional[str] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> Dict[str, Any]:
        """
        添加文档到知识库
        
        Args:
            content: 文档内容
            title: 文档标题
            category: 知识分类
            source: 文档来源
            chunk_size: 分块大小
            chunk_overlap: 重叠大小
            
        Returns:
            添加结果
        """
        # 构建符合AddDocumentRequest模型的请求数据
        request_data = {
            "content": content,
            "document_type": "text",
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap
        }
        
        # 构建元数据对象
        metadata = {
            "category": category,  # 这里直接使用字符串，API会转换为枚举
            "language": "zh"
        }
        
        if title:
            metadata["title"] = title
        if source:
            metadata["source"] = source
            
        request_data["metadata"] = metadata
        
        return await self._request("POST", "/documents", json=request_data)
    
    async def search(
        self, 
        query: str, 
        top_k: int = 5,
        category_filter: Optional[str] = None,
        min_score: float = 0.0,
        include_metadata: bool = True
    ) -> Dict[str, Any]:
        """
        搜索知识库
        
        Args:
            query: 搜索查询
            top_k: 返回结果数量
            category_filter: 分类过滤
            min_score: 最小相似度分数
            include_metadata: 是否包含元数据
            
        Returns:
            搜索结果
        """
        request_data = {
            "query": query,
            "top_k": top_k,
            "min_score": min_score,
            "include_metadata": include_metadata
        }
        
        if category_filter:
            request_data["category_filter"] = category_filter
        
        return await self._request("POST", "/search", json=request_data)
    
    async def search_simple(self, query: str, top_k: int = 5) -> List[str]:
        """
        简单搜索，只返回文本内容
        
        Args:
            query: 搜索查询
            top_k: 返回结果数量
            
        Returns:
            文本内容列表
        """
        result = await self.search(query, top_k=top_k, include_metadata=False)
        
        if result.get("results"):
            return [item["content"] for item in result["results"]]
        else:
            return []
    
    async def search_enhanced(
        self, 
        query: str, 
        top_k: int = 5,
        category_filter: Optional[str] = None,
        generate_answer: bool = False
    ) -> Dict[str, Any]:
        """
        使用GLM4.5增强的搜索
        
        Args:
            query: 搜索查询
            top_k: 返回结果数量
            category_filter: 分类过滤
            generate_answer: 是否生成答案
            
        Returns:
            增强的搜索结果
        """
        params = {
            "query": query,
            "top_k": top_k,
            "generate_answer": generate_answer
        }
        
        if category_filter:
            params["category_filter"] = category_filter
        
        return await self._request("POST", "/search/enhanced", params=params)
    
    async def generate_answer(
        self, 
        query: str, 
        top_k: int = 5,
        category_filter: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        基于查询生成答案
        
        Args:
            query: 用户查询
            top_k: 检索文档数量
            category_filter: 分类过滤
            
        Returns:
            生成的答案
        """
        params = {
            "query": query,
            "top_k": top_k
        }
        
        if category_filter:
            params["category_filter"] = category_filter
        
        return await self._request("POST", "/generate/answer", params=params)
    
    async def search_with_llm(
        self, 
        query: str, 
        top_k: int = 5,
        category_filter: Optional[str] = None,
        generate_answer: bool = False
    ) -> Dict[str, Any]:
        """
        使用LLM增强的搜索（别名方法）
        
        Args:
            query: 搜索查询
            top_k: 返回结果数量
            category_filter: 分类过滤
            generate_answer: 是否生成答案
            
        Returns:
            增强的搜索结果
        """
        return await self.search_enhanced(
            query=query,
            top_k=top_k,
            category_filter=category_filter,
            generate_answer=generate_answer
        )
    
    async def get_context(self, query: str, max_length: int = 2000) -> str:
        """
        获取查询相关的上下文文本
        
        Args:
            query: 查询内容
            max_length: 最大长度
            
        Returns:
            合并的上下文文本
        """
        results = await self.search_simple(query, top_k=10)
        
        context = ""
        for text in results:
            if len(context) + len(text) + 2 <= max_length:
                context += text + "\n\n"
            else:
                # 截断最后一个文本以适应长度限制
                remaining = max_length - len(context) - 2
                if remaining > 100:  # 至少保留100字符
                    context += text[:remaining] + "..."
                break
        
        return context.strip()
    
    async def delete_document(self, document_id: str) -> Dict[str, Any]:
        """
        删除文档
        
        Args:
            document_id: 文档ID
            
        Returns:
            删除结果
        """
        return await self._request("DELETE", f"/documents/{document_id}")
    
    async def get_status(self) -> Dict[str, Any]:
        """
        获取RAG服务状态
        
        Returns:
            状态信息
        """
        return await self._request("GET", "/status")
    
    async def list_documents(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """
        列出所有文档
        
        Args:
            limit: 限制数量
            offset: 偏移量
            
        Returns:
            文档列表
        """
        params = {"limit": limit, "offset": offset}
        return await self._request("GET", "/documents", params=params)
    
    async def health_check(self) -> bool:
        """
        健康检查
        
        Returns:
            是否健康
        """
        try:
            result = await self._request("GET", "/health")
            return result.get("status") == "healthy"
        except:
            return False
    
    async def batch_add_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        批量添加文档
        
        Args:
            documents: 文档列表，每个文档包含content等字段
            
        Returns:
            批量添加结果
        """
        request_data = {"documents": documents}
        return await self._request("POST", "/documents/batch", json=request_data)
    
    async def close(self):
        """关闭客户端连接"""
        if self.client:
            await self.client.aclose()
            self.client = None


# 便捷函数
async def quick_search(query: str, base_url: str = None) -> List[str]:
    if base_url is None:
        base_url = os.getenv('RAG_SERVICE_URL', 'http://localhost:1603')
    """
    快速搜索函数
    
    Args:
        query: 搜索查询
        base_url: RAG服务地址
        
    Returns:
        搜索结果文本列表
    """
    async with RAGClient(base_url) as client:
        return await client.search_simple(query)


async def quick_add_document(
    content: str, 
    title: Optional[str] = None,
    base_url: str = None
) -> Dict[str, Any]:
    if base_url is None:
        base_url = os.getenv('RAG_SERVICE_URL', 'http://localhost:1603')
    """
    快速添加文档函数
    
    Args:
        content: 文档内容
        title: 文档标题
        base_url: RAG服务地址
        
    Returns:
        添加结果
    """
    async with RAGClient(base_url) as client:
        return await client.add_document(content, title=title)


# 同步版本的客户端（为了兼容性）
class RAGClientSync:
    """RAG服务同步客户端"""
    
    def __init__(self, base_url: str = None, timeout: int = 30):
        if base_url is None:
            base_url = os.getenv('RAG_SERVICE_URL', 'http://localhost:1603')
        self.async_client = RAGClient(base_url, timeout)
    
    def search(self, query: str, top_k: int = 5) -> List[str]:
        """同步搜索"""
        return asyncio.run(self.async_client.search_simple(query, top_k))
    
    def add_document(self, content: str, title: Optional[str] = None) -> Dict[str, Any]:
        """同步添加文档"""
        return asyncio.run(self.async_client.add_document(content, title=title))
    
    def get_context(self, query: str, max_length: int = 2000) -> str:
        """同步获取上下文"""
        return asyncio.run(self.async_client.get_context(query, max_length))
    
    def search_enhanced(self, query: str, generate_answer: bool = False) -> Dict[str, Any]:
        """同步增强搜索"""
        return asyncio.run(self.async_client.search_enhanced(query, generate_answer=generate_answer))
    
    def generate_answer(self, query: str) -> Dict[str, Any]:
        """同步生成答案"""
        return asyncio.run(self.async_client.generate_answer(query))
    
    def health_check(self) -> bool:
        """同步健康检查"""
        return asyncio.run(self.async_client.health_check())