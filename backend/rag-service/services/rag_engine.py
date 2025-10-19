#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG引擎 - 核心检索增强生成服务
"""

import asyncio
import time
import uuid
import re
import math
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from loguru import logger
import chromadb
from chromadb.config import Settings
import os
import numpy as np
from collections import defaultdict, Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import jieba
import jieba.analyse

from models.rag_models import (
    AddDocumentRequest, SearchRequest, SearchResponse, SearchResult,
    RAGStatus, DocumentInfo, BatchAddRequest, BatchAddResponse,
    DeleteDocumentRequest, UpdateDocumentRequest, RAGConfig
)
from services.document_service import document_service
from services.embedding_service import embedding_service
from services.llm_service import rag_llm_service
from services.advanced_query_processor import advanced_query_processor
from services.advanced_reranker import advanced_reranker


class QueryProcessor:
    """查询处理器 - 基于RAGFlow的查询增强技术"""
    
    def __init__(self):
        self.stopwords = set(['的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'])
        # 初始化jieba
        jieba.initialize()
    
    def preprocess_query(self, query: str) -> str:
        """预处理查询文本"""
        # 去除特殊字符，保留中英文和数字
        query = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', ' ', query)
        # 去除多余空格
        query = re.sub(r'\s+', ' ', query.strip())
        return query
    
    def extract_keywords(self, query: str, topk: int = 10) -> List[str]:
        """提取关键词"""
        # 使用jieba提取关键词
        keywords_raw = jieba.analyse.extract_tags(query, topK=topk, withWeight=False)
        # 转为字符串并过滤停用词
        keywords: List[str] = [str(kw) for kw in keywords_raw]
        keywords = [kw for kw in keywords if kw not in self.stopwords and len(kw) > 1]
        return keywords
    
    async def expand_query_with_llm(self, query: str) -> List[str]:
        """使用LLM进行智能查询扩展 - 优化版"""
        try:
            import time
            start_time = time.time()
            from services.llm_service import rag_llm_service
            
            # 检测专业术语，提供更精准的扩展指导
            is_incubation_query = any(term in query for term in ["在孵", "孵化", "毕业", "退出"])
            is_policy_query = any(term in query for term in ["政策", "条件", "要求", "标准", "申请"])
            is_enterprise_query = any(term in query for term in ["企业", "公司", "创业"])
            
            # 根据查询类型提供专门的扩展指导
            if is_incubation_query:
                domain_guidance = """
特别注意：这是关于企业孵化的专业查询，请重点考虑：
- 孵化器、众创空间、科技园区等相关术语
- 毕业条件、退出机制、资格认定等专业表达
- 高新技术企业、科技型中小企业等企业类型
- 投资额、营业收入、技术指标等量化标准"""
            elif is_policy_query:
                domain_guidance = """
特别注意：这是关于政策咨询的查询，请重点考虑：
- 申报条件、资格要求、认定标准等政策术语
- 补贴、资助、奖励、扶持等政策措施
- 办理流程、申请材料、审核程序等操作层面"""
            else:
                domain_guidance = ""
            
            prompt = f"""你是杭州市政策文档的专业查询扩展助手，精通政策术语和表达方式。

用户原始查询："{query}"

{domain_guidance}

请生成6个高质量的查询变体，覆盖不同检索角度：

扩展策略：
1. **术语标准化**：将口语化表达转换为政策文档标准术语
2. **同义词替换**：使用政策领域的同义词和近义词
3. **角度多样化**：从申请者、管理者、操作者等不同角度表达
4. **层次细化**：从宏观政策到具体操作细节的不同层次
5. **关键词重组**：重新组合关键概念，保持语义一致
6. **上下文扩展**：补充相关背景信息，增强检索覆盖面

质量要求：
- 每个变体必须能独立完整地表达原查询意图
- 优先使用政策文档中的官方术语和标准表达
- 确保语义准确性，避免歧义和偏离
- 长度适中（10-30字），便于精准匹配

输出格式：直接输出6个查询变体，每行一个，无需编号或解释："""

            # 使用LLM生成查询扩展
            response = await rag_llm_service.generate_answer(prompt, [])
            
            # 解析响应，提取查询变体
            expanded_queries = []
            lines = response.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                # 清理可能的编号和格式
                line = re.sub(r'^\d+[.\-\s]*', '', line)
                line = re.sub(r'^[•\-\*]\s*', '', line)
                
                if line and len(line) > 2:
                    expanded_queries.append(line)
            
            # 确保至少包含原查询
            if query not in expanded_queries:
                expanded_queries.insert(0, query)
            
            # 限制数量并去重
            expanded_queries = list(dict.fromkeys(expanded_queries))[:7]  # 增加到7个（包含原查询）
            
            elapsed_time = time.time() - start_time
            logger.info(f"LLM查询扩展: {query} -> {len(expanded_queries)}个变体 (耗时: {elapsed_time:.2f}s)")
            for i, eq in enumerate(expanded_queries, 1):
                logger.debug(f"   {i}. {eq}")
            
            return expanded_queries
            
        except Exception as e:
            logger.warning(f"⚠️ LLM查询扩展失败，使用原查询: {e}")
            return [query]


class HybridRetriever:
    """混合检索器 - 结合向量检索和BM25文本检索"""
    
    def __init__(self):
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.documents = []
        self.doc_ids = []
        
        # 专业术语词典，提高分词准确性
        self.professional_terms = {
            "在孵企业", "孵化器", "众创空间", "科技企业孵化器", "创业担保贷款",
            "高新技术企业", "科技型中小企业", "专精特新", "小巨人企业",
            "毕业条件", "退出机制", "资格认定", "申请条件", "认定标准",
            "营业收入", "投资额", "风险投资", "天使投资", "技术先进型服务企业"
        }
        
        # 将专业术语添加到jieba词典
        for term in self.professional_terms:
            jieba.add_word(term, freq=1000, tag='nt')
    
    def _enhanced_tokenizer(self, text: str) -> List[str]:
        """增强的分词器，优化专业术语识别"""
        # 使用jieba分词
        tokens = jieba.lcut(text)
        
        # 过滤停用词和单字符
        stopwords = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '个', '中', '为', '与', '及', '等', '或', '但', '而', '如', '所', '以', '可', '能', '将', '其', '对', '于', '从', '被', '把', '让', '使', '给', '向', '由', '按', '根据', '通过', '关于'}
        
        filtered_tokens = []
        for token in tokens:
            token = token.strip()
            if len(token) > 1 and token not in stopwords:
                filtered_tokens.append(token)
        
        return filtered_tokens
        
    def build_text_index(self, documents: List[str], doc_ids: List[str]):
        """构建文本索引"""
        self.documents = documents
        self.doc_ids = doc_ids
        
        # 增强的TF-IDF配置，优化中文政策文档检索
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=15000,  # 增加特征数量
            stop_words=None,
            ngram_range=(1, 3),  # 支持3-gram，更好地捕获专业术语
            tokenizer=self._enhanced_tokenizer,  # 使用增强的分词器
            min_df=1,  # 降低最小文档频率，保留专业术语
            max_df=0.95,  # 过滤过于常见的词
            sublinear_tf=True,  # 使用对数TF权重
            norm='l2'  # L2归一化
        )
        
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(documents)
        logger.info(f"📊 文本索引构建完成: {len(documents)} 个文档")
    
    def text_search(self, query: str, top_k: int = 50) -> List[tuple]:
        """文本检索"""
        if self.tfidf_vectorizer is None or self.tfidf_matrix is None:
            return []
        
        # 向量化查询
        query_vec = self.tfidf_vectorizer.transform([query])
        
        # 计算相似度
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # 获取top_k结果
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for i, idx in enumerate(top_indices):
            # 确保idx是整数标量，并且相似度大于0
            idx = int(idx)  # 强制转换为Python int
            if 0 <= idx < len(similarities):
                similarity_score = float(similarities[idx])
                if similarity_score > 0:
                    results.append((self.doc_ids[idx], similarity_score))
        
        return results
    
    def hybrid_search(self, query: str, vector_results: List[tuple], 
                     text_weight: float = 0.5, vector_weight: float = 0.5) -> List[tuple]:
        """混合检索 - 融合向量和文本检索结果"""
        try:
            # 获取文本检索结果
            text_results = self.text_search(query)
            
            # 创建分数字典
            scores = defaultdict(float)
            
            # 添加向量检索分数
            for doc_id, score in vector_results:
                scores[doc_id] += vector_weight * score
            
            # 添加文本检索分数
            for doc_id, score in text_results:
                scores[doc_id] += text_weight * score
            
            # 排序并返回
            sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            return sorted_results
            
        except Exception as e:
            logger.error(f"混合检索失败详细信息: {e}")
            logger.error(f"文本检索参数: query={query}, vector_results长度={len(vector_results)}")
            # 发生错误时，只返回向量检索结果
            return vector_results


class RAGEngine:
    """RAG引擎核心类 - 集成RAGFlow先进算法"""
    
    def __init__(self, config: Optional[RAGConfig] = None):
        self.config = config or RAGConfig()
        self.chroma_client = None
        self.collection = None
        self.initialized = False
        
        # 新增组件 - 使用高级处理器
        self.query_processor = QueryProcessor()  # 保留原有处理器作为备用
        self.advanced_query_processor = advanced_query_processor  # 高级查询处理器
        self.hybrid_retriever = HybridRetriever()
        self.advanced_reranker = advanced_reranker  # 高级重排序器
        
        self._setup_storage()
    
    def _setup_storage(self):
        """设置存储目录"""
        os.makedirs(self.config.storage_path, exist_ok=True)
        os.makedirs(f"{self.config.storage_path}/chroma", exist_ok=True)
        logger.info(f"📁 存储目录设置完成: {self.config.storage_path}")
    
    async def initialize(self):
        """初始化RAG引擎"""
        if self.initialized:
            return
        
        logger.info("🚀 初始化RAG引擎...")
        start_time = time.time()
        
        try:
            # 初始化嵌入服务
            await embedding_service.initialize()
            
            # 初始化ChromaDB
            await self._initialize_chroma()
            
            self.initialized = True
            init_time = time.time() - start_time
            logger.info(f"✅ RAG引擎初始化完成，耗时: {init_time:.2f}s")
            
        except Exception as e:
            logger.error(f"❌ RAG引擎初始化失败: {e}")
            raise
    
    async def _initialize_chroma(self):
        """初始化ChromaDB"""
        try:
            # 创建ChromaDB客户端
            self.chroma_client = chromadb.PersistentClient(
                path=f"{self.config.storage_path}/chroma",
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # 获取或创建集合
            collection_name = "startup_knowledge"
            if self.chroma_client is None:
                raise Exception("ChromaDB客户端未初始化")
                
            try:
                self.collection = self.chroma_client.get_collection(
                    name=collection_name
                )
                logger.info(f"📚 使用现有集合: {collection_name}")
            except Exception:
                # 集合不存在，创建新集合
                self.collection = self.chroma_client.create_collection(
                    name=collection_name,
                    metadata={"description": "创业知识库", "hnsw:space": "cosine"}
                )
                logger.info(f"📚 创建新集合: {collection_name}")
            
            # 获取集合统计信息
            if self.collection is not None:
                count = self.collection.count()
                logger.info(f"📊 当前集合文档数量: {count}")
            else:
                logger.warning("集合未正确初始化")
            
        except Exception as e:
            logger.error(f"❌ ChromaDB初始化失败: {e}")
            raise
    
    async def add_document(self, request: AddDocumentRequest) -> Dict[str, Any]:
        """
        添加文档到知识库
        
        Args:
            request: 添加文档请求
            
        Returns:
            添加结果
        """

        
        if not self.initialized:
            await self.initialize()
        
        start_time = time.time()
        
        try:
            # 使用文档服务处理文档
            doc_result = await document_service.add_document(request)
            document_id = doc_result["document_id"]
            chunks = doc_result["chunks"]
            
            if not chunks:
                return {
                    "success": False,
                    "error": "文档分块失败，无有效内容",
                    "document_id": document_id
                }
            
            # 准备向量化数据
            chunk_texts = [chunk["content"] for chunk in chunks]
            chunk_ids = [chunk["chunk_id"] for chunk in chunks]
            
            # 并行生成嵌入向量
            embeddings = await embedding_service.smart_parallel_encode(chunk_texts)
            
            if embeddings.size == 0:
                return {
                    "success": False,
                    "error": "向量化失败",
                    "document_id": document_id
                }
            
            # 准备元数据
            metadatas = []
            for chunk in chunks:
                # 确保所有metadata值都是ChromaDB支持的类型
                chunk_metadata = chunk["metadata"]
                metadata = {
                    "document_id": str(document_id),
                    "chunk_index": int(chunk["chunk_index"]),
                    "category": self._extract_category_value(chunk_metadata.get("category", "general")),
                    "title": str(chunk_metadata.get("title", "")),
                    "source": str(chunk_metadata.get("source", "")),
                    "chunk_size": int(chunk["chunk_size"])
                }
                
                # 处理created_at字段
                created_at = chunk_metadata.get("created_at")
                if isinstance(created_at, datetime):
                    metadata["created_at"] = created_at.isoformat()
                elif created_at:
                    metadata["created_at"] = str(created_at)
                else:
                    metadata["created_at"] = datetime.now().isoformat()
                
                # 确保没有None值
                for key, value in metadata.items():
                    if value is None:
                        metadata[key] = ""
                
                metadatas.append(metadata)
            
            # 添加到ChromaDB
            collection = self.collection
            if collection is None:
                raise RuntimeError("Chroma collection is not initialized")
            collection.add(
                embeddings=embeddings.tolist(),
                documents=chunk_texts,
                metadatas=metadatas,
                ids=chunk_ids
            )
            
            # 更新文本索引
            await self._update_text_index()
            
            processing_time = time.time() - start_time
            logger.info(f"✅ 文档添加成功: {document_id}, 处理时间: {processing_time:.2f}s")
            
            return {
                "success": True,
                "document_id": document_id,
                "chunk_count": len(chunks),
                "processing_time_ms": processing_time * 1000,
                "message": f"成功添加文档，生成 {len(chunks)} 个分块"
            }
            
        except Exception as e:
            logger.error(f"❌ 添加文档失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "document_id": None
            }
    
    async def search(self, request: SearchRequest) -> SearchResponse:
        """智能搜索文档 - 并行优化版本"""
        if not self.initialized:
            await self.initialize()
        
        start_time = time.time()
        
        try:
            # 1. 并行查询预处理 - 同时执行预处理、关键词提取和查询扩展
            query_processing_result = await self.advanced_query_processor.parallel_query_processing(request.query)
            
            processed_query = query_processing_result['processed_query']
            keywords = query_processing_result['keywords']
            expanded_queries = query_processing_result['expanded_queries']
            query_type = query_processing_result['query_type']
            
            logger.info(f"🚀 并行查询处理完成: '{request.query}' -> {len(expanded_queries)}个变体")
            logger.info(f"🏷️ 关键词: {keywords}")
            logger.info(f"🎯 查询类型: {query_type}")
            
            # 2. 多查询并行检索 - 增加候选数量
            retrieval_top_k = max(request.top_k * 4, 60)  # 至少检索60个候选
            all_results = await self._multi_query_retrieval(
                expanded_queries, 
                request.category_filter, 
                retrieval_top_k
            )
            # 4. 处理多查询检索结果
            vector_results = []
            documents_for_text_search = []
            doc_id_mapping = {}
            
            documents_list = all_results.get("documents") or []
            metadatas_list = all_results.get("metadatas") or []
            distances_list = all_results.get("distances") or []
            ids_list = all_results.get("ids") or []

            if documents_list and len(documents_list) > 0:
                documents = documents_list[0] if isinstance(documents_list[0], list) else documents_list
                metadatas = metadatas_list[0] if metadatas_list and isinstance(metadatas_list[0], list) else metadatas_list
                distances = distances_list[0] if distances_list and isinstance(distances_list[0], list) else distances_list
                ids = ids_list[0] if ids_list and isinstance(ids_list[0], list) else ids_list
                
                for i, (doc, metadata, distance, chunk_id) in enumerate(
                    zip(documents, metadatas, distances, ids)
                ):
                    # 调试信息：记录原始距离值
                    if i < 3:  # 只记录前3个结果的距离值
                        logger.debug(f"🔍 原始距离值 {i+1}: {distance}")
                    
                    # 将距离转换为相似度分数 (0-1)
                    if distance <= 0:
                        similarity_score = 1.0  # 完全匹配或更好
                    elif distance >= 2:
                        similarity_score = 0.0  # 完全不匹配
                    else:
                        similarity_score = 1 - distance / 2
                    
                    # 确保相似度在[0,1]范围内
                    similarity_score = max(0.0, min(1.0, similarity_score))
                    
                    # 调试信息：记录转换后的相似度
                    if i < 3:
                        logger.debug(f"📊 相似度分数 {i+1}: {similarity_score:.4f}")
                    
                    vector_results.append((chunk_id, similarity_score))
                    documents_for_text_search.append(doc)
                    doc_id_mapping[chunk_id] = {
                        'document': doc,
                        'metadata': metadata,
                        'vector_score': similarity_score
                    }
            
            # 5. 并行混合检索 - 同时进行文本索引构建和权重计算
            final_scores = []
            if len(documents_for_text_search) > 0:
                try:
                    final_scores = await self._parallel_hybrid_search(
                        processed_query, 
                        vector_results, 
                        documents_for_text_search, 
                        doc_id_mapping,
                        request.query
                    )
                except Exception as e:
                    logger.error(f"❌ 混合检索失败: {e}")
                    # 回退到纯向量检索
                    final_scores = vector_results
            else:
                final_scores = vector_results
            
            # 6. 并行重排序优化 - 作为主要执行路径
            try:
                # 首先使用并行LLM重排序作为主要方案
                reranked_results = await self._parallel_rerank_with_llm(
                    final_scores, doc_id_mapping, request.query
                )
                logger.info("✅ 并行重排序作为主要方案执行成功")
            except Exception as e:
                logger.error(f"❌ 并行LLM重排序失败: {e}")
                # 回退到高级重排序
                try:
                    reranked_results = await self.advanced_reranker.rerank_with_llm_and_features(
                        final_scores, doc_id_mapping, request.query
                    )
                    logger.info("✅ 回退到高级重排序成功")
                except Exception as e2:
                    logger.error(f"❌ 高级重排序也失败: {e2}")
                    # 再回退到原有LLM重排序
                    try:
                        reranked_results = await self._rerank_with_llm(final_scores, doc_id_mapping, request.query)
                        logger.info("✅ 回退到原有LLM重排序成功")
                    except Exception as e3:
                        logger.error(f"❌ 所有重排序方法都失败: {e3}")
                        # 最后回退到简单排序
                        reranked_results = sorted(final_scores, key=lambda x: x[1], reverse=True)
                        logger.warning("⚠️ 使用简单排序作为最终回退")
            
            # 7. 构建最终结果
            results = []
            
            for chunk_id, final_score in reranked_results[:request.top_k]:
                if final_score < request.min_score:
                    continue
                
                doc_info = doc_id_mapping[chunk_id]
                metadata = doc_info['metadata']
                
                result = SearchResult(
                    chunk_id=chunk_id,
                    document_id=metadata.get("document_id", ""),
                    content=doc_info['document'],
                    score=final_score,
                    chunk_index=metadata.get("chunk_index", 0)
                )
                
                if request.include_metadata:
                    result.metadata = metadata
                
                results.append(result)
            
            search_time_ms = (time.time() - start_time) * 1000
            
            return SearchResponse(
                query=request.query,
                results=results,
                total_results=len(results),
                search_time_ms=search_time_ms
            )
            
        except Exception as e:
            logger.error(f"❌ 搜索失败: {e}")
            search_time_ms = (time.time() - start_time) * 1000
            return SearchResponse(
                query=request.query,
                results=[],
                total_results=0,
                search_time_ms=search_time_ms
            )
    
    def _calculate_dynamic_weights(self, query: str) -> tuple:
        """根据查询类型动态计算检索权重"""
        # 专业术语检测
        professional_terms = {
            "孵化": ["在孵", "孵化", "毕业", "退出", "孵化器", "众创空间"],
            "政策": ["政策", "条件", "要求", "标准", "申请", "认定", "资格"],
            "企业": ["企业", "公司", "创业", "高新技术", "科技型"],
            "资金": ["贷款", "担保", "贴息", "补贴", "资助", "奖励"],
            "技术": ["专利", "研发", "技术", "创新", "知识产权"]
        }
        
        # 计算专业术语匹配度
        term_matches = 0
        total_terms = 0
        
        for category, terms in professional_terms.items():
            category_matches = sum(1 for term in terms if term in query)
            if category_matches > 0:
                term_matches += category_matches
                total_terms += len(terms)
        
        # 特殊规则：孵化相关查询
        if any(term in query for term in ["在孵", "孵化", "毕业"]):
            logger.debug(f"🎯 检测到孵化相关查询，提高文本检索权重")
            return 0.7, 0.3
        
        # 特殊规则：精确条件查询
        if any(term in query for term in ["条件", "要求", "标准"]) and len(query) < 20:
            logger.debug(f"🎯 检测到精确条件查询，提高文本检索权重")
            return 0.6, 0.4
        
        # 根据专业术语密度调整权重
        if total_terms > 0:
            professional_ratio = term_matches / total_terms
            if professional_ratio > 0.3:  # 高专业术语密度
                text_weight = 0.6 + professional_ratio * 0.2
                vector_weight = 1.0 - text_weight
                logger.debug(f"🎯 高专业术语密度({professional_ratio:.2f})，调整权重")
                return min(text_weight, 0.8), max(vector_weight, 0.2)
        
        # 默认平衡权重
        return 0.5, 0.5

    def _detect_query_type(self, query: str) -> str:
        """检测查询类型，用于优化重排序策略"""
        condition_keywords = ["条件", "要求", "标准", "资格", "申请条件", "认定条件"]
        process_keywords = ["流程", "步骤", "程序", "如何", "怎么", "办理", "申报"]
        
        if any(keyword in query for keyword in condition_keywords):
            return "condition"
        elif any(keyword in query for keyword in process_keywords):
            return "process"
        else:
            return "general"

    async def _rerank_with_llm(self, scored_results: List[tuple], doc_mapping: Dict, 
                              original_query: str) -> List[tuple]:
        """使用LLM进行智能重排序 - 优化版"""
        try:
            from services.llm_service import rag_llm_service
            
            # 如果结果太少，直接返回
            if len(scored_results) <= 3:
                return scored_results
            
            # 动态调整候选文档数量 - 扩大候选范围提升效果
            candidate_count = min(20, len(scored_results))  # 扩大到20个候选，提升重排序效果
            
            # 准备候选文档内容
            candidates = []
            for i, (chunk_id, base_score) in enumerate(scored_results[:candidate_count]):
                doc_info = doc_mapping[chunk_id]
                # 优化内容长度，平衡上下文和性能
                content = doc_info['document'][:300]  # 300字符，适应更多候选文档
                candidates.append({
                    'index': i,
                    'chunk_id': chunk_id,
                    'content': content,
                    'base_score': base_score
                })
            
            # 构建重排序prompt
            candidates_text = "\n\n".join([
                f"【文档{i+1}】\n{cand['content']}"
                for i, cand in enumerate(candidates)
            ])
            
            # 根据查询类型优化prompt
            query_type = self._detect_query_type(original_query)
            
            if query_type == "condition":
                evaluation_criteria = """
评估标准（按重要性排序）：
1. 是否直接列出了具体的条件、要求或标准
2. 信息的完整性和准确性
3. 是否包含量化指标或具体数值
4. 内容的权威性和官方性"""
            elif query_type == "process":
                evaluation_criteria = """
评估标准（按重要性排序）：
1. 是否详细描述了办理流程或操作步骤
2. 流程的完整性和可操作性
3. 是否包含时间节点和责任部门
4. 实用性和指导价值"""
            else:
                evaluation_criteria = """
评估标准（按重要性排序）：
1. 内容与查询的直接相关性
2. 信息的完整性和准确性
3. 实用性和指导价值
4. 内容的权威性"""
            
            prompt = f"""你是杭州市政策文档的专业相关性评估专家，擅长快速准确评估文档相关性。

用户查询："{original_query}"

{evaluation_criteria}

候选文档：
{candidates_text}

评估指导：
- 重点关注文档是否直接回答用户问题
- 优先考虑包含具体数据、条件、流程的文档
- 政策原文优于解读性内容
- 最新政策优于历史政策

请快速评估每个文档的相关性，按相关性从高到低排序。
只输出文档编号序列，用逗号分隔（如：3,1,5,2,4）："""

            # 使用LLM进行重排序
            response = await rag_llm_service.generate_answer(prompt, [])
            
            # 解析LLM的排序结果
            try:
                order_str = response.strip().split('\n')[0]  # 取第一行
                order_indices = [int(x.strip()) - 1 for x in order_str.split(',') if x.strip().isdigit()]
                
                # 验证索引有效性
                valid_indices = [i for i in order_indices if 0 <= i < len(candidates)]
                
                # 降低有效性要求，提高重排序成功率
                min_valid_ratio = 0.3  # 降低到30%
                if len(valid_indices) >= len(candidates) * min_valid_ratio:
                    # 按LLM排序重新组织结果，并应用位置加权
                    reranked = []
                    used_indices = set()
                    
                    # 先添加LLM排序的结果，应用位置加权
                    for rank, idx in enumerate(valid_indices):
                        if idx not in used_indices:
                            cand = candidates[idx]
                            # 位置加权：排名越靠前，分数提升越多
                            position_boost = 0.1 * (len(valid_indices) - rank) / len(valid_indices)
                            boosted_score = min(1.0, cand['base_score'] + position_boost)
                            reranked.append((cand['chunk_id'], boosted_score))
                            used_indices.add(idx)
                    
                    # 添加剩余的结果
                    for i, cand in enumerate(candidates):
                        if i not in used_indices:
                            reranked.append((cand['chunk_id'], cand['base_score']))
                    
                    # 添加原始结果中剩余的部分
                    remaining_count = len(scored_results) - len(candidates)
                    for chunk_id, base_score in scored_results[len(candidates):]:
                        reranked.append((chunk_id, base_score))
                    
                    logger.info(f"🤖 LLM重排序成功，重新排序了前{len(valid_indices)}个结果，应用位置加权")
                    return reranked
                
            except (ValueError, IndexError) as e:
                logger.warning(f"⚠️ LLM重排序结果解析失败: {e}")
            
        except Exception as e:
            logger.warning(f"⚠️ LLM重排序失败: {e}")
        
        # 如果LLM重排序失败，使用简单的基于分数的排序
        return sorted(scored_results, key=lambda x: x[1], reverse=True)
    
    def _extract_category_value(self, category) -> str:
        """提取分类值，确保与查询时的格式一致"""
        if hasattr(category, 'value'):
            return category.value
        elif isinstance(category, str):
            return category
        else:
            return str(category)
    
    async def _multi_query_retrieval(self, queries: List[str], category_filter, top_k: int) -> Dict[str, Any]:
        """多查询并行检索"""
        try:
            # 准备查询条件
            where_clause = {}
            if category_filter:
                where_clause["category"] = category_filter.value
            
            # 并行执行多个查询的向量检索
            tasks = []
            for query in queries:
                task = self._single_vector_search(query, where_clause, top_k * 2)  # 适度增加候选数量
                tasks.append(task)
            
            # 等待所有查询完成
            search_results_list = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 合并和去重结果
            merged_results = self._merge_search_results(search_results_list, queries)
            
            return merged_results
            
        except Exception as e:
            logger.error(f"❌ 多查询检索失败: {e}")
            # 回退到单查询
            return await self._single_vector_search(queries[0] if queries else "", {}, top_k * 3)
    
    # ==================== 并行优化方法 ====================
    
    async def _parallel_hybrid_search(self, processed_query: str, vector_results: List[tuple], 
                                     documents_for_text_search: List[str], doc_id_mapping: Dict,
                                     original_query: str) -> List[tuple]:
        """
        并行混合检索 - 同时进行文本索引构建和权重计算
        
        Args:
            processed_query: 预处理后的查询
            vector_results: 向量检索结果
            documents_for_text_search: 用于文本检索的文档
            doc_id_mapping: 文档ID映射
            original_query: 原始查询
            
        Returns:
            混合检索结果
        """
        start_time = time.time()
        
        try:
            # 创建并行任务
            tasks = {
                'text_index': asyncio.create_task(
                    self._build_text_index_async(documents_for_text_search, list(doc_id_mapping.keys()))
                ),
                'weight_calculation': asyncio.create_task(
                    self._calculate_dynamic_weights_async(original_query)
                ),
                'vector_processing': asyncio.create_task(
                    self._process_vector_results_async(vector_results)
                )
            }
            
            # 等待所有任务完成
            results = await asyncio.gather(*tasks.values(), return_exceptions=True)
            
            # 处理结果
            text_retriever = results[0] if not isinstance(results[0], Exception) else None
            weights = results[1] if not isinstance(results[1], Exception) else (0.5, 0.5)
            processed_vectors = results[2] if not isinstance(results[2], Exception) else vector_results
            
            if text_retriever is None:
                logger.warning("⚠️ 文本索引构建失败，使用纯向量检索")
                return processed_vectors
            
            text_weight, vector_weight = weights
            logger.info(f"🎯 并行权重计算完成: 文本检索={text_weight:.2f}, 向量检索={vector_weight:.2f}")
            
            # 执行混合检索
            hybrid_results = text_retriever.hybrid_search(
                processed_query,
                processed_vectors,
                text_weight=text_weight,
                vector_weight=vector_weight
            )
            
            processing_time = time.time() - start_time
            logger.info(f"🚀 并行混合检索完成，耗时: {processing_time:.3f}s")
            
            return hybrid_results
            
        except Exception as e:
            logger.error(f"❌ 并行混合检索失败: {e}")
            # 回退到串行处理
            return await self._fallback_serial_hybrid_search(
                processed_query, vector_results, documents_for_text_search, 
                doc_id_mapping, original_query
            )
    
    async def _build_text_index_async(self, documents: List[str], doc_ids: List[str]) -> HybridRetriever:
        """异步构建文本索引"""
        loop = asyncio.get_event_loop()
        
        def build_index():
            temp_retriever = HybridRetriever()
            temp_retriever.build_text_index(documents, doc_ids)
            return temp_retriever
        
        return await loop.run_in_executor(None, build_index)
    
    async def _calculate_dynamic_weights_async(self, query: str) -> tuple:
        """异步计算动态权重"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._calculate_dynamic_weights, query)
    
    async def _process_vector_results_async(self, vector_results: List[tuple]) -> List[tuple]:
        """异步处理向量结果"""
        loop = asyncio.get_event_loop()
        
        def process_results():
            # 这里可以添加向量结果的后处理逻辑
            # 例如：归一化、过滤、排序等
            return sorted(vector_results, key=lambda x: x[1], reverse=True)
        
        return await loop.run_in_executor(None, process_results)
    
    async def _fallback_serial_hybrid_search(self, processed_query: str, vector_results: List[tuple],
                                           documents_for_text_search: List[str], doc_id_mapping: Dict,
                                           original_query: str) -> List[tuple]:
        """回退到串行混合检索"""
        logger.warning("🔄 回退到串行混合检索")
        
        try:
            # 构建文本索引
            temp_retriever = HybridRetriever()
            temp_retriever.build_text_index(documents_for_text_search, list(doc_id_mapping.keys()))
            
            # 计算权重
            text_weight, vector_weight = self._calculate_dynamic_weights(original_query)
            
            # 执行混合检索
            hybrid_results = temp_retriever.hybrid_search(
                processed_query,
                vector_results,
                text_weight=text_weight,
                vector_weight=vector_weight
            )
            
            return hybrid_results
            
        except Exception as e:
            logger.error(f"❌ 串行混合检索也失败: {e}")
            return vector_results
    
    async def _parallel_rerank_with_llm(self, scored_results: List[tuple], doc_mapping: Dict, 
                                      original_query: str) -> List[tuple]:
        """
        并行LLM重排序 - 将候选文档分批并行处理（主要执行路径）
        
        Args:
            scored_results: 评分结果
            doc_mapping: 文档映射
            original_query: 原始查询
            
        Returns:
            重排序结果
        """
        start_time = time.time()
        
        try:
            from services.llm_service import rag_llm_service
            
            # 如果结果太少，直接返回
            if len(scored_results) <= 3:
                logger.info(f"📊 结果数量较少({len(scored_results)})，跳过重排序")
                return scored_results
            
            # 动态调整候选文档数量和批次大小
            candidate_count = min(20, len(scored_results))
            candidates = scored_results[:candidate_count]
            
            # 根据候选数量动态调整批次大小
            if len(candidates) <= 8:
                batch_size = 4  # 小数量用小批次
            elif len(candidates) <= 16:
                batch_size = 5  # 中等数量用中批次
            else:
                batch_size = 6  # 大数量用大批次
            
            # 分批处理
            batches = []
            for i in range(0, len(candidates), batch_size):
                batch = candidates[i:i + batch_size]
                batches.append(batch)
            
            logger.info(f"🚀 开始并行重排序: {len(candidates)}个候选文档，分{len(batches)}批处理")
            
            # 创建并行任务
            tasks = []
            for i, batch in enumerate(batches):
                task = asyncio.create_task(
                    self._rerank_batch_with_llm(batch, doc_mapping, original_query, i)
                )
                tasks.append(task)
            
            # 等待所有批次完成
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 合并批次结果
            reranked_results = []
            successful_batches = 0
            
            for i, result in enumerate(batch_results):
                if isinstance(result, Exception):
                    logger.error(f"❌ 批次 {i+1} 重排序失败: {result}")
                    # 使用原始顺序作为回退
                    reranked_results.extend(batches[i])
                else:
                    reranked_results.extend(result)
                    successful_batches += 1
            
            # 添加剩余的结果
            remaining_results = scored_results[candidate_count:]
            reranked_results.extend(remaining_results)
            
            processing_time = time.time() - start_time
            logger.info(f"✅ 并行重排序完成: {len(batches)}批次，成功{successful_batches}批次，耗时: {processing_time:.3f}s")
            
            return reranked_results
            
        except Exception as e:
            logger.error(f"❌ 并行LLM重排序失败: {e}")
            # 回退到原有的重排序方法
            logger.warning("🔄 回退到串行LLM重排序")
            return await self._rerank_with_llm(scored_results, doc_mapping, original_query)
    
    async def _rerank_batch_with_llm(self, batch: List[tuple], doc_mapping: Dict, 
                                   original_query: str, batch_idx: int) -> List[tuple]:
        """
        使用LLM重排序单个批次（优化版本）
        
        Args:
            batch: 批次数据
            doc_mapping: 文档映射
            original_query: 原始查询
            batch_idx: 批次索引
            
        Returns:
            重排序的批次结果
        """
        batch_start_time = time.time()
        
        try:
            from services.llm_service import rag_llm_service
            
            # 准备批次文档内容
            batch_candidates = []
            for i, (chunk_id, base_score) in enumerate(batch):
                if chunk_id not in doc_mapping:
                    logger.warning(f"⚠️ 批次 {batch_idx+1}: chunk_id {chunk_id} 不在映射中")
                    continue
                    
                doc_info = doc_mapping[chunk_id]
                # 根据批次大小动态调整内容长度
                content_length = 250 if len(batch) <= 4 else 200
                content = doc_info['document'][:content_length]
                
                batch_candidates.append({
                    'index': i,
                    'chunk_id': chunk_id,
                    'content': content,
                    'base_score': base_score
                })
            
            if not batch_candidates:
                logger.error(f"❌ 批次 {batch_idx+1}: 没有有效的候选文档")
                return batch
            
            # 构建批次prompt
            candidates_text = "\n\n".join([
                f"【文档{i+1}】\n{cand['content']}"
                for i, cand in enumerate(batch_candidates)
            ])
            
            # 根据查询类型优化prompt
            query_type = self.advanced_query_processor.detect_query_type(original_query)
            
            if query_type == "condition":
                evaluation_focus = "重点关注条件、要求、标准的完整性和准确性"
            elif query_type == "process":
                evaluation_focus = "重点关注流程、步骤的详细程度和可操作性"
            else:
                evaluation_focus = "重点关注内容与查询的直接相关性"
            
            prompt = f"""你是政策文档相关性评估专家。

用户查询："{original_query}"

评估重点：{evaluation_focus}

候选文档：
{candidates_text}

请按相关性从高到低排序，只输出文档编号（如：2,1,3）："""

            # 使用LLM进行重排序
            response = await rag_llm_service.generate_answer(prompt, [])
            
            # 解析排序结果
            try:
                order_str = response.strip().split('\n')[0]
                order_indices = [int(x.strip()) - 1 for x in order_str.split(',') if x.strip().isdigit()]
                
                # 验证索引有效性
                valid_indices = [i for i in order_indices if 0 <= i < len(batch_candidates)]
                
                # 降低有效性要求，提高成功率
                min_valid_ratio = 0.4  # 40%有效即可
                if len(valid_indices) >= len(batch_candidates) * min_valid_ratio:
                    # 按LLM排序重新组织结果
                    reranked_batch = []
                    used_indices = set()
                    
                    # 先添加LLM排序的结果，应用位置加权
                    for rank, idx in enumerate(valid_indices):
                        if idx not in used_indices:
                            cand = batch_candidates[idx]
                            # 动态位置加权：排名越靠前，加权越多
                            position_boost = 0.08 * (len(valid_indices) - rank) / len(valid_indices)
                            boosted_score = min(1.0, cand['base_score'] + position_boost)
                            reranked_batch.append((cand['chunk_id'], boosted_score))
                            used_indices.add(idx)
                    
                    # 添加剩余的结果
                    for i, cand in enumerate(batch_candidates):
                        if i not in used_indices:
                            reranked_batch.append((cand['chunk_id'], cand['base_score']))
                    
                    batch_time = time.time() - batch_start_time
                    logger.debug(f"✅ 批次 {batch_idx+1} 重排序成功，耗时: {batch_time:.3f}s")
                    return reranked_batch
                else:
                    logger.warning(f"⚠️ 批次 {batch_idx+1} 有效索引不足: {len(valid_indices)}/{len(batch_candidates)}")
                
            except (ValueError, IndexError) as e:
                logger.warning(f"⚠️ 批次 {batch_idx+1} 排序结果解析失败: {e}")
            
        except Exception as e:
            logger.error(f"❌ 批次 {batch_idx+1} 重排序失败: {e}")
        
        # 如果重排序失败，返回原始顺序
        logger.debug(f"🔄 批次 {batch_idx+1} 使用原始顺序")
        return batch
    
    async def _single_vector_search(self, query: str, where_clause: dict, candidate_count: int) -> Dict[str, Any]:
        """单个查询的向量检索"""
        try:
            # 生成查询嵌入
            query_embedding = await embedding_service.encode_single(query)
            
            if query_embedding.size == 0:
                return {"documents": [[]], "metadatas": [[]], "distances": [[]], "ids": [[]]}
            
            # 执行向量搜索
            collection = self.collection
            if collection is None:
                raise RuntimeError("Chroma collection is not initialized")
                
            search_results = collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=min(candidate_count, 100),
                where=where_clause if len(where_clause) > 0 else None,
                include=["documents", "metadatas", "distances"]
            )
            
            # 将ChromaDB的QueryResult转换为Dict
            return {
                "documents": search_results.get("documents", [[]]),
                "metadatas": search_results.get("metadatas", [[]]),
                "distances": search_results.get("distances", [[]]),
                "ids": search_results.get("ids", [[]])
            }
            
        except Exception as e:
            logger.error(f"❌ 单查询向量检索失败: {e}")
            return {"documents": [[]], "metadatas": [[]], "distances": [[]], "ids": [[]]}
    
    def _merge_search_results(self, results_list: List, queries: List[str]) -> Dict[str, Any]:
        """合并多个查询的搜索结果"""
        merged_docs = []
        merged_metadatas = []
        merged_distances = []
        merged_ids = []
        
        seen_ids = set()
        
        # 按查询优先级合并结果（第一个查询权重最高）
        for i, results in enumerate(results_list):
            if isinstance(results, Exception):
                logger.warning(f"查询 {i+1} 失败: {results}")
                continue
                
            if not results or not results.get("documents") or not results["documents"][0]:
                continue
            
            documents = results["documents"][0]
            metadatas = results["metadatas"][0] if results.get("metadatas") else []
            distances = results["distances"][0] if results.get("distances") else []
            ids = results["ids"][0] if results.get("ids") else []
            
            # 为每个查询的结果添加权重
            query_weight = 1.0 / (i + 1)  # 第一个查询权重最高
            
            for doc, metadata, distance, chunk_id in zip(documents, metadatas, distances, ids):
                if chunk_id not in seen_ids:
                    seen_ids.add(chunk_id)
                    
                    # 调整距离分数（考虑查询权重）
                    adjusted_distance = distance * query_weight
                    
                    merged_docs.append(doc)
                    merged_metadatas.append(metadata)
                    merged_distances.append(adjusted_distance)
                    merged_ids.append(chunk_id)
        
        logger.info(f"🔄 多查询合并: {len(results_list)}个查询 -> {len(merged_docs)}个唯一结果")
        
        return {
            "documents": [merged_docs],
            "metadatas": [merged_metadatas], 
            "distances": [merged_distances],
            "ids": [merged_ids]
        }
    
    async def search_with_llm(self, request: SearchRequest, generate_answer: bool = False) -> Dict[str, Any]:
        """
        使用LLM增强的搜索
        
        Args:
            request: 搜索请求
            generate_answer: 是否生成答案
            
        Returns:
            增强的搜索结果
        """
        if not self.initialized:
            await self.initialize()
        
        start_time = time.time()
        
        try:
            # 1. 使用AI扩展查询（使用第一个扩展查询作为增强查询）
            processor = QueryProcessor()
            expanded_queries = await processor.expand_query_with_llm(request.query)
            enhanced_query = expanded_queries[0] if expanded_queries else request.query
            logger.info(f"查询增强: '{request.query}' -> '{enhanced_query}'")
            
            # 2. 执行搜索
            enhanced_request = SearchRequest(
                query=enhanced_query,
                top_k=request.top_k,
                category_filter=request.category_filter,
                min_score=request.min_score,
                include_metadata=request.include_metadata
            )
            
            search_response = await self.search(enhanced_request)
            
            # 3. 如果需要生成答案
            answer = None
            if generate_answer and search_response.results:
                context_chunks = [result.content for result in search_response.results]
                answer = await rag_llm_service.generate_answer(
                    request.query, 
                    context_chunks
                )
            
            search_time = time.time() - start_time
            
            return {
                "original_query": request.query,
                "enhanced_query": enhanced_query,
                "search_results": search_response.dict(),
                "generated_answer": answer,
                "total_time_ms": search_time * 1000
            }
            
        except Exception as e:
            logger.error(f"LLM增强搜索失败: {e}")
            # 回退到普通搜索
            search_response = await self.search(request)
            return {
                "original_query": request.query,
                "enhanced_query": request.query,
                "search_results": search_response.dict(),
                "generated_answer": None,
                "error": str(e),
                "total_time_ms": (time.time() - start_time) * 1000
            }
    
    async def batch_add_documents(self, request: BatchAddRequest) -> BatchAddResponse:
        """
        批量添加文档
        
        Args:
            request: 批量添加请求
            
        Returns:
            批量添加结果
        """
        start_time = time.time()
        batch_id = request.batch_id or str(uuid.uuid4())
        
        successful = 0
        failed = 0
        errors = []
        
        logger.info(f"📦 开始批量添加文档: {len(request.documents)} 个")
        
        for i, doc_request in enumerate(request.documents):
            try:
                result = await self.add_document(doc_request)
                if result.get("success", False):
                    successful += 1
                else:
                    failed += 1
                    errors.append({
                        "index": i,
                        "error": result.get("error", "未知错误")
                    })
            except Exception as e:
                failed += 1
                errors.append({
                    "index": i,
                    "error": str(e)
                })
        
        processing_time = time.time() - start_time
        
        logger.info(f"📦 批量添加完成: 成功={successful}, 失败={failed}, 耗时={processing_time:.2f}s")
        
        return BatchAddResponse(
            batch_id=batch_id,
            total_documents=len(request.documents),
            successful=successful,
            failed=failed,
            errors=errors,
            processing_time_ms=processing_time * 1000
        )
    
    async def delete_document(self, request: DeleteDocumentRequest) -> Dict[str, Any]:
        """
        删除文档
        
        Args:
            request: 删除请求
            
        Returns:
            删除结果
        """
        if not self.initialized:
            await self.initialize()
        
        try:
            # 从文档服务删除
            success = await document_service.delete_document(request.document_id)
            
            if not success:
                return {
                    "success": False,
                    "error": "文档不存在"
                }
            
            # 从ChromaDB删除相关分块
            # 查询所有相关的chunk_id
            if self.collection is None:
                return {"success": False, "error": "向量集合未初始化"}
            results = self.collection.get(
                where={"document_id": request.document_id},
                include=["metadatas"]
            )
            
            ids = (results or {}).get("ids") or []
            if ids:
                self.collection.delete(ids=ids)
                logger.info(f"✅ 文档删除成功: {request.document_id}, 删除分块数: {len(ids)}")
            
            return {
                "success": True,
                "document_id": request.document_id,
                "deleted_chunks": len(ids)
            }
            
        except Exception as e:
            logger.error(f"❌ 删除文档失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_status(self) -> RAGStatus:
        """获取RAG引擎状态"""
        try:
            if not self.initialized:
                return RAGStatus(
                    status="not_initialized",
                    total_documents=0,
                    total_chunks=0,
                    index_size=0
                )
            
            # 获取文档服务状态
            doc_status = await document_service.get_status()
            
            # 获取ChromaDB状态
            collection_count = self.collection.count() if self.collection else 0
            
            return RAGStatus(
                status="healthy" if self.initialized else "initializing",
                total_documents=doc_status["total_documents"],
                total_chunks=doc_status["total_chunks"],
                index_size=collection_count,
                last_updated=doc_status["last_updated"],
                categories=doc_status["categories"]
            )
            
        except Exception as e:
            logger.error(f"❌ 获取状态失败: {e}")
            return RAGStatus(
                status="error",
                total_documents=0,
                total_chunks=0,
                index_size=0
            )
    
    async def get_document_info(self, document_id: str) -> Optional[DocumentInfo]:
        """获取文档信息"""
        try:
            doc = await document_service.get_document(document_id)
            if not doc:
                return None
            
            return DocumentInfo(
                document_id=document_id,
                metadata=doc["metadata"],
                chunk_count=doc["chunk_count"],
                total_size=len(doc["content"]),
                created_at=doc["created_at"],
                updated_at=doc["updated_at"]
            )
            
        except Exception as e:
            logger.error(f"❌ 获取文档信息失败: {e}")
            return None
    
    async def list_documents(self, limit: int = 100, offset: int = 0) -> List[DocumentInfo]:
        """列出所有文档"""
        try:
            all_docs = []
            doc_items = list(document_service.documents.items())[offset:offset + limit]
            
            for doc_id, doc_data in doc_items:
                doc_info = DocumentInfo(
                    document_id=doc_id,
                    metadata=doc_data["metadata"],
                    chunk_count=doc_data["chunk_count"],
                    total_size=len(doc_data["content"]),
                    created_at=doc_data["created_at"],
                    updated_at=doc_data["updated_at"]
                )
                all_docs.append(doc_info)
            
            return all_docs
            
        except Exception as e:
            logger.error(f"❌ 列出文档失败: {e}")
            return []
    
    async def clear_all_documents(self) -> Dict[str, Any]:
        """清空所有文档（危险操作）"""
        if not self.initialized:
            return {"success": False, "error": "引擎未初始化"}
        
        try:
            # 清空ChromaDB集合
            client = self.chroma_client
            collection = self.collection
            if client and collection:
                client.delete_collection(collection.name)
                # 重新创建集合
                self.collection = client.create_collection(
                    name="startup_knowledge",
                    metadata={"description": "创业知识库", "hnsw:space": "cosine"}
                )
            
            # 清空文档服务
            document_service.documents.clear()
            document_service.chunks.clear()
            
            logger.warning("⚠️ 所有文档已清空")
            
            return {
                "success": True,
                "message": "所有文档已清空"
            }
            
        except Exception as e:
            logger.error(f"❌ 清空文档失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def rebuild_index(self) -> Dict[str, Any]:
        """重建索引"""
        if not self.initialized:
            return {"success": False, "error": "引擎未初始化"}
        
        try:
            logger.info("🔄 开始重建索引...")
            start_time = time.time()
            
            # 获取所有分块
            all_chunks = await document_service.get_all_chunks()
            
            if not all_chunks:
                return {
                    "success": True,
                    "message": "没有文档需要重建索引"
                }
            
            # 清空现有集合
            client = self.chroma_client
            collection = self.collection
            if client and collection:
                client.delete_collection(collection.name)
                self.collection = client.create_collection(
                    name="startup_knowledge",
                    metadata={"description": "创业知识库", "hnsw:space": "cosine"}
                )
            
            # 重新添加所有分块
            chunk_texts = [chunk.content for chunk in all_chunks]
            chunk_ids = [chunk.chunk_id for chunk in all_chunks]
            
            # 生成嵌入向量
            embeddings = await embedding_service.batch_encode(chunk_texts)
            
            # 准备元数据
            metadatas = []
            for chunk in all_chunks:
                metadata = {
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                    "category": chunk.metadata.category.value,
                    "title": chunk.metadata.title or "",
                    "source": chunk.metadata.source or "",
                    "created_at": chunk.metadata.created_at.isoformat(),
                    "chunk_size": chunk.chunk_size
                }
                metadatas.append(metadata)
            
            # 批量添加到ChromaDB
            collection = self.collection
            if collection is None:
                raise RuntimeError("Chroma collection is not initialized")
            collection.add(
                embeddings=embeddings.tolist(),
                documents=chunk_texts,
                metadatas=metadatas,
                ids=chunk_ids
            )
            
            rebuild_time = time.time() - start_time
            logger.info(f"✅ 索引重建完成: {len(all_chunks)} 个分块, 耗时: {rebuild_time:.2f}s")
            
            return {
                "success": True,
                "rebuilt_chunks": len(all_chunks),
                "rebuild_time_ms": rebuild_time * 1000,
                "message": f"成功重建索引，处理 {len(all_chunks)} 个分块"
            }
            
        except Exception as e:
            logger.error(f"❌ 重建索引失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_text_index(self):
        """更新文本索引"""
        try:
            if not self.collection:
                return
            
            # 获取所有文档
            if self.collection is None:
                return []
            all_data = self.collection.get(include=["documents"])
            
            if all_data["documents"]:
                documents = all_data["documents"]
                doc_ids = all_data["ids"]
                
                # 重建文本索引
                self.hybrid_retriever.build_text_index(documents, doc_ids)
                logger.info(f"📊 文本索引更新完成: {len(documents)} 个文档")
            
        except Exception as e:
            logger.error(f"❌ 更新文本索引失败: {e}")
    
    async def semantic_search(self, query: str, top_k: int = 10, 
                            category_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """语义搜索 - 专门用于复杂查询理解"""
        if not self.initialized:
            await self.initialize()
        
        try:
            # 使用LLM增强查询理解
            enhanced_query = await rag_llm_service.enhance_query(query)
            
            # 提取查询意图和关键信息
            intent_keywords = self.query_processor.extract_keywords(enhanced_query, topk=15)
            
            # 构建搜索请求
            from models.rag_models import SearchRequest, KnowledgeCategory
            
            category = None
            if category_filter:
                try:
                    category = KnowledgeCategory(category_filter)
                except ValueError:
                    pass
            
            search_request = SearchRequest(
                query=enhanced_query,
                top_k=top_k,
                category_filter=category,
                min_score=0.1,  # 降低阈值以获取更多候选
                include_metadata=True
            )
            
            # 执行搜索
            search_response = await self.search(search_request)
            
            # 转换为字典格式
            results = []
            for result in search_response.results:
                result_dict = {
                    "chunk_id": result.chunk_id,
                    "document_id": result.document_id,
                    "content": result.content,
                    "score": result.score,
                    "chunk_index": result.chunk_index,
                    "matched_keywords": [kw for kw in intent_keywords if kw.lower() in result.content.lower()]
                }
                
                if result.metadata:
                    # 处理metadata，可能是字典或对象
                    if isinstance(result.metadata, dict):
                        result_dict["metadata"] = result.metadata
                    else:
                        created_at_val = getattr(result.metadata, 'created_at', None)
                        if isinstance(created_at_val, (datetime, date)):
                            created_at_str = created_at_val.isoformat()
                        elif isinstance(created_at_val, str):
                            created_at_str = created_at_val
                        else:
                            created_at_str = ''
                        result_dict["metadata"] = {
                            "title": getattr(result.metadata, 'title', ''),
                            "source": getattr(result.metadata, 'source', ''),
                            "category": getattr(result.metadata, 'category', {}).get('value', 'general') if hasattr(result.metadata, 'category') else 'general',
                            "created_at": created_at_str
                        }
                
                results.append(result_dict)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ 语义搜索失败: {e}")
            return []
    
    async def get_similar_documents(self, document_id: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """获取相似文档"""
        try:
            if not self.collection:
                return []
            
            # 获取目标文档的所有分块
            if self.collection is None:
                return []
            target_chunks = self.collection.get(
                where={"document_id": document_id},
                include=["documents", "embeddings", "metadatas"]
            )
            
            if not target_chunks["documents"]:
                return []
            
            # 计算平均嵌入向量
            embeddings = np.array(target_chunks["embeddings"])
            avg_embedding = np.mean(embeddings, axis=0)
            
            # 搜索相似文档
            if self.collection is None:
                return []
            similar_results = self.collection.query(
                query_embeddings=[avg_embedding.tolist()],
                n_results=top_k * 2,  # 获取更多结果以过滤同一文档
                include=["documents", "metadatas", "distances"]
            )
            
            # 过滤掉同一文档的结果
            similar_docs = []
            seen_docs = set()
            
            if similar_results:
                docs_list = (similar_results or {}).get("documents") or []
                metas_list = (similar_results or {}).get("metadatas") or []
                dists_list = (similar_results or {}).get("distances") or []
                if docs_list and docs_list[0]:
                    documents = docs_list[0] or []
                    metadatas = metas_list[0] if metas_list else []
                    distances = dists_list[0] if dists_list else []
                    
                    for doc, metadata, distance in zip(documents, metadatas, distances):
                        doc_id = metadata.get("document_id", "")
                        
                        # 跳过同一文档
                        if doc_id == document_id or doc_id in seen_docs:
                            continue
                        
                        seen_docs.add(doc_id)
                        # 基于测试确认的余弦距离转换
                        if distance <= 0:
                            similarity_score = 1.0
                        elif distance >= 2:
                            similarity_score = 0.0
                        else:
                            similarity_score = 1 - distance / 2
                        
                        # 确保相似度在[0,1]范围内
                        similarity_score = max(0.0, min(1.0, similarity_score))
                        
                        similar_docs.append({
                            "document_id": doc_id,
                            "title": metadata.get("title", ""),
                            "category": metadata.get("category", ""),
                            "similarity": similarity_score,
                            "preview": doc[:200] + "..." if len(doc) > 200 else doc
                        })
                        
                        if len(similar_docs) >= top_k:
                            break
            
            return similar_docs
            
        except Exception as e:
            logger.error(f"❌ 获取相似文档失败: {e}")
            return []
    
    async def cleanup(self):
        """清理资源"""
        logger.info("🔄 清理RAG引擎资源...")
        
        try:
            # 清理嵌入服务
            await embedding_service.cleanup()
            
            # 清理ChromaDB连接
            if self.chroma_client:
                # ChromaDB客户端会自动处理连接清理
                self.chroma_client = None
                self.collection = None
            
            self.initialized = False
            logger.info("✅ RAG引擎资源清理完成")
            
        except Exception as e:
            logger.error(f"❌ 清理RAG引擎资源失败: {e}")


# 全局RAG引擎实例
rag_engine = RAGEngine()