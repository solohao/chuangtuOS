#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG API接口
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Body, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
import json
from loguru import logger

from models.rag_models import (
    AddDocumentRequest, SearchRequest, SearchResponse,
    BatchAddRequest, BatchAddResponse, DeleteDocumentRequest,
    UpdateDocumentRequest, RAGStatus, DocumentInfo,
    DocumentType, KnowledgeCategory
)
from services.rag_engine import rag_engine
from services.llm_service import rag_llm_service

router = APIRouter()


@router.post("/documents", response_model=dict)
async def add_document(request: AddDocumentRequest):
    """
    添加单个文档到知识库
    
    Args:
        request: 添加文档请求
        
    Returns:
        添加结果
    """
    try:
        result = await rag_engine.add_document(request)
        
        if result.get("success", False):
            return JSONResponse(
                status_code=200,
                content=result
            )
        else:
            return JSONResponse(
                status_code=400,
                content={
                    "error": result.get("error", "添加文档失败"),
                    "details": result
                }
            )
            
    except Exception as e:
        logger.error(f"❌ API添加文档失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    category: str = Form(default="general"),
    title: Optional[str] = Form(default=None),
    chunk_size: int = Form(default=1000),
    chunk_overlap: int = Form(default=200)
):
    """
    上传文件并添加到知识库
    
    Args:
        file: 上传的文件
        category: 知识分类
        title: 文档标题
        chunk_size: 分块大小
        chunk_overlap: 重叠大小
        
    Returns:
        添加结果
    """
    try:
        # 读取文件内容
        content = await file.read()
        
        # 根据文件类型处理内容
        if file.content_type == "text/plain":
            text_content = content.decode("utf-8")
            doc_type = DocumentType.TEXT
        elif file.content_type == "application/pdf":
            # 这里可以添加PDF解析逻辑
            text_content = content.decode("utf-8", errors="ignore")
            doc_type = DocumentType.PDF
        else:
            text_content = content.decode("utf-8", errors="ignore")
            doc_type = DocumentType.TEXT
        
        # 构建请求
        from models.rag_models import DocumentMetadata
        metadata = DocumentMetadata(
            title=title or file.filename,
            source=file.filename,
            category=KnowledgeCategory(category)
        )
        
        request = AddDocumentRequest(
            content=text_content,
            document_type=doc_type,
            metadata=metadata,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        
        result = await rag_engine.add_document(request)
        
        if result.get("success", False):
            return JSONResponse(
                status_code=200,
                content={
                    **result,
                    "filename": file.filename,
                    "file_size": len(content)
                }
            )
        else:
            return JSONResponse(
                status_code=400,
                content={
                    "error": result.get("error", "上传文档失败"),
                    "filename": file.filename
                }
            )
            
    except Exception as e:
        logger.error(f"❌ API上传文档失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=SearchResponse)
async def search_documents(request: SearchRequest):
    """
    智能搜索知识库 - 使用混合检索算法
    
    Args:
        request: 搜索请求
        
    Returns:
        搜索结果
    """
    try:
        logger.info(f"🔍 收到搜索请求: {request.query}")
        result = await rag_engine.search(request)
        logger.info(f"✅ 搜索完成: 返回 {len(result.results)} 个结果")
        return result
        
    except Exception as e:
        logger.error(f"❌ API搜索失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_documents_get(
    query: str,
    top_k: int = 5,
    category_filter: Optional[str] = None,
    min_score: float = 0.0,
    include_metadata: bool = True
):
    """
    GET方式搜索知识库（便于测试）
    
    Args:
        query: 搜索查询
        top_k: 返回结果数量
        category_filter: 分类过滤
        min_score: 最小相似度分数
        include_metadata: 是否包含元数据
        
    Returns:
        搜索结果
    """
    try:
        # 构建搜索请求
        search_request = SearchRequest(
            query=query,
            top_k=top_k,
            category_filter=KnowledgeCategory(category_filter) if category_filter else None,
            min_score=min_score,
            include_metadata=include_metadata
        )
        
        result = await rag_engine.search(search_request)
        return result
        
    except Exception as e:
        logger.error(f"❌ API GET搜索失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/documents/batch", response_model=BatchAddResponse)
async def batch_add_documents(request: BatchAddRequest):
    """
    批量添加文档
    
    Args:
        request: 批量添加请求
        
    Returns:
        批量添加结果
    """
    try:
        result = await rag_engine.batch_add_documents(request)
        return result
        
    except Exception as e:
        logger.error(f"❌ API批量添加失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """
    删除文档
    
    Args:
        document_id: 文档ID
        
    Returns:
        删除结果
    """
    try:
        request = DeleteDocumentRequest(document_id=document_id)
        result = await rag_engine.delete_document(request)
        
        if result.get("success", False):
            return JSONResponse(
                status_code=200,
                content=result
            )
        else:
            return JSONResponse(
                status_code=404,
                content={
                    "error": result.get("error", "删除文档失败"),
                    "document_id": document_id
                }
            )
            
    except Exception as e:
        logger.error(f"❌ API删除文档失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", response_model=RAGStatus)
async def get_status():
    """
    获取RAG引擎状态
    
    Returns:
        引擎状态信息
    """
    try:
        status = await rag_engine.get_status()
        return status
        
    except Exception as e:
        logger.error(f"❌ API获取状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents", response_model=List[DocumentInfo])
async def list_documents(limit: int = 100, offset: int = 0):
    """
    列出所有文档
    
    Args:
        limit: 限制数量
        offset: 偏移量
        
    Returns:
        文档列表
    """
    try:
        documents = await rag_engine.list_documents(limit=limit, offset=offset)
        return documents
        
    except Exception as e:
        logger.error(f"❌ API列出文档失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents/{document_id}", response_model=DocumentInfo)
async def get_document_info(document_id: str):
    """
    获取文档信息
    
    Args:
        document_id: 文档ID
        
    Returns:
        文档信息
    """
    try:
        doc_info = await rag_engine.get_document_info(document_id)
        
        if doc_info is None:
            raise HTTPException(status_code=404, detail="文档不存在")
        
        return doc_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ API获取文档信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/admin/clear")
async def clear_all_documents():
    """
    清空所有文档（管理员操作）
    
    Returns:
        清空结果
    """
    try:
        result = await rag_engine.clear_all_documents()
        
        if result.get("success", False):
            return JSONResponse(
                status_code=200,
                content=result
            )
        else:
            return JSONResponse(
                status_code=500,
                content={
                    "error": result.get("error", "清空文档失败")
                }
            )
            
    except Exception as e:
        logger.error(f"❌ API清空文档失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/admin/rebuild")
async def rebuild_index():
    """
    重建索引（管理员操作）
    
    Returns:
        重建结果
    """
    try:
        result = await rag_engine.rebuild_index()
        
        if result.get("success", False):
            return JSONResponse(
                status_code=200,
                content=result
            )
        else:
            return JSONResponse(
                status_code=500,
                content={
                    "error": result.get("error", "重建索引失败")
                }
            )
            
    except Exception as e:
        logger.error(f"❌ API重建索引失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categories")
async def get_categories():
    """
    获取所有知识分类
    
    Returns:
        分类列表
    """
    try:
        categories = [
            {
                "value": category.value,
                "name": category.value.replace("_", " ").title()
            }
            for category in KnowledgeCategory
        ]
        
        return {
            "categories": categories,
            "total": len(categories)
        }
        
    except Exception as e:
        logger.error(f"❌ API获取分类失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    健康检查接口
    
    Returns:
        健康状态
    """
    try:
        status = await rag_engine.get_status()
        
        return {
            "status": "healthy" if status.status == "healthy" else "unhealthy",
            "service": "RAG Knowledge Service",
            "version": "1.0.0",
            "details": {
                "engine_status": status.status,
                "total_documents": status.total_documents,
                "total_chunks": status.total_chunks,
                "index_size": status.index_size
            }
        }
        
    except Exception as e:
        logger.error(f"❌ 健康检查失败: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e)
            }
        )


@router.post("/search/enhanced")
async def search_with_llm_enhancement(
    query: str,
    top_k: int = 5,
    category_filter: Optional[str] = None,
    min_score: float = 0.0,
    generate_answer: bool = False
):
    """
    使用GLM4.5增强的搜索
    
    Args:
        query: 搜索查询
        top_k: 返回结果数量
        category_filter: 分类过滤
        min_score: 最小相似度分数
        generate_answer: 是否生成答案
        
    Returns:
        增强的搜索结果
    """
    try:
        # 构建搜索请求
        search_request = SearchRequest(
            query=query,
            top_k=top_k,
            category_filter=KnowledgeCategory(category_filter) if category_filter else None,
            min_score=min_score,
            include_metadata=True
        )
        
        result = await rag_engine.search_with_llm(search_request, generate_answer=generate_answer)
        return result
        
    except Exception as e:
        logger.error(f"❌ LLM增强搜索失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/semantic-search")
async def semantic_search(
    query: str = Body(..., description="搜索查询"),
    top_k: int = Body(10, description="返回结果数量"),
    category_filter: Optional[str] = Body(None, description="类别过滤")
):
    """语义搜索 - 专门用于复杂查询理解"""
    try:
        logger.info(f"🧠 收到语义搜索请求: {query}")
        results = await rag_engine.semantic_search(query, top_k, category_filter or "")
        logger.info(f"✅ 语义搜索完成: 返回 {len(results)} 个结果")
        return {
            "query": query,
            "results": results,
            "total_results": len(results)
        }
    except Exception as e:
        logger.error(f"❌ 语义搜索失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents/{document_id}/similar")
async def get_similar_documents(
    document_id: str,
    top_k: int = Query(5, description="返回相似文档数量")
):
    """获取相似文档"""
    try:
        logger.info(f"🔗 获取相似文档: {document_id}")
        similar_docs = await rag_engine.get_similar_documents(document_id, top_k)
        logger.info(f"✅ 找到 {len(similar_docs)} 个相似文档")
        return {
            "document_id": document_id,
            "similar_documents": similar_docs
        }
    except Exception as e:
        logger.error(f"❌ 获取相似文档失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/query/analyze")
async def analyze_query_intent(
    query: str = Body(..., description="要分析的查询")
):
    """分析查询意图"""
    try:
        logger.info(f"🔍 分析查询意图: {query}")
        intent_data = await rag_llm_service.analyze_query_intent(query)
        logger.info(f"✅ 查询意图分析完成: {intent_data.get('query_type', 'unknown')}")
        return {
            "query": query,
            "intent_analysis": intent_data
        }
    except Exception as e:
        logger.error(f"❌ 查询意图分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate/answer")
async def generate_answer_from_query(
    query: str,
    top_k: int = 5,
    category_filter: Optional[str] = None
):
    """
    基于查询生成答案
    
    Args:
        query: 用户查询
        top_k: 检索文档数量
        category_filter: 分类过滤
        
    Returns:
        生成的答案
    """
    try:
        # 先搜索相关文档
        search_request = SearchRequest(
            query=query,
            top_k=top_k,
            category_filter=KnowledgeCategory(category_filter) if category_filter else None,
            min_score=0.1,
            include_metadata=False
        )
        
        search_result = await rag_engine.search(search_request)
        
        if not search_result.results:
            return {
                "query": query,
                "answer": "抱歉，没有找到相关的知识内容来回答您的问题。",
                "sources": []
            }
        
        # 提取文档内容
        context_chunks = [result.content for result in search_result.results]
        
        # 生成答案
        answer = await rag_llm_service.generate_answer(query, context_chunks)
        
        return {
            "query": query,
            "answer": answer,
            "sources": [
                {
                    "content": result.content[:200] + "...",
                    "score": result.score,
                    "chunk_id": result.chunk_id
                }
                for result in search_result.results
            ],
            "search_time_ms": search_result.search_time_ms
        }
        
    except Exception as e:
        logger.error(f"❌ 生成答案失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate/answer-stream")
async def generate_answer_stream(
    query: str,
    top_k: int = 5,
    category_filter: Optional[str] = None
):
    """
    基于查询生成答案 - 流式输出
    
    Args:
        query: 用户查询
        top_k: 检索文档数量
        category_filter: 分类过滤
        
    Returns:
        流式生成的答案
    """
    from fastapi.responses import StreamingResponse
    import json
    
    async def generate_stream():
        try:
            # 先搜索相关文档
            search_request = SearchRequest(
                query=query,
                top_k=top_k,
                category_filter=KnowledgeCategory(category_filter) if category_filter else None,
                min_score=0.05,  # 进一步降低初始阈值
                include_metadata=False
            )
            
            search_result = await rag_engine.search(search_request)
            
            # 若结果太少，放宽条件重试（取消分类过滤，降低分数阈值）
            if len(search_result.results) < 2:  # 结果少于2个就重试
                logger.info(f"🔄 结果较少({len(search_result.results)}个)，尝试放宽搜索条件...")
                fallback_request = SearchRequest(
                    query=query,
                    top_k=max(10, top_k * 2),  # 增加搜索数量
                    category_filter=None,
                    min_score=0.0,
                    include_metadata=False
                )
                fallback_result = await rag_engine.search(fallback_request)
                if fallback_result.results:
                    search_result = fallback_result
            
            # 若仍无检索结果，则不返回 error 事件，改为直接流式LLM回答
            if not search_result.results:
                # 发送开始信号
                yield f"data: {json.dumps({'type': 'start', 'message': '未检索到直接匹配，将基于通用知识为你生成参考答案……'})}\n\n"
                
                accumulated_content = ""
                # 无上下文的通用回答
                async for chunk in rag_llm_service.generate_answer_stream(query, []):
                    accumulated_content += chunk
                    yield f"data: {json.dumps({'type': 'content', 'content': chunk, 'accumulated_content': accumulated_content})}\n\n"
                
                # 发送完成信号
                yield f"data: {json.dumps({'type': 'complete', 'final_content': accumulated_content})}\n\n"
                return
            
            # 发送开始信号
            yield f"data: {json.dumps({'type': 'start', 'message': '正在生成答案...'})}\n\n"
            
            # 提取文档内容
            context_chunks = [result.content for result in search_result.results]
            
            # 流式生成答案
            accumulated_content = ""
            async for chunk in rag_llm_service.generate_answer_stream(query, context_chunks):
                accumulated_content += chunk
                yield f"data: {json.dumps({'type': 'content', 'content': chunk, 'accumulated_content': accumulated_content})}\n\n"
            
            # 发送完成信号
            yield f"data: {json.dumps({'type': 'complete', 'final_content': accumulated_content})}\n\n"
            
        except Exception as e:
            logger.error(f"❌ 生成答案失败(流式): {e}")
            # 失败时也输出标准化的SSE事件，避免前端解析失败
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
    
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