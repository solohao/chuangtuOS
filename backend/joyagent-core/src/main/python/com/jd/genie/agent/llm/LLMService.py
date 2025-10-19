#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM服务 - 集成魔搭平台API
使用OpenAI客户端调用ModelScope API
"""

import os
import json
import asyncio
from typing import Dict, Any, List, Optional, AsyncGenerator
import logging
logger = logging.getLogger(__name__)
from openai import OpenAI


class LLMService:
    """LLM服务类"""
    
    def __init__(self):
        self.api_key = None
        self.base_url = None
        self.default_model = None
        self.glm45_model = None
        self.entrepreneurship_model = None
        self.client = None
        self._initialized = False
        
        # 尝试初始化，但不强制要求环境变量
        self._try_initialize()
    
    def _try_initialize(self):
        """尝试初始化，如果环境变量不可用则延迟到后续调用"""
        # 从环境变量获取配置
        self.api_key = os.getenv("MODELSCOPE_ACCESS_TOKEN")
        self.base_url = os.getenv("MODELSCOPE_API_INFERENCE_URL", "https://api-inference.modelscope.cn/v1")
        self.default_model = os.getenv("DEFAULT_MODEL", "Qwen/Qwen2.5-7B-Instruct")
        
        # 专用模型配置
        self.glm45_model = os.getenv("GLM45_MODEL", "ZhipuAI/GLM-4.5")
        self.entrepreneurship_model = os.getenv("ENTREPRENEURSHIP_GUIDANCE_MODEL", "ZhipuAI/GLM-4.5")
        
        if not self.api_key or self.api_key == "your_modelscope_api_key_here":
            if not self._initialized:  # 只在第一次初始化时警告
                logger.warning("MODELSCOPE_ACCESS_TOKEN not found in environment variables, LLM service will be disabled")
            self.client = None
            self._initialized = False
        else:
            # 创建OpenAI客户端
            try:
                self.client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.base_url
                )
                if not self._initialized:  # 只在首次成功初始化时输出日志
                    logger.info(f"LLM服务初始化成功 - Base URL: {self.base_url}")
                    logger.info(f"默认模型: {self.default_model}")
                    logger.info(f"GLM4.5模型: {self.glm45_model}")
                    logger.info(f"创业引导模型: {self.entrepreneurship_model}")
                self._initialized = True
            except Exception as e:
                logger.error(f"LLM服务初始化失败: {e}")
                self.client = None
                self._initialized = False
    
    def reload_config(self):
        """重新加载配置 - 用于环境变量更新后重新初始化"""
        logger.info("重新加载LLM服务配置...")
        old_initialized = self._initialized
        self._try_initialize()
        
        if not old_initialized and self._initialized:
            logger.info("✅ LLM服务已成功初始化！")
        elif old_initialized and not self._initialized:
            logger.warning("⚠️ LLM服务配置丢失！")
        elif self._initialized:
            logger.info("🔄 LLM服务配置已更新")
    
    def is_available(self) -> bool:
        """检查LLM服务是否可用"""
        if not self._initialized:
            # 尝试重新初始化
            self._try_initialize()
        return self._initialized and self.client is not None
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False
    ) -> Dict[str, Any]:
        """聊天完成接口"""
        try:
            if not self.is_available() or self.client is None:
                return {
                    "error": "LLM service not available: API key not configured"
                }
            
            # 解析模型为非空字符串
            resolved_model: str = model or (self.default_model or "Qwen/Qwen2.5-7B-Instruct")
            
            # 使用OpenAI客户端调用
            response = self.client.chat.completions.create(
                model=resolved_model,
                messages=messages,  # type: ignore
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False
            )
            
            content: Optional[str] = response.choices[0].message.content  # type: ignore[attr-defined]
            
            return {
                "choices": [{
                    "message": {
                        "content": content or ""
                    }
                }],
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens if getattr(response, "usage", None) else 0,
                    "completion_tokens": response.usage.completion_tokens if getattr(response, "usage", None) else 0,
                    "total_tokens": response.usage.total_tokens if getattr(response, "usage", None) else 0
                }
            }
                
        except Exception as e:
            logger.error(f"Chat completion error: {e}")
            return {
                "error": f"Chat completion failed: {str(e)}"
            }
    
    async def generate_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """生成响应（简化接口）"""
        if not self.is_available() or self.client is None:
            return "Error: LLM service not available: API key not configured"
        
        messages: List[Dict[str, str]] = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            # 解析模型为非空字符串
            resolved_model: str = model or (self.default_model or "Qwen/Qwen2.5-7B-Instruct")
            
            # 直接使用OpenAI客户端
            response = self.client.chat.completions.create(
                model=resolved_model,
                messages=messages,  # type: ignore
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False
            )
            
            content: Optional[str] = response.choices[0].message.content  # type: ignore[attr-defined]
            return content or ""
            
        except Exception as e:
            logger.error(f"Generate response error: {e}")
            return f"Error: {str(e)}"
    
    async def generate_response_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> AsyncGenerator[str, None]:
        """流式生成响应"""
        if not self.is_available() or self.client is None:
            yield "Error: LLM service not available: API key not configured"
            return
        
        messages: List[Dict[str, str]] = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            # 解析模型为非空字符串
            resolved_model: str = model or (self.default_model or "Qwen/Qwen2.5-7B-Instruct")
            
            # 使用OpenAI客户端的流式调用
            stream_resp = self.client.chat.completions.create(
                model=resolved_model,
                messages=messages,  # type: ignore
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            for chunk in stream_resp:
                # 有些SDK将delta放在choices[0].delta.content，下同
                delta = getattr(chunk.choices[0], "delta", None)
                piece: Optional[str] = getattr(delta, "content", None) if delta is not None else None
                if piece is not None:
                    yield piece
                    
        except Exception as e:
            logger.error(f"Stream response error: {e}")
            yield f"Error: {str(e)}"
    
    def get_entrepreneurship_model(self) -> str:
        """获取创业引导模型"""
        return (self.entrepreneurship_model or "ZhipuAI/GLM-4.5")
    
    def get_glm45_model(self) -> str:
        """获取GLM4.5模型"""
        return (self.glm45_model or "ZhipuAI/GLM-4.5")


# 全局LLM服务实例 - 使用延迟初始化
llm_service = LLMService()