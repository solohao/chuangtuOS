#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文档服务 - 负责文档处理和分块
"""

import uuid
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
from loguru import logger

from models.rag_models import (
    DocumentChunk, DocumentMetadata, DocumentType, 
    KnowledgeCategory, AddDocumentRequest
)


class DocumentService:
    """文档处理服务"""
    
    def __init__(self):
        self.documents: Dict[str, Dict[str, Any]] = {}
        self.chunks: Dict[str, DocumentChunk] = {}
    
    async def add_document(self, request: AddDocumentRequest) -> Dict[str, Any]:
        """
        添加文档并进行分块处理
        
        Args:
            request: 添加文档请求
            
        Returns:
            处理结果
        """
        # 生成文档ID
        document_id = str(uuid.uuid4())
        
        # 处理元数据
        metadata = request.metadata or DocumentMetadata()
        metadata.updated_at = datetime.now()
        
        # 预处理文档内容
        processed_content = self._preprocess_content(
            request.content, 
            request.document_type
        )
        
        # 文档分块
        chunks = self._split_document(
            document_id=document_id,
            content=processed_content,
            metadata=metadata,
            chunk_size=request.chunk_size,
            chunk_overlap=request.chunk_overlap
        )
        
        # 存储文档信息
        self.documents[document_id] = {
            "id": document_id,
            "content": processed_content,
            "metadata": metadata,
            "chunk_count": len(chunks),
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # 存储分块
        for chunk in chunks:
            self.chunks[chunk.chunk_id] = chunk
        
        logger.info(f"✅ 文档添加成功: {document_id}, 分块数: {len(chunks)}")
        
        return {
            "document_id": document_id,
            "chunk_count": len(chunks),
            "total_size": len(processed_content),
            "chunks": [chunk.dict() for chunk in chunks]
        }
    
    def _preprocess_content(self, content: str, doc_type: DocumentType) -> str:
        """
        预处理文档内容
        
        Args:
            content: 原始内容
            doc_type: 文档类型
            
        Returns:
            处理后的内容
        """
        # 基础清理
        processed = content.strip()
        
        # 根据文档类型进行特殊处理
        if doc_type == DocumentType.HTML:
            processed = self._clean_html(processed)
        elif doc_type == DocumentType.MARKDOWN:
            processed = self._clean_markdown(processed)
        
        # 统一换行符
        processed = re.sub(r'\r\n|\r', '\n', processed)
        
        # 清理多余空白
        processed = re.sub(r'\n\s*\n\s*\n', '\n\n', processed)
        processed = re.sub(r'[ \t]+', ' ', processed)
        
        return processed
    
    def _clean_html(self, content: str) -> str:
        """清理HTML内容"""
        # 简单的HTML标签清理
        content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<[^>]+>', '', content)
        content = re.sub(r'&nbsp;', ' ', content)
        content = re.sub(r'&[a-zA-Z]+;', '', content)
        return content
    
    def _clean_markdown(self, content: str) -> str:
        """清理Markdown内容"""
        # 保留基本结构，清理复杂格式
        content = re.sub(r'!\[.*?\]\(.*?\)', '', content)  # 移除图片
        content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', content)  # 链接转为文本
        content = re.sub(r'`{3}[\s\S]*?`{3}', '', content)  # 移除代码块
        content = re.sub(r'`([^`]+)`', r'\1', content)  # 内联代码转为文本
        return content
    
    def _split_document(
        self, 
        document_id: str, 
        content: str, 
        metadata: DocumentMetadata,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> List[DocumentChunk]:
        """
        智能文档分块
        
        Args:
            document_id: 文档ID
            content: 文档内容
            metadata: 文档元数据
            chunk_size: 分块大小
            chunk_overlap: 重叠大小
            
        Returns:
            文档分块列表
        """
        if not content.strip():
            return []
        
        # 按段落分割
        paragraphs = self._split_by_paragraphs(content)
        
        chunks = []
        current_chunk = ""
        chunk_index = 0
        
        for paragraph in paragraphs:
            # 如果当前段落太长，需要进一步分割
            if len(paragraph) > chunk_size:
                # 先保存当前块（如果有内容）
                if current_chunk.strip():
                    chunk = self._create_chunk(
                        document_id, current_chunk.strip(), 
                        metadata, chunk_index, chunk_size, chunk_overlap
                    )
                    chunks.append(chunk)
                    chunk_index += 1
                    current_chunk = ""
                
                # 分割长段落
                long_chunks = self._split_long_paragraph(
                    paragraph, chunk_size, chunk_overlap
                )
                
                for long_chunk in long_chunks:
                    chunk = self._create_chunk(
                        document_id, long_chunk, 
                        metadata, chunk_index, chunk_size, chunk_overlap
                    )
                    chunks.append(chunk)
                    chunk_index += 1
                
            else:
                # 检查添加这个段落是否会超出大小限制
                if len(current_chunk) + len(paragraph) + 1 > chunk_size:
                    # 保存当前块
                    if current_chunk.strip():
                        chunk = self._create_chunk(
                            document_id, current_chunk.strip(), 
                            metadata, chunk_index, chunk_size, chunk_overlap
                        )
                        chunks.append(chunk)
                        chunk_index += 1
                    
                    # 开始新块，考虑重叠
                    if chunk_overlap > 0 and chunks:
                        overlap_text = self._get_overlap_text(current_chunk, chunk_overlap)
                        current_chunk = overlap_text + "\n" + paragraph if overlap_text else paragraph
                    else:
                        current_chunk = paragraph
                else:
                    # 添加到当前块
                    if current_chunk:
                        current_chunk += "\n" + paragraph
                    else:
                        current_chunk = paragraph
        
        # 保存最后一个块
        if current_chunk.strip():
            chunk = self._create_chunk(
                document_id, current_chunk.strip(), 
                metadata, chunk_index, chunk_size, chunk_overlap
            )
            chunks.append(chunk)
        
        return chunks
    
    def _split_by_paragraphs(self, content: str) -> List[str]:
        """按段落分割内容"""
        # 按双换行分割段落
        paragraphs = re.split(r'\n\s*\n', content)
        
        # 清理空段落
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        return paragraphs
    
    def _split_long_paragraph(self, paragraph: str, chunk_size: int, chunk_overlap: int) -> List[str]:
        """分割过长的段落"""
        # 按句子分割
        sentences = re.split(r'[.!?。！？]\s*', paragraph)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if not sentence.strip():
                continue
                
            sentence = sentence.strip() + "。"  # 恢复句号
            
            if len(current_chunk) + len(sentence) > chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    
                    # 处理重叠
                    if chunk_overlap > 0:
                        overlap_text = self._get_overlap_text(current_chunk, chunk_overlap)
                        current_chunk = overlap_text + " " + sentence if overlap_text else sentence
                    else:
                        current_chunk = sentence
                else:
                    # 单个句子就超长，强制分割
                    if len(sentence) > chunk_size:
                        word_chunks = self._split_by_words(sentence, chunk_size)
                        chunks.extend(word_chunks[:-1])
                        current_chunk = word_chunks[-1] if word_chunks else ""
                    else:
                        current_chunk = sentence
            else:
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
        
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _split_by_words(self, text: str, max_size: int) -> List[str]:
        """按词分割文本"""
        words = text.split()
        chunks = []
        current_chunk = ""
        
        for word in words:
            if len(current_chunk) + len(word) + 1 > max_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = word
                else:
                    # 单个词就超长，直接截断
                    chunks.append(word[:max_size])
                    current_chunk = word[max_size:]
            else:
                if current_chunk:
                    current_chunk += " " + word
                else:
                    current_chunk = word
        
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _get_overlap_text(self, text: str, overlap_size: int) -> str:
        """获取重叠文本"""
        if len(text) <= overlap_size:
            return text
        
        # 尝试在句子边界处截取
        sentences = re.split(r'[.!?。！？]\s*', text)
        
        overlap_text = ""
        for sentence in reversed(sentences):
            if not sentence.strip():
                continue
            sentence = sentence.strip() + "。"
            if len(overlap_text) + len(sentence) <= overlap_size:
                overlap_text = sentence + " " + overlap_text if overlap_text else sentence
            else:
                break
        
        # 如果没有合适的句子，直接截取
        if not overlap_text:
            overlap_text = text[-overlap_size:]
        
        return overlap_text.strip()
    
    def _create_chunk(
        self, 
        document_id: str, 
        content: str, 
        metadata: DocumentMetadata,
        chunk_index: int,
        chunk_size: int,
        overlap_size: int
    ) -> DocumentChunk:
        """创建文档分块"""
        chunk_id = f"{document_id}_chunk_{chunk_index}"
        
        return DocumentChunk(
            chunk_id=chunk_id,
            document_id=document_id,
            content=content,
            metadata=metadata,
            chunk_index=chunk_index,
            chunk_size=len(content),
            overlap_size=overlap_size
        )
    
    async def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """获取文档信息"""
        return self.documents.get(document_id)
    
    async def get_document_chunks(self, document_id: str) -> List[DocumentChunk]:
        """获取文档的所有分块"""
        return [
            chunk for chunk in self.chunks.values() 
            if chunk.document_id == document_id
        ]
    
    async def delete_document(self, document_id: str) -> bool:
        """删除文档及其所有分块"""
        if document_id not in self.documents:
            return False
        
        # 删除所有相关分块
        chunk_ids_to_delete = [
            chunk_id for chunk_id, chunk in self.chunks.items()
            if chunk.document_id == document_id
        ]
        
        for chunk_id in chunk_ids_to_delete:
            del self.chunks[chunk_id]
        
        # 删除文档
        del self.documents[document_id]
        
        logger.info(f"✅ 文档删除成功: {document_id}, 删除分块数: {len(chunk_ids_to_delete)}")
        return True
    
    async def get_all_chunks(self) -> List[DocumentChunk]:
        """获取所有分块"""
        return list(self.chunks.values())
    
    async def get_status(self) -> Dict[str, Any]:
        """获取服务状态"""
        categories = {}
        for doc in self.documents.values():
            category = doc["metadata"].category.value
            categories[category] = categories.get(category, 0) + 1
        
        return {
            "total_documents": len(self.documents),
            "total_chunks": len(self.chunks),
            "categories": categories,
            "last_updated": max(
                (doc["updated_at"] for doc in self.documents.values()),
                default=None
            )
        }


# 全局文档服务实例
document_service = DocumentService()