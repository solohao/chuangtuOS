#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG服务的LLM集成 - 使用GLM4.5进行知识增强
"""

import os
import asyncio
from typing import List, Dict, Any, Optional, AsyncGenerator
from pathlib import Path
from loguru import logger
from openai import OpenAI
from dotenv import load_dotenv


class RAGLLMService:
    """RAG专用LLM服务"""
    
    def __init__(self):
        self.client = None
        self.api_key = None
        self.base_url = None
        self.glm45_model = None
        # 新增：查询扩展专用的轻量级模型
        self.query_expansion_model = None
        self._initialized = False
    
    def _load_config(self):
        """加载配置文件"""
        try:
            # 获取项目根目录
            current_file = Path(__file__)
            project_root = current_file.parent.parent.parent.parent
            config_dir = project_root / "config"
            
            # 尝试加载配置文件
            env_files = [
                project_root / ".env",  # 使用根目录下的.env文件（由配置构建脚本生成）
            ]
            
            for env_file in env_files:
                if env_file.exists():
                    logger.info(f"📄 LLM服务加载配置文件: {env_file}")
                    load_dotenv(env_file, override=True)
                    break
                    
        except Exception as e:
            logger.warning(f"加载配置文件失败: {e}")
            pass
    
    def _ensure_initialized(self):
        """确保服务已初始化"""
        if self._initialized:
            return
        
        # 加载配置文件
        self._load_config()
        
        # 从环境变量获取配置
        self.api_key = os.getenv("MODELSCOPE_ACCESS_TOKEN")
        self.base_url = os.getenv("MODELSCOPE_API_INFERENCE_URL", "https://api-inference.modelscope.cn/v1")
        self.glm45_model = os.getenv("GLM45_MODEL", "ZhipuAI/GLM-4.5")
        # 查询扩展专用轻量级模型（更快的响应速度）
        self.query_expansion_model = os.getenv("QUERY_EXPANSION_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")
        
        if not self.api_key or self.api_key == "your_modelscope_api_key_here":
            logger.warning("MODELSCOPE_ACCESS_TOKEN not found or using default value, GLM4.5 service will be disabled")
            self.client = None
        else:
            # 创建OpenAI客户端
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
            logger.info(f"RAG LLM服务初始化成功 - 主模型: {self.glm45_model}, 查询扩展模型: {self.query_expansion_model}")
        
        self._initialized = True
    
    async def enhance_query(self, query: str, context: str = "") -> str:
        """
        使用GLM4.5增强查询 - 基于RAGFlow的查询增强策略
        
        Args:
            query: 原始查询
            context: 上下文信息
            
        Returns:
            增强后的查询
        """
        self._ensure_initialized()
        if not self.client or not self.glm45_model:
            return query
        
        system_prompt = """你是一个专业的创业政策查询优化助手。你的任务是将用户的查询转换为更适合知识库搜索的形式。

优化策略：
1. 识别查询类型（政策咨询、资金申请、创业指导等）
2. 提取核心关键词和相关概念
3. 补充相关的专业术语和同义词
4. 考虑创业政策的常见表达方式
5. 保持查询的准确性和可搜索性

常见的创业政策关键词包括：
- 资金类：补贴、资助、扶持、投资、融资、贷款、奖励
- 申请类：申报、办理、条件、要求、流程、材料
- 政策类：政策、办法、规定、措施、支持、优惠
- 主体类：企业、创业者、初创公司、小微企业
- 阶段类：初创期、成长期、发展期

请直接输出优化后的查询，不要包含其他解释："""
        
        user_prompt = f"""查询: {query}

请将上述查询改写为更适合搜索的关键词组合。要求：
1. 保持核心含义
2. 添加相关同义词
3. 只输出改写后的文本，不要其他内容"""
        if context:
            user_prompt += f"\n相关上下文: {context}"
        
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.chat.completions.create(  # type: ignore
                    model=self.glm45_model or "ZhipuAI/GLM-4.5",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.3,
                    max_tokens=300
                )
            )
            
            content = response.choices[0].message.content
            if not content:
                return query
            enhanced_query = content.strip()
            
            # 🔍 完整显示AI返回内容用于调试分析
            logger.info(f"🤖 GLM4.5完整返回内容:")
            logger.info(f"  原始内容: {repr(enhanced_query)}")
            logger.info(f"  内容长度: {len(enhanced_query)}")
            logger.info(f"  是否为空: {not enhanced_query}")
            logger.info(f"  前50字符: {enhanced_query[:50]}")
            
            # 清理可能的格式问题
            if enhanced_query.startswith('```') and enhanced_query.endswith('```'):
                enhanced_query = enhanced_query[3:-3].strip()
                logger.info(f"  清理代码块后: {enhanced_query}")
            if enhanced_query.startswith('"') and enhanced_query.endswith('"'):
                enhanced_query = enhanced_query[1:-1].strip()
                logger.info(f"  清理引号后: {enhanced_query}")
            
            # 验证增强结果的质量
            if not enhanced_query or len(enhanced_query) < 2 or enhanced_query.lower() == query.lower():
                logger.warning(f"查询增强结果为空或相同，使用原查询: {query}")
                logger.info(f"  判断条件: 长度={len(enhanced_query)}, 是否相同={enhanced_query.lower() == query.lower()}")
                return query
            
            # 如果增强后的查询过长，截取合理长度
            if len(enhanced_query) > len(query) * 4:
                enhanced_query = enhanced_query[:len(query) * 4]
            
            logger.debug(f"查询增强: {query} -> {enhanced_query}")
            return enhanced_query
            
        except Exception as e:
            logger.error(f"查询增强失败: {e}")
            return query
    
    async def fast_query_expansion(self, query: str, num_variants: int = 3) -> List[str]:
        """
        快速查询扩展 - 使用轻量级模型，专门优化速度
        
        Args:
            query: 原始查询
            num_variants: 扩展变体数量（默认3个，比原来的6个少）
            
        Returns:
            扩展查询列表
        """
        self._ensure_initialized()
        if not self.client or not self.query_expansion_model:
            return [query]
        
        # 简化的prompt，减少LLM处理时间
        system_prompt = """你是查询扩展助手。将用户查询改写为2-3个不同表达方式，用于搜索政策文档。

要求：
1. 保持核心含义
2. 使用同义词
3. 每行一个变体
4. 不要编号
5. 不要解释"""
        
        user_prompt = f"查询: {query}\n\n请提供{num_variants}个搜索变体："
        
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.chat.completions.create(
                    model=self.query_expansion_model,  # 使用轻量级模型
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.3,
                    max_tokens=150,  # 减少最大token数
                    timeout=10  # 设置10秒超时
                )
            )
            
            content = response.choices[0].message.content
            if not content:
                return [query]
            
            # 解析扩展结果
            expanded_queries = []
            lines = content.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                # 清理格式
                line = re.sub(r'^\d+[.\-\s]*', '', line)
                line = re.sub(r'^[•\-\*]\s*', '', line)
                
                if line and len(line) > 2:
                    expanded_queries.append(line)
            
            # 确保包含原查询
            if query not in expanded_queries:
                expanded_queries.insert(0, query)
            
            # 限制数量
            expanded_queries = list(dict.fromkeys(expanded_queries))[:num_variants + 1]
            
            logger.info(f"🚀 快速查询扩展完成: {query} -> {len(expanded_queries)}个变体")
            return expanded_queries
            
        except Exception as e:
            logger.error(f"快速查询扩展失败: {e}")
            return [query]
    
    async def analyze_query_intent(self, query: str) -> Dict[str, Any]:
        """
        分析查询意图 
        
        Args:
            query: 用户查询
            
        Returns:
            意图分析结果
        """
        self._ensure_initialized()
        if not self.client or not self.glm45_model:
            return {
                "query_type": "general",
                "entities": [],
                "user_need": query,
                "urgency": "medium",
                "keywords": []
            }
        
        system_prompt = """你是一个专业的查询意图分析助手。请分析用户查询的意图和关键信息。

分析维度：
1. 查询类型：政策咨询、资金申请、创业指导、流程咨询、条件查询、其他
2. 关键实体：地区、行业、政策类型、企业类型等
3. 用户需求：具体想了解什么信息
4. 紧急程度：高（急需）、中（一般）、低（了解）
5. 关键词：提取最重要的搜索关键词

请以JSON格式返回分析结果，确保JSON格式正确：
{
    "query_type": "查询类型",
    "entities": ["关键实体1", "关键实体2"],
    "user_need": "用户具体需求描述",
    "urgency": "紧急程度",
    "keywords": ["关键词1", "关键词2", "关键词3"]
}"""
        
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.chat.completions.create(  # type: ignore
                    model=self.glm45_model or "ZhipuAI/GLM-4.5",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"请分析这个查询的意图: {query}"}
                    ],
                    temperature=0.1,
                    max_tokens=300
                )
            )
            
            content = response.choices[0].message.content
            if not content:
                return {
                    "query_type": "general",
                    "entities": [],
                    "user_need": query,
                    "urgency": "medium",
                    "keywords": []
                }
            result = content.strip()
            
            # 🔍 完整显示AI意图分析返回内容
            logger.info(f"🧠 GLM4.5意图分析完整返回:")
            logger.info(f"  原始内容: {repr(result)}")
            logger.info(f"  内容长度: {len(result)}")
            logger.info(f"  前100字符: {result[:100]}")
            
            # 尝试解析JSON响应
            import json
            try:
                intent_data = json.loads(result)
                logger.debug(f"查询意图分析完成: {intent_data}")
                return intent_data
            except json.JSONDecodeError:
                logger.warning(f"JSON解析失败，使用默认分析结果: {result}")
                # 如果JSON解析失败，返回基本分析
                return {
                    "query_type": "general",
                    "entities": [],
                    "user_need": query,
                    "urgency": "medium",
                    "keywords": query.split()[:5]  # 简单分词作为关键词
                }
                
        except Exception as e:
            logger.error(f"查询意图分析失败: {e}")
            return {
                "query_type": "general",
                "entities": [],
                "user_need": query,
                "urgency": "medium",
                "keywords": []
            }
    
    async def generate_answer(
        self, 
        query: str, 
        context_chunks: List[str],
        max_tokens: int = 1000
    ) -> str:
        """
        基于检索到的上下文生成答案
        
        Args:
            query: 用户查询
            context_chunks: 检索到的相关文档片段
            max_tokens: 最大生成长度
            
        Returns:
            生成的答案
        """
        self._ensure_initialized()
        if not self.client or not self.glm45_model:
            return "GLM4.5服务不可用，无法生成答案。"
        
        # 构建上下文
        context = "\n\n".join([f"文档片段{i+1}:\n{chunk}" for i, chunk in enumerate(context_chunks)])
        
        system_prompt = """你是一个专业的创业指导助手，基于提供的知识库内容回答用户问题。

回答要求：
1. 基于提供的文档片段回答问题
2. 如果文档中没有相关信息，明确说明
3. 回答要准确、专业、有条理
4. 适当引用文档内容
5. 提供实用的建议

请基于以下知识库内容回答用户问题。"""
        
        user_prompt = f"""知识库内容：
{context}

用户问题：{query}

请基于上述知识库内容回答用户问题。"""
        
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.chat.completions.create(  # type: ignore
                    model=self.glm45_model or "ZhipuAI/GLM-4.5",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=max_tokens
                )
            )
            
            content = response.choices[0].message.content
            if not content:
                return "GLM4.5返回空内容，无法生成答案。"
            answer = content.strip()
            logger.info(f"GLM4.5生成答案完成，长度: {len(answer)}")
            return answer
            
        except Exception as e:
            logger.error(f"GLM4.5生成答案失败: {e}")
            return f"生成答案时出现错误: {str(e)}"
    
    async def generate_answer_stream(
        self, 
        query: str, 
        context_chunks: List[str],
        max_tokens: int = 1000
    ) -> AsyncGenerator[str, None]:
        """
        流式生成答案
        
        Args:
            query: 用户查询
            context_chunks: 检索到的相关文档片段
            max_tokens: 最大生成长度
            
        Yields:
            答案片段
        """
        self._ensure_initialized()
        if not self.client or not self.glm45_model:
            yield "GLM4.5服务不可用，无法生成答案。"
            return
        
        # 构建上下文
        context = "\n\n".join([f"文档片段{i+1}:\n{chunk}" for i, chunk in enumerate(context_chunks)])
        
        system_prompt = """你是一个专业的创业指导助手，基于提供的知识库内容回答用户问题。

回答要求：
1. 基于提供的文档片段回答问题
2. 如果文档中没有相关信息，明确说明
3. 回答要准确、专业、有条理
4. 适当引用文档内容
5. 提供实用的建议

请基于以下知识库内容回答用户问题。"""
        
        user_prompt = f"""知识库内容：
{context}

用户问题：{query}

请基于上述知识库内容回答用户问题。"""
        
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.chat.completions.create(  # type: ignore
                    model=self.glm45_model or "ZhipuAI/GLM-4.5",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=max_tokens,
                    stream=True
                )
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"GLM4.5流式生成失败: {e}")
            yield f"生成答案时出现错误: {str(e)}"
    
    async def summarize_documents(self, documents: List[str], max_length: int = 500) -> str:
        """
        总结文档内容
        
        Args:
            documents: 文档列表
            max_length: 最大总结长度
            
        Returns:
            文档总结
        """
        self._ensure_initialized()
        if not self.client or not self.glm45_model or not documents:
            return ""
        
        # 合并文档
        combined_text = "\n\n".join(documents)
        
        # 如果文档太长，截取前部分
        if len(combined_text) > 4000:
            combined_text = combined_text[:4000] + "..."
        
        system_prompt = f"""你是一个专业的文档总结助手。请将提供的文档内容总结为不超过{max_length}字的摘要。

总结要求：
1. 提取核心要点
2. 保持逻辑清晰
3. 突出重要信息
4. 语言简洁明了"""
        
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.chat.completions.create(  # type: ignore
                    model=self.glm45_model or "ZhipuAI/GLM-4.5",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"请总结以下文档内容：\n\n{combined_text}"}
                    ],
                    temperature=0.5,
                    max_tokens=max_length
                )
            )
            
            content = response.choices[0].message.content
            if not content:
                return "文档总结失败：GLM4.5返回空内容"
            summary = content.strip()
            logger.info(f"文档总结完成，长度: {len(summary)}")
            return summary
            
        except Exception as e:
            logger.error(f"文档总结失败: {e}")
            return "文档总结失败"
    
    async def get_status(self) -> Dict[str, Any]:
        """获取服务状态"""
        self._ensure_initialized()
        return {
            "service": "RAG LLM Service",
            "model": self.glm45_model,
            "api_configured": self.client is not None,
            "base_url": self.base_url
        }


# 全局RAG LLM服务实例
rag_llm_service = RAGLLMService()