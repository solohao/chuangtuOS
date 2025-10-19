#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级查询处理器 - 并行优化版本
"""

import re
import math
import asyncio
import time
import numpy as np
from typing import List, Dict, Any, Tuple
from collections import defaultdict, Counter
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import jieba
import jieba.analyse
from loguru import logger

from .prompt_templates import prompt_manager


class AdvancedTokenizer:
    """高级分词器 - 借鉴RAGFlow的分词技术"""
    
    def __init__(self):
        # 政策领域专业术语词典
        self.professional_terms = {
            "在孵企业", "孵化器", "众创空间", "科技企业孵化器", "创业担保贷款",
            "高新技术企业", "科技型中小企业", "专精特新", "小巨人企业",
            "毕业条件", "退出机制", "资格认定", "申请条件", "认定标准",
            "营业收入", "投资额", "风险投资", "天使投资", "技术先进型服务企业",
            "创业生活补贴", "租房补贴", "人才引进", "创业扶持", "政策支持"
        }
        
        # 停用词集合
        self.stopwords = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', 
            '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', 
            '好', '自己', '这', '个', '中', '为', '与', '及', '等', '或', '但', '而', 
            '如', '所', '以', '可', '能', '将', '其', '对', '于', '从', '被', '把', 
            '让', '使', '给', '向', '由', '按', '根据', '通过', '关于'
        }
        
        # 将专业术语添加到jieba词典
        for term in self.professional_terms:
            jieba.add_word(term, freq=1000, tag='nt')
        
        # 术语权重映射
        self.term_weights = self._build_term_weights()
    
    def _build_term_weights(self) -> Dict[str, float]:
        """构建术语权重映射"""
        weights = {}
        
        # 高权重术语（核心政策术语）
        high_weight_terms = [
            "创业担保贷款", "高新技术企业", "科技型中小企业", "专精特新",
            "孵化器", "众创空间", "在孵企业", "毕业条件", "申请条件"
        ]
        for term in high_weight_terms:
            weights[term] = 3.0
        
        # 中权重术语（重要业务术语）
        medium_weight_terms = [
            "创业生活补贴", "租房补贴", "人才引进", "创业扶持", "政策支持",
            "营业收入", "投资额", "风险投资", "天使投资"
        ]
        for term in medium_weight_terms:
            weights[term] = 2.0
        
        # 一般术语权重为1.0
        return weights
    
    def enhanced_tokenize(self, text: str) -> List[str]:
        """增强分词 - 结合专业术语和权重"""
        # 预处理：全角转半角，繁体转简体
        text = self._normalize_text(text)
        
        # 使用jieba进行分词
        tokens = jieba.lcut(text)
        
        # 过滤和处理
        processed_tokens = []
        for token in tokens:
            token = token.strip()
            if len(token) > 1 and token not in self.stopwords:
                processed_tokens.append(token)
        
        return processed_tokens
    
    def _normalize_text(self, text: str) -> str:
        """文本标准化"""
        # 全角转半角
        result = ""
        for char in text:
            num = ord(char)
            if num == 12288:  # 全角空格
                num = 32
            elif 65281 <= num <= 65374:  # 全角字符
                num -= 65248
            result += chr(num)
        
        # 去除特殊字符，保留中英文和数字
        result = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', ' ', result)
        result = re.sub(r'\s+', ' ', result.strip())
        
        return result
    
    def extract_weighted_keywords(self, text: str, topk: int = 15) -> List[Tuple[str, float]]:
        """提取带权重的关键词"""
        tokens = self.enhanced_tokenize(text)
        
        # 计算TF权重
        token_counts = Counter(tokens)
        total_tokens = len(tokens)
        
        weighted_keywords = []
        for token, count in token_counts.items():
            tf = count / total_tokens
            
            # 应用专业术语权重
            term_weight = self.term_weights.get(token, 1.0)
            
            # 长度权重（更长的术语可能更重要）
            length_weight = min(2.0, len(token) / 3.0)
            
            final_weight = tf * term_weight * length_weight
            weighted_keywords.append((token, final_weight))
        
        # 按权重排序并返回topk
        weighted_keywords.sort(key=lambda x: x[1], reverse=True)
        return weighted_keywords[:topk]


class HybridSimilarityCalculator:
    """混合相似度计算器 - 借鉴RAGFlow的算法"""
    
    def __init__(self):
        self.tokenizer = AdvancedTokenizer()
    
    def calculate_hybrid_similarity(self, query_embedding: np.ndarray, 
                                   doc_embeddings: List[np.ndarray],
                                   query_tokens: List[str],
                                   doc_tokens_list: List[List[str]],
                                   vector_weight: float = 0.7,
                                   token_weight: float = 0.3) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        计算混合相似度
        
        Args:
            query_embedding: 查询向量
            doc_embeddings: 文档向量列表
            query_tokens: 查询词元
            doc_tokens_list: 文档词元列表
            vector_weight: 向量权重
            token_weight: 词元权重
            
        Returns:
            (混合相似度, 词元相似度, 向量相似度)
        """
        # 计算向量相似度
        if len(doc_embeddings) > 0:
            try:
                # 确保所有嵌入向量都是numpy数组，并且形状一致
                doc_embeddings_list = []
                for emb in doc_embeddings:
                    if isinstance(emb, np.ndarray):
                        # 确保是一维数组
                        emb_flat = emb.flatten()
                        doc_embeddings_list.append(emb_flat)
                    elif isinstance(emb, list):
                        # 如果是列表，转换为numpy数组
                        emb_array = np.array(emb, dtype=np.float32).flatten()
                        doc_embeddings_list.append(emb_array)
                    else:
                        # 其他类型，尝试转换
                        emb_array = np.array(emb, dtype=np.float32).flatten()
                        doc_embeddings_list.append(emb_array)
                
                # 检查是否所有向量长度一致
                if doc_embeddings_list:
                    first_len = len(doc_embeddings_list[0])
                    if not all(len(emb) == first_len for emb in doc_embeddings_list):
                        logger.warning("文档嵌入向量长度不一致，使用零填充")
                        max_len = max(len(emb) for emb in doc_embeddings_list)
                        doc_embeddings_list = [
                            np.pad(emb, (0, max_len - len(emb)), 'constant') 
                            for emb in doc_embeddings_list
                        ]
                
                # 转换为二维数组 (n_samples, n_features)
                doc_embeddings_array = np.array(doc_embeddings_list, dtype=np.float32)
                query_embedding_2d = query_embedding.reshape(1, -1).astype(np.float32)
                
                vector_similarities = cosine_similarity(query_embedding_2d, doc_embeddings_array)[0]
                
            except Exception as e:
                logger.error(f"向量相似度计算失败: {e}")
                vector_similarities = np.array([])
        else:
            vector_similarities = np.array([])
        
        # 计算词元相似度
        token_similarities = self._calculate_token_similarity(query_tokens, doc_tokens_list)
        
        # 混合相似度
        if len(vector_similarities) > 0 and len(token_similarities) > 0:
            # 确保长度一致
            min_len = min(len(vector_similarities), len(token_similarities))
            vector_similarities = vector_similarities[:min_len]
            token_similarities = np.array(token_similarities[:min_len])
            
            hybrid_similarities = (vector_similarities * vector_weight + 
                                 token_similarities * token_weight)
        else:
            hybrid_similarities = vector_similarities if len(vector_similarities) > 0 else np.array(token_similarities)
        
        return hybrid_similarities, np.array(token_similarities), vector_similarities
    
    def _calculate_token_similarity(self, query_tokens: List[str], 
                                   doc_tokens_list: List[List[str]]) -> List[float]:
        """计算词元相似度 - 基于加权匹配"""
        query_weighted_tokens = self.tokenizer.extract_weighted_keywords(" ".join(query_tokens))
        query_token_weights = {token: weight for token, weight in query_weighted_tokens}
        
        similarities = []
        for doc_tokens in doc_tokens_list:
            doc_weighted_tokens = self.tokenizer.extract_weighted_keywords(" ".join(doc_tokens))
            doc_token_weights = {token: weight for token, weight in doc_weighted_tokens}
            
            # 计算加权交集
            intersection_weight = 0.0
            query_total_weight = sum(query_token_weights.values()) + 1e-9
            
            for token, query_weight in query_token_weights.items():
                if token in doc_token_weights:
                    # 使用查询权重和文档权重的几何平均
                    intersection_weight += math.sqrt(query_weight * doc_token_weights[token])
            
            similarity = intersection_weight / query_total_weight
            similarities.append(similarity)
        
        return similarities


class AdvancedQueryProcessor:
    """高级查询处理器 - 并行优化版本"""
    
    def __init__(self):
        self.tokenizer = AdvancedTokenizer()
        self.similarity_calculator = HybridSimilarityCalculator()
    
    def preprocess_query(self, query: str) -> str:
        """查询预处理"""
        return self.tokenizer._normalize_text(query)
    
    def extract_keywords(self, query: str, topk: int = 15) -> List[str]:
        """提取关键词"""
        weighted_keywords = self.tokenizer.extract_weighted_keywords(query, topk)
        return [keyword for keyword, _ in weighted_keywords]
    
    async def expand_query_with_llm(self, query: str) -> List[str]:
        """使用LLM进行智能查询扩展 - 优化版本（使用轻量级模型）"""
        try:
            from services.llm_service import rag_llm_service
            
            # 首先尝试使用快速查询扩展（轻量级模型）
            try:
                expanded_queries = await rag_llm_service.fast_query_expansion(query, num_variants=3)
                if len(expanded_queries) > 1:  # 如果成功扩展
                    logger.info(f"🚀 快速查询扩展成功: {query} -> {len(expanded_queries)}个变体")
                    return expanded_queries
            except Exception as e:
                logger.warning(f"⚠️ 快速查询扩展失败，回退到标准扩展: {e}")
            
            # 回退到原有的复杂扩展方法
            # 检测查询类型
            is_incubation_query = any(term in query for term in ["在孵", "孵化", "毕业", "退出"])
            is_policy_query = any(term in query for term in ["政策", "条件", "要求", "标准", "申请"])
            
            # 使用新的提示词模板
            prompt = prompt_manager.render_query_expansion(
                original_query=query,
                num_variants=4,  # 减少到4个变体
                is_incubation_query=is_incubation_query,
                is_policy_query=is_policy_query
            )
            
            # 使用LLM生成查询扩展
            response = await rag_llm_service.generate_answer(prompt, [])
            
            # 解析响应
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
            expanded_queries = list(dict.fromkeys(expanded_queries))[:5]  # 减少到5个
            
            logger.info(f"🔄 标准查询扩展: {query} -> {len(expanded_queries)}个变体")
            return expanded_queries
            
        except Exception as e:
            logger.warning(f"⚠️ 查询扩展失败: {e}")
            return [query]
    
    def detect_query_type(self, query: str) -> str:
        """检测查询类型"""
        condition_keywords = ["条件", "要求", "标准", "资格", "申请条件", "认定条件"]
        process_keywords = ["流程", "步骤", "程序", "如何", "怎么", "办理", "申报"]
        
        if any(keyword in query for keyword in condition_keywords):
            return "condition"
        elif any(keyword in query for keyword in process_keywords):
            return "process"
        else:
            return "general"
    
    async def extract_keywords_with_llm(self, query: str, topk: int = 10) -> List[str]:
        """使用LLM提取关键词"""
        try:
            from services.llm_service import rag_llm_service
            
            prompt = prompt_manager.render_keyword_extraction(
                query_text=query,
                topn=topk
            )
            
            response = await rag_llm_service.generate_answer(prompt, [])
            
            # 解析关键词
            keywords = []
            for keyword in response.strip().split(','):
                keyword = keyword.strip()
                if keyword:
                    keywords.append(keyword)
            
            return keywords[:topk]
            
        except Exception as e:
            logger.warning(f"⚠️ LLM关键词提取失败: {e}")
            return self.extract_keywords(query, topk)
    
    # ==================== 并行优化方法 ====================
    
    async def parallel_query_processing(self, query: str) -> Dict[str, Any]:
        """
        并行查询处理 - 同时执行预处理、关键词提取和查询扩展
        
        Args:
            query: 原始查询
            
        Returns:
            包含所有处理结果的字典
        """
        start_time = time.time()
        
        try:
            # 创建并行任务
            tasks = {
                'preprocess': asyncio.create_task(self._preprocess_async(query)),
                'keywords': asyncio.create_task(self._extract_keywords_async(query)),
                'expand': asyncio.create_task(self.expand_query_with_llm(query)),
                'query_type': asyncio.create_task(self._detect_query_type_async(query))
            }
            
            # 等待所有任务完成
            results = await asyncio.gather(*tasks.values(), return_exceptions=True)
            
            # 处理结果
            processed_results = {}
            for i, (key, task) in enumerate(tasks.items()):
                if isinstance(results[i], Exception):
                    logger.error(f"并行任务 {key} 失败: {results[i]}")
                    # 提供默认值
                    if key == 'preprocess':
                        processed_results[key] = self.preprocess_query(query)
                    elif key == 'keywords':
                        processed_results[key] = self.extract_keywords(query)
                    elif key == 'expand':
                        processed_results[key] = [query]
                    elif key == 'query_type':
                        processed_results[key] = self.detect_query_type(query)
                else:
                    processed_results[key] = results[i]
            
            processing_time = time.time() - start_time
            logger.info(f"🚀 并行查询处理完成，耗时: {processing_time:.3f}s")
            
            return {
                'processed_query': processed_results['preprocess'],
                'keywords': processed_results['keywords'],
                'expanded_queries': processed_results['expand'],
                'query_type': processed_results['query_type'],
                'processing_time': processing_time
            }
            
        except Exception as e:
            logger.error(f"❌ 并行查询处理失败: {e}")
            # 回退到串行处理
            return await self._fallback_serial_processing(query)
    
    async def _preprocess_async(self, query: str) -> str:
        """异步查询预处理"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.preprocess_query, query)
    
    async def _extract_keywords_async(self, query: str) -> List[str]:
        """异步关键词提取"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.extract_keywords, query)
    
    async def _detect_query_type_async(self, query: str) -> str:
        """异步查询类型检测"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.detect_query_type, query)
    
    async def _fallback_serial_processing(self, query: str) -> Dict[str, Any]:
        """回退到串行处理"""
        logger.warning("🔄 回退到串行查询处理")
        start_time = time.time()
        
        processed_query = self.preprocess_query(query)
        keywords = self.extract_keywords(query)
        expanded_queries = await self.expand_query_with_llm(query)
        query_type = self.detect_query_type(query)
        
        processing_time = time.time() - start_time
        
        return {
            'processed_query': processed_query,
            'keywords': keywords,
            'expanded_queries': expanded_queries,
            'query_type': query_type,
            'processing_time': processing_time
        }
    
    async def parallel_multi_query_expansion(self, queries: List[str]) -> List[List[str]]:
        """
        并行多查询扩展
        
        Args:
            queries: 查询列表
            
        Returns:
            每个查询的扩展结果列表
        """
        if not queries:
            return []
        
        start_time = time.time()
        
        try:
            # 创建并行任务
            tasks = [
                asyncio.create_task(self.expand_query_with_llm(query))
                for query in queries
            ]
            
            # 等待所有任务完成
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 处理结果
            expanded_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"查询扩展失败 {queries[i]}: {result}")
                    expanded_results.append([queries[i]])  # 回退到原查询
                else:
                    expanded_results.append(result)
            
            processing_time = time.time() - start_time
            logger.info(f"🚀 并行多查询扩展完成，处理{len(queries)}个查询，耗时: {processing_time:.3f}s")
            
            return expanded_results
            
        except Exception as e:
            logger.error(f"❌ 并行多查询扩展失败: {e}")
            # 回退到串行处理
            return await self._fallback_serial_multi_expansion(queries)
    
    async def _fallback_serial_multi_expansion(self, queries: List[str]) -> List[List[str]]:
        """回退到串行多查询扩展"""
        logger.warning("🔄 回退到串行多查询扩展")
        results = []
        for query in queries:
            try:
                expanded = await self.expand_query_with_llm(query)
                results.append(expanded)
            except Exception as e:
                logger.error(f"串行查询扩展失败 {query}: {e}")
                results.append([query])
        return results


# 全局实例
advanced_query_processor = AdvancedQueryProcessor() 