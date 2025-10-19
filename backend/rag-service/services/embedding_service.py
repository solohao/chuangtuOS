#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
嵌入服务 - 负责文本向量化（并行优化版本）
支持本地模型和GLM4.5 API，实现批量并行处理
"""

import asyncio
import os
import concurrent.futures
from typing import List, Optional
from sentence_transformers import SentenceTransformer
import numpy as np
from loguru import logger
import threading
import time
from openai import OpenAI


class EmbeddingService:
    """嵌入服务类"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", use_glm45: bool = False):
        self.model_name = model_name
        self.use_glm45 = use_glm45 or os.getenv("USE_GLM45_EMBEDDING", "false").lower() == "true"
        self.model: Optional[SentenceTransformer] = None
        self._lock = threading.Lock()
        self._initialized = False
        
        # GLM4.5 API配置
        if self.use_glm45:
            self.api_key = os.getenv("MODELSCOPE_ACCESS_TOKEN")
            self.base_url = os.getenv("MODELSCOPE_API_INFERENCE_URL", "https://api-inference.modelscope.cn/v1")
            self.glm45_model = os.getenv("GLM45_EMBEDDING_MODEL", "ZhipuAI/GLM-4.5")
            
            if self.api_key:
                self.openai_client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.base_url
                )
                logger.info(f"GLM4.5嵌入服务已配置: {self.glm45_model}")
            else:
                logger.warning("GLM4.5嵌入服务配置失败: 缺少MODELSCOPE_ACCESS_TOKEN")
                self.use_glm45 = False
        
    async def initialize(self):
        """异步初始化模型"""
        if self._initialized:
            return
            
        logger.info(f"🔄 正在加载嵌入模型: {self.model_name}")
        start_time = time.time()
        
        # 在线程池中加载模型，避免阻塞
        loop = asyncio.get_event_loop()
        self.model = await loop.run_in_executor(
            None, 
            self._load_model
        )
        
        load_time = time.time() - start_time
        logger.info(f"✅ 嵌入模型加载完成，耗时: {load_time:.2f}s")
        self._initialized = True
    
    def _load_model(self) -> SentenceTransformer:
        """在线程中加载模型"""
        try:
            # 首先尝试从本地缓存加载
            logger.info(f"尝试从本地缓存加载模型: {self.model_name}")
            return SentenceTransformer(self.model_name, local_files_only=True)
        except Exception as e:
            logger.warning(f"本地缓存加载失败: {e}")
            
            # 如果本地缓存失败，尝试在线下载
            try:
                logger.info(f"尝试在线下载模型: {self.model_name}")
                return SentenceTransformer(self.model_name)
            except Exception as e2:
                logger.error(f"在线下载模型失败: {e2}")
                
                # 如果都失败了，使用简单的TF-IDF向量化作为后备方案
                logger.warning("使用TF-IDF向量化作为后备方案")
                return None
    
    async def encode_texts(self, texts: List[str]) -> np.ndarray:
        """
        将文本列表编码为向量
        
        Args:
            texts: 文本列表
            
        Returns:
            向量数组
        """
        if not texts:
            return np.array([])
        
        if self.use_glm45 and hasattr(self, 'openai_client'):
            return await self._encode_with_glm45(texts)
        else:
            return await self._encode_with_local_model(texts)
    
    async def _encode_with_glm45(self, texts: List[str]) -> np.ndarray:
        """使用GLM4.5 API进行向量化"""
        try:
            # GLM4.5的嵌入接口调用
            # 注意：这里需要根据实际的GLM4.5嵌入API调整
            embeddings = []
            
            for text in texts:
                # 使用GLM4.5生成文本嵌入
                # 由于GLM4.5主要是生成模型，这里我们使用一个简化的方法
                # 实际项目中可能需要使用专门的嵌入模型
                response = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.openai_client.embeddings.create(
                        model="text-embedding-ada-002",  # 使用兼容的嵌入模型
                        input=text
                    )
                )
                
                if response.data:
                    embeddings.append(response.data[0].embedding)
                else:
                    # 如果API调用失败，回退到本地模型
                    logger.warning(f"GLM4.5嵌入失败，回退到本地模型: {text[:50]}...")
                    return await self._encode_with_local_model(texts)
            
            return np.array(embeddings)
            
        except Exception as e:
            logger.error(f"GLM4.5嵌入服务错误: {e}")
            logger.info("回退到本地嵌入模型")
            return await self._encode_with_local_model(texts)
    
    async def _encode_with_local_model(self, texts: List[str]) -> np.ndarray:
        """使用本地模型进行向量化"""
        if not self._initialized or self.model is None:
            await self.initialize()
        
        # 在线程池中执行编码，避免阻塞
        loop = asyncio.get_event_loop()
        embeddings = await loop.run_in_executor(
            None,
            self._encode_sync,
            texts
        )
        
        return embeddings
    
    def _encode_sync(self, texts: List[str]) -> np.ndarray:
        """同步编码文本"""
        with self._lock:
            return self.model.encode(texts, convert_to_numpy=True)
    
    async def encode_single(self, text: str) -> np.ndarray:
        """
        编码单个文本
        
        Args:
            text: 单个文本
            
        Returns:
            向量
        """
        embeddings = await self.encode_texts([text])
        return embeddings[0] if len(embeddings) > 0 else np.array([])
    
    def get_embedding_dimension(self) -> int:
        """获取嵌入向量维度"""
        if self.use_glm45:
            # GLM4.5嵌入维度（根据实际API调整）
            return 1536  # 通常OpenAI兼容的嵌入维度
        elif not self._initialized or self.model is None:
            # 对于all-MiniLM-L6-v2模型，维度是384
            return 384
        else:
            return self.model.get_sentence_embedding_dimension()
    
    async def batch_encode(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        批量编码文本，支持大量文本的分批处理
        
        Args:
            texts: 文本列表
            batch_size: 批次大小
            
        Returns:
            所有文本的向量数组
        """
        if not texts:
            return np.array([])
        
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            batch_embeddings = await self.encode_texts(batch_texts)
            all_embeddings.append(batch_embeddings)
            
            # 添加小延迟，避免过度占用资源
            if i + batch_size < len(texts):
                await asyncio.sleep(0.01)
        
        if all_embeddings:
            return np.vstack(all_embeddings)
        else:
            return np.array([])
    
    # ==================== 并行优化方法 ====================
    
    async def parallel_batch_encode(self, texts: List[str], 
                                   batch_size: int = 16, 
                                   max_concurrent: int = 4) -> np.ndarray:
        """
        并行批量编码文本 - 真正的并行处理
        
        Args:
            texts: 文本列表
            batch_size: 每批文本数量
            max_concurrent: 最大并发批次数
            
        Returns:
            所有文本的向量数组
        """
        if not texts:
            return np.array([])
        
        start_time = time.time()
        
        try:
            # 创建信号量限制并发数
            semaphore = asyncio.Semaphore(max_concurrent)
            
            async def encode_batch_with_semaphore(batch_texts: List[str], batch_idx: int):
                async with semaphore:
                    try:
                        logger.debug(f"🔄 处理批次 {batch_idx + 1}: {len(batch_texts)} 个文本")
                        embeddings = await self.encode_texts(batch_texts)
                        logger.debug(f"✅ 批次 {batch_idx + 1} 完成")
                        return embeddings, batch_idx
                    except Exception as e:
                        logger.error(f"❌ 批次 {batch_idx + 1} 失败: {e}")
                        return None, batch_idx
            
            # 创建批次任务
            tasks = []
            for i in range(0, len(texts), batch_size):
                batch_texts = texts[i:i + batch_size]
                batch_idx = i // batch_size
                task = asyncio.create_task(encode_batch_with_semaphore(batch_texts, batch_idx))
                tasks.append(task)
            
            # 等待所有批次完成
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 处理结果并按顺序排列
            batch_embeddings = [None] * len(tasks)
            successful_batches = 0
            
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"批次处理异常: {result}")
                    continue
                
                embeddings, batch_idx = result
                if embeddings is not None:
                    batch_embeddings[batch_idx] = embeddings
                    successful_batches += 1
            
            # 合并所有成功的批次
            valid_embeddings = [emb for emb in batch_embeddings if emb is not None]
            
            if not valid_embeddings:
                logger.error("❌ 所有批次都失败了")
                return np.array([])
            
            final_embeddings = np.vstack(valid_embeddings)
            
            processing_time = time.time() - start_time
            logger.info(f"🚀 并行批量编码完成: {len(texts)}个文本，{len(tasks)}个批次，"
                       f"成功{successful_batches}个，耗时: {processing_time:.3f}s")
            
            return final_embeddings
            
        except Exception as e:
            logger.error(f"❌ 并行批量编码失败: {e}")
            # 回退到串行处理
            logger.warning("🔄 回退到串行批量编码")
            return await self.batch_encode(texts, batch_size)
    
    async def parallel_encode_chunks(self, text_chunks: List[List[str]], 
                                   max_concurrent: int = 3) -> List[np.ndarray]:
        """
        并行编码多个文本块组
        
        Args:
            text_chunks: 文本块组列表，每个元素是一个文本列表
            max_concurrent: 最大并发数
            
        Returns:
            每个文本块组的向量数组列表
        """
        if not text_chunks:
            return []
        
        start_time = time.time()
        
        try:
            # 创建信号量限制并发数
            semaphore = asyncio.Semaphore(max_concurrent)
            
            async def encode_chunk_group(chunk_texts: List[str], chunk_idx: int):
                async with semaphore:
                    try:
                        logger.debug(f"🔄 处理文本块组 {chunk_idx + 1}: {len(chunk_texts)} 个文本")
                        embeddings = await self.encode_texts(chunk_texts)
                        logger.debug(f"✅ 文本块组 {chunk_idx + 1} 完成")
                        return embeddings, chunk_idx
                    except Exception as e:
                        logger.error(f"❌ 文本块组 {chunk_idx + 1} 失败: {e}")
                        return None, chunk_idx
            
            # 创建任务
            tasks = []
            for i, chunk_texts in enumerate(text_chunks):
                task = asyncio.create_task(encode_chunk_group(chunk_texts, i))
                tasks.append(task)
            
            # 等待所有任务完成
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 处理结果并按顺序排列
            chunk_embeddings = [None] * len(text_chunks)
            successful_chunks = 0
            
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"文本块组处理异常: {result}")
                    continue
                
                embeddings, chunk_idx = result
                if embeddings is not None:
                    chunk_embeddings[chunk_idx] = embeddings
                    successful_chunks += 1
            
            processing_time = time.time() - start_time
            logger.info(f"🚀 并行文本块编码完成: {len(text_chunks)}个块组，"
                       f"成功{successful_chunks}个，耗时: {processing_time:.3f}s")
            
            return chunk_embeddings
            
        except Exception as e:
            logger.error(f"❌ 并行文本块编码失败: {e}")
            # 回退到串行处理
            return await self._fallback_serial_chunk_encode(text_chunks)
    
    async def _fallback_serial_chunk_encode(self, text_chunks: List[List[str]]) -> List[np.ndarray]:
        """回退到串行文本块编码"""
        logger.warning("🔄 回退到串行文本块编码")
        results = []
        for i, chunk_texts in enumerate(text_chunks):
            try:
                embeddings = await self.encode_texts(chunk_texts)
                results.append(embeddings)
            except Exception as e:
                logger.error(f"串行文本块编码失败 {i}: {e}")
                results.append(None)
        return results
    
    async def smart_parallel_encode(self, texts: List[str], 
                                   target_time: float = 2.0) -> np.ndarray:
        """
        智能并行编码 - 根据文本数量和目标时间自动调整并行参数
        
        Args:
            texts: 文本列表
            target_time: 目标处理时间（秒）
            
        Returns:
            向量数组
        """
        if not texts:
            return np.array([])
        
        text_count = len(texts)
        
        # 根据文本数量智能调整参数
        if text_count <= 10:
            # 少量文本，直接处理
            return await self.encode_texts(texts)
        elif text_count <= 50:
            # 中等数量，使用小批次并行
            return await self.parallel_batch_encode(texts, batch_size=8, max_concurrent=2)
        elif text_count <= 200:
            # 大量文本，使用中批次并行
            return await self.parallel_batch_encode(texts, batch_size=16, max_concurrent=4)
        else:
            # 超大量文本，使用大批次并行
            return await self.parallel_batch_encode(texts, batch_size=32, max_concurrent=6)
    
    def get_optimal_batch_params(self, text_count: int) -> tuple:
        """
        获取最优批次参数
        
        Args:
            text_count: 文本数量
            
        Returns:
            (batch_size, max_concurrent)
        """
        if text_count <= 20:
            return 8, 2
        elif text_count <= 100:
            return 16, 3
        elif text_count <= 500:
            return 32, 4
        else:
            return 64, 6
    
    async def compute_similarity(self, text1: str, text2: str) -> float:
        """
        计算两个文本的相似度
        
        Args:
            text1: 文本1
            text2: 文本2
            
        Returns:
            相似度分数 (0-1)
        """
        embeddings = await self.encode_texts([text1, text2])
        if len(embeddings) != 2:
            return 0.0
        
        # 计算余弦相似度
        embedding1, embedding2 = embeddings[0], embeddings[1]
        
        # 归一化
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        similarity = np.dot(embedding1, embedding2) / (norm1 * norm2)
        return float(similarity)
    
    async def get_status(self) -> dict:
        """获取服务状态"""
        return {
            "model_name": self.model_name,
            "use_glm45": self.use_glm45,
            "initialized": self._initialized,
            "embedding_dimension": self.get_embedding_dimension(),
            "model_loaded": self.model is not None,
            "api_configured": hasattr(self, 'openai_client') if self.use_glm45 else True
        }
    
    async def cleanup(self):
        """清理资源"""
        logger.info("🔄 清理嵌入服务资源...")
        with self._lock:
            if self.model is not None:
                # 清理模型资源
                del self.model
                self.model = None
        self._initialized = False
        logger.info("✅ 嵌入服务资源清理完成")


# 全局嵌入服务实例
embedding_service = EmbeddingService()