#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级重排序器 
"""

import math
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
from collections import defaultdict
from loguru import logger

from .prompt_templates import prompt_manager
from .advanced_query_processor import advanced_query_processor


class FeatureExtractor:
    """特征提取器 - 多维度特征提取"""
    
    def __init__(self):
        self.importance_weights = {
            'title': 10.0,      # 标题权重
            'important_kwd': 30.0,  # 重要关键词权重  
            'question': 20.0,   # 问题权重
            'content': 2.0      # 内容权重
        }
    
    def extract_document_features(self, doc_content: str, doc_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """提取文档特征"""
        # 基础分词
        tokens = advanced_query_processor.tokenizer.enhanced_tokenize(doc_content)
        
        # 提取标题特征
        title = doc_metadata.get('title', '')
        title_tokens = advanced_query_processor.tokenizer.enhanced_tokenize(title) if title else []
        
        # 提取重要关键词（从内容中提取高权重词汇）
        weighted_keywords = advanced_query_processor.tokenizer.extract_weighted_keywords(doc_content, topk=10)
        important_keywords = [kw for kw, weight in weighted_keywords if weight > 1.5]
        
        # 计算文档长度特征
        doc_length = len(tokens)
        
        # 计算专业术语密度
        professional_term_count = sum(1 for token in tokens 
                                    if token in advanced_query_processor.tokenizer.professional_terms)
        professional_density = professional_term_count / max(doc_length, 1)
        
        return {
            'content_tokens': tokens,
            'title_tokens': title_tokens,
            'important_keywords': important_keywords,
            'doc_length': doc_length,
            'professional_density': professional_density,
            'weighted_tokens': self._build_weighted_token_list(tokens, title_tokens, important_keywords)
        }
    
    def _build_weighted_token_list(self, content_tokens: List[str], 
                                  title_tokens: List[str], 
                                  important_keywords: List[str]) -> List[str]:
        """构建加权词汇列表 - 借鉴RAGFlow的做法"""
        weighted_tokens = []
        
        # 内容词汇（权重1）
        weighted_tokens.extend(content_tokens)
        
        # 标题词汇（权重10）
        weighted_tokens.extend(title_tokens * 10)
        
        # 重要关键词（权重30）
        weighted_tokens.extend(important_keywords * 30)
        
        return weighted_tokens


class RankFeatureCalculator:
    """排序特征计算器"""
    
    def __init__(self):
        self.feature_weights = {
            'recency': 0.1,        # 时效性权重
            'authority': 0.2,      # 权威性权重
            'completeness': 0.15,  # 完整性权重
            'relevance': 0.55      # 相关性权重（主要权重）
        }
    
    def calculate_rank_features(self, doc_features: Dict[str, Any], 
                               doc_metadata: Dict[str, Any],
                               query_features: Dict[str, Any]) -> float:
        """计算排序特征分数"""
        scores = {}
        
        # 1. 时效性分数
        scores['recency'] = self._calculate_recency_score(doc_metadata)
        
        # 2. 权威性分数
        scores['authority'] = self._calculate_authority_score(doc_metadata)
        
        # 3. 完整性分数
        scores['completeness'] = self._calculate_completeness_score(doc_features)
        
        # 4. 相关性分数
        scores['relevance'] = self._calculate_relevance_score(doc_features, query_features)
        
        # 加权求和
        total_score = sum(scores[feature] * self.feature_weights[feature] 
                         for feature in scores)
        
        return total_score
    
    def _calculate_recency_score(self, doc_metadata: Dict[str, Any]) -> float:
        """计算时效性分数"""
        try:
            from datetime import datetime, timedelta
            
            created_at = doc_metadata.get('created_at', '')
            if not created_at:
                return 0.5  # 中等分数
            
            if isinstance(created_at, str):
                # 解析时间字符串
                doc_time = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            else:
                doc_time = created_at
            
            now = datetime.now()
            age_days = (now - doc_time.replace(tzinfo=None)).days
            
            # 时效性衰减函数：最近30天内得分较高
            if age_days <= 30:
                return 1.0
            elif age_days <= 180:
                return 0.8 - (age_days - 30) / 150 * 0.3  # 线性衰减
            else:
                return 0.5
                
        except Exception:
            return 0.5
    
    def _calculate_authority_score(self, doc_metadata: Dict[str, Any]) -> float:
        """计算权威性分数"""
        source = doc_metadata.get('source', '').lower()
        category = doc_metadata.get('category', '').lower()
        
        # 权威来源加分
        authority_sources = ['政府', '官方', '政策', '法规', '通知', '公告']
        authority_score = 0.6  # 基础分数
        
        for auth_keyword in authority_sources:
            if auth_keyword in source or auth_keyword in str(category):
                authority_score += 0.1
        
        return min(authority_score, 1.0)
    
    def _calculate_completeness_score(self, doc_features: Dict[str, Any]) -> float:
        """计算完整性分数"""
        doc_length = doc_features.get('doc_length', 0)
        professional_density = doc_features.get('professional_density', 0)
        
        # 长度分数（适中长度得分最高）
        if 50 <= doc_length <= 500:
            length_score = 1.0
        elif doc_length < 50:
            length_score = doc_length / 50.0
        else:
            length_score = max(0.5, 1.0 - (doc_length - 500) / 1000.0)
        
        # 专业性分数
        professional_score = min(1.0, professional_density * 5)
        
        return (length_score + professional_score) / 2
    
    def _calculate_relevance_score(self, doc_features: Dict[str, Any], 
                                  query_features: Dict[str, Any]) -> float:
        """计算相关性分数"""
        query_tokens = query_features.get('tokens', [])
        doc_weighted_tokens = doc_features.get('weighted_tokens', [])
        
        if not query_tokens or not doc_weighted_tokens:
            return 0.0
        
        # 计算词汇重叠度
        query_set = set(query_tokens)
        doc_set = set(doc_weighted_tokens)
        
        intersection = len(query_set & doc_set)
        union = len(query_set | doc_set)
        
        jaccard_similarity = intersection / max(union, 1)
        
        # 重要词汇匹配加权
        important_matches = 0
        for token in query_tokens:
            if token in advanced_query_processor.tokenizer.professional_terms:
                if token in doc_weighted_tokens:
                    important_matches += 2  # 重要词汇匹配加权
        
        relevance_score = jaccard_similarity + important_matches * 0.1
        return min(relevance_score, 1.0)


class AdvancedReranker:
    """高级重排序器"""
    
    def __init__(self):
        self.feature_extractor = FeatureExtractor()
        self.rank_calculator = RankFeatureCalculator()
    
    async def rerank_with_features(self, scored_results: List[Tuple[str, float]], 
                                  doc_mapping: Dict[str, Any],
                                  original_query: str) -> List[Tuple[str, float]]:
        """使用多层次特征进行重排序"""
        try:
            if len(scored_results) <= 1:
                return scored_results
            
            # 提取查询特征
            query_features = {
                'tokens': advanced_query_processor.extract_keywords(original_query),
                'type': advanced_query_processor.detect_query_type(original_query)
            }
            
            # 为每个文档计算特征分数
            enhanced_results = []
            for chunk_id, base_score in scored_results:
                doc_info = doc_mapping.get(chunk_id, {})
                doc_content = doc_info.get('document', '')
                doc_metadata = doc_info.get('metadata', {})
                
                # 提取文档特征
                doc_features = self.feature_extractor.extract_document_features(
                    doc_content, doc_metadata
                )
                
                # 计算排序特征分数
                feature_score = self.rank_calculator.calculate_rank_features(
                    doc_features, doc_metadata, query_features
                )
                
                # 融合基础分数和特征分数
                final_score = self._fuse_scores(base_score, feature_score)
                enhanced_results.append((chunk_id, final_score))
            
            # 按最终分数排序
            enhanced_results.sort(key=lambda x: x[1], reverse=True)
            
            logger.info(f"🎯 多层次特征重排序完成，处理了{len(enhanced_results)}个结果")
            return enhanced_results
            
        except Exception as e:
            logger.error(f"❌ 多层次特征重排序失败: {e}")
            return scored_results
    
    def _fuse_scores(self, base_score: float, feature_score: float, 
                    base_weight: float = 0.7, feature_weight: float = 0.3) -> float:
        """融合基础分数和特征分数"""
        return base_score * base_weight + feature_score * feature_weight
    
    async def rerank_with_llm_and_features(self, scored_results: List[Tuple[str, float]], 
                                          doc_mapping: Dict[str, Any],
                                          original_query: str) -> List[Tuple[str, float]]:
        """结合LLM和特征的综合重排序"""
        try:
            # 首先使用特征重排序
            feature_ranked = await self.rerank_with_features(
                scored_results, doc_mapping, original_query
            )
            
            # 如果结果太少，直接返回特征排序结果
            if len(feature_ranked) <= 8:
                return feature_ranked
            
            # 对前20个结果使用LLM精细重排序（扩大候选范围）
            top_candidates = feature_ranked[:20]
            
            # 构建LLM重排序提示
            query_type = advanced_query_processor.detect_query_type(original_query)
            candidates_text = self._build_candidates_text(top_candidates, doc_mapping)
            
            prompt = prompt_manager.render_rerank_prompt(
                user_query=original_query,
                candidates_text=candidates_text,
                query_type=query_type
            )
            
            # 使用LLM重排序
            from services.llm_service import rag_llm_service
            response = await rag_llm_service.generate_answer(prompt, [])
            
            # 解析LLM排序结果
            llm_ordered = self._parse_llm_ranking(response, top_candidates)
            
            # 保留剩余结果
            remaining_results = feature_ranked[20:]
            
            # 合并结果
            final_results = llm_ordered + remaining_results
            
            logger.info(f"🤖 LLM+特征综合重排序完成，LLM重排了前{len(llm_ordered)}个结果")
            return final_results
            
        except Exception as e:
            logger.warning(f"⚠️ LLM+特征重排序失败，回退到特征重排序: {e}")
            return await self.rerank_with_features(scored_results, doc_mapping, original_query)
    
    def _build_candidates_text(self, candidates: List[Tuple[str, float]], 
                              doc_mapping: Dict[str, Any]) -> str:
        """构建候选文档文本 - 智能截取版"""
        candidates_text = ""
        max_length_per_doc = max(200, 6000 // len(candidates))  # 动态调整每个文档的长度
        
        for i, (chunk_id, score) in enumerate(candidates):
            doc_info = doc_mapping.get(chunk_id, {})
            content = doc_info.get('document', '')
            metadata = doc_info.get('metadata', {})
            
            # 智能截取：优先保留开头和包含关键词的部分
            if len(content) > max_length_per_doc:
                # 保留开头部分
                truncated = content[:max_length_per_doc-50]
                # 如果有标题，加上标题信息
                title = metadata.get('title', '')
                if title and len(title) < 50:
                    doc_text = f"[{title}] {truncated}..."
                else:
                    doc_text = f"{truncated}..."
            else:
                title = metadata.get('title', '')
                if title and len(title) < 50:
                    doc_text = f"[{title}] {content}"
                else:
                    doc_text = content
            
            candidates_text += f"【文档{i+1}】(相似度:{score:.3f})\n{doc_text}\n\n"
        
        return candidates_text
    
    def _parse_llm_ranking(self, response: str, candidates: List[Tuple[str, float]]) -> List[Tuple[str, float]]:
        """解析LLM排序结果"""
        try:
            # 提取排序序列
            order_str = response.strip().split('\n')[0]
            order_indices = []
            
            for x in order_str.split(','):
                x = x.strip()
                if x.isdigit():
                    idx = int(x) - 1  # 转为0基索引
                    if 0 <= idx < len(candidates):
                        order_indices.append(idx)
            
            # 按LLM排序重新组织
            reordered = []
            used_indices = set()
            
            # 先添加LLM排序的结果
            for idx in order_indices:
                if idx not in used_indices:
                    chunk_id, base_score = candidates[idx]
                    # 给LLM排序的结果适当加权
                    boosted_score = min(1.0, base_score + 0.05)
                    reordered.append((chunk_id, boosted_score))
                    used_indices.add(idx)
            
            # 添加剩余结果
            for i, (chunk_id, score) in enumerate(candidates):
                if i not in used_indices:
                    reordered.append((chunk_id, score))
            
            return reordered
            
        except Exception as e:
            logger.warning(f"⚠️ LLM排序结果解析失败: {e}")
            return candidates


# 全局实例
advanced_reranker = AdvancedReranker() 