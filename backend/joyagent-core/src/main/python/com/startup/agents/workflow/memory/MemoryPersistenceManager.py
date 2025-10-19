#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
记忆持久化管理器
管理多层次记忆的存储和检索
"""

import os
import json
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from loguru import logger

from ..ConversationState import ConversationState


class MemoryPersistenceManager:
    """记忆持久化管理器"""
    
    def __init__(self):
        # 存储目录配置
        self.base_dir = os.path.join(os.path.dirname(__file__), "../../../../../../data")
        self.memory_dir = os.path.join(self.base_dir, "memory")
        self.sessions_dir = os.path.join(self.base_dir, "sessions")
        
        # 创建目录结构
        self._init_storage_directories()
        
        # 存储策略配置
        self.storage_strategies = {
            "working_memory": {
                "storage_type": "memory_only",      # 仅内存存储
                "ttl_hours": 2,                     # 2小时过期
                "auto_cleanup": True
            },
            "short_term_memory": {
                "storage_type": "session_file",     # 会话文件存储
                "ttl_days": 7,                      # 7天过期
                "auto_cleanup": True
            },
            "medium_term_memory": {
                "storage_type": "user_profile",     # 用户画像文件
                "ttl_days": 30,                     # 30天过期
                "auto_cleanup": False
            },
            "long_term_memory": {
                "storage_type": "pattern_database", # 模式数据库
                "ttl_days": 365,                    # 1年过期
                "auto_cleanup": False
            }
        }
    
    def _init_storage_directories(self):
        """初始化存储目录结构"""
        directories = [
            self.memory_dir,
            os.path.join(self.memory_dir, "user_profiles"),
            os.path.join(self.memory_dir, "patterns"),
            os.path.join(self.memory_dir, "compressed"),
            os.path.join(self.memory_dir, "temp")
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    async def save_memory_state(self, state: ConversationState, user_id: str = None) -> bool:
        """保存记忆状态"""
        try:
            session_id = state["session_id"]
            
            # 1. 保存工作记忆（仅内存，不持久化）
            # 工作记忆由于是临时性的，不需要持久化
            
            # 2. 保存短期记忆（会话文件）
            await self._save_short_term_memory(state)
            
            # 3. 保存中期记忆（用户画像文件）
            if user_id:
                await self._save_medium_term_memory(state, user_id)
            
            # 4. 保存长期记忆（模式数据库）
            await self._save_long_term_memory(state)
            
            logger.info(f"记忆状态保存完成: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"记忆状态保存失败: {e}")
            return False
    
    async def _save_short_term_memory(self, state: ConversationState):
        """保存短期记忆到会话文件"""
        session_id = state["session_id"]
        short_term_memory = state.get("short_term_memory", [])
        
        if not short_term_memory:
            return
        
        # 保存到会话文件中（扩展现有的会话存储）
        session_file = os.path.join(self.sessions_dir, f"{session_id}.json")
        
        try:
            # 读取现有会话数据
            session_data = {}
            if os.path.exists(session_file):
                with open(session_file, 'r', encoding='utf-8') as f:
                    session_data = json.load(f)
            
            # 更新短期记忆
            session_data["short_term_memory"] = short_term_memory
            session_data["last_memory_update"] = datetime.now().isoformat()
            
            # 保存回文件
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"保存短期记忆失败: {e}")
    
    async def _save_medium_term_memory(self, state: ConversationState, user_id: str):
        """保存中期记忆到用户画像文件"""
        medium_term_memory = state.get("medium_term_memory", {})
        
        if not medium_term_memory:
            return
        
        user_profile_file = os.path.join(
            self.memory_dir, "user_profiles", f"{user_id}.json"
        )
        
        try:
            # 读取现有用户画像
            user_profile = {}
            if os.path.exists(user_profile_file):
                with open(user_profile_file, 'r', encoding='utf-8') as f:
                    user_profile = json.load(f)
            
            # 合并中期记忆
            if "medium_term_memory" not in user_profile:
                user_profile["medium_term_memory"] = {}
            
            # 更新中期记忆（合并而非覆盖）
            for key, memory_data in medium_term_memory.items():
                if key in user_profile["medium_term_memory"]:
                    # 合并会话数据
                    existing_sessions = user_profile["medium_term_memory"][key].get("sessions", [])
                    new_sessions = memory_data.get("sessions", [])
                    
                    # 去重并合并
                    session_ids = {s.get("session_id") for s in existing_sessions}
                    for session in new_sessions:
                        if session.get("session_id") not in session_ids:
                            existing_sessions.append(session)
                    
                    user_profile["medium_term_memory"][key]["sessions"] = existing_sessions
                    user_profile["medium_term_memory"][key]["last_updated"] = datetime.now().isoformat()
                else:
                    user_profile["medium_term_memory"][key] = memory_data
            
            user_profile["last_memory_update"] = datetime.now().isoformat()
            
            # 保存用户画像
            with open(user_profile_file, 'w', encoding='utf-8') as f:
                json.dump(user_profile, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"保存中期记忆失败: {e}")
    
    async def _save_long_term_memory(self, state: ConversationState):
        """保存长期记忆到模式数据库"""
        long_term_memory = state.get("long_term_memory", {})
        
        if not long_term_memory:
            return
        
        # 按模式类型分别保存
        pattern_types = {
            "collaboration": [],
            "validation": [],
            "preference": []
        }
        
        # 分类模式
        for pattern_key, pattern_data in long_term_memory.items():
            if pattern_key.startswith("collaboration_"):
                pattern_types["collaboration"].append({
                    "key": pattern_key,
                    "data": pattern_data
                })
            elif pattern_key.startswith("validation_"):
                pattern_types["validation"].append({
                    "key": pattern_key,
                    "data": pattern_data
                })
            elif pattern_key.startswith("preference_"):
                pattern_types["preference"].append({
                    "key": pattern_key,
                    "data": pattern_data
                })
        
        # 保存各类模式
        for pattern_type, patterns in pattern_types.items():
            if patterns:
                await self._save_pattern_type(pattern_type, patterns)
    
    async def _save_pattern_type(self, pattern_type: str, patterns: List[Dict]):
        """保存特定类型的模式"""
        pattern_file = os.path.join(
            self.memory_dir, "patterns", f"{pattern_type}_patterns.json"
        )
        
        try:
            # 读取现有模式
            existing_patterns = {}
            if os.path.exists(pattern_file):
                with open(pattern_file, 'r', encoding='utf-8') as f:
                    existing_patterns = json.load(f)
            
            # 更新模式（合并或更新）
            for pattern in patterns:
                key = pattern["key"]
                data = pattern["data"]
                
                if key in existing_patterns:
                    # 更新现有模式
                    existing_data = existing_patterns[key]
                    
                    # 增加证据计数
                    existing_data["evidence_count"] = existing_data.get("evidence_count", 0) + 1
                    
                    # 更新置信度（加权平均）
                    old_confidence = existing_data.get("confidence_score", 0.5)
                    new_confidence = data.get("confidence_score", 0.5)
                    evidence_count = existing_data["evidence_count"]
                    
                    existing_data["confidence_score"] = (
                        (old_confidence * (evidence_count - 1) + new_confidence) / evidence_count
                    )
                    
                    existing_data["last_reinforced"] = datetime.now().isoformat()
                    
                    # 合并模式数据
                    existing_data["pattern"].update(data.get("pattern", {}))
                else:
                    # 添加新模式
                    existing_patterns[key] = data
            
            # 保存更新后的模式
            with open(pattern_file, 'w', encoding='utf-8') as f:
                json.dump(existing_patterns, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"保存{pattern_type}模式失败: {e}")
    
    async def load_memory_state(self, session_id: str, user_id: str = None) -> Dict[str, Any]:
        """加载记忆状态"""
        memory_state = {
            "working_memory": {},
            "short_term_memory": [],
            "medium_term_memory": {},
            "long_term_memory": {}
        }
        
        try:
            # 1. 加载短期记忆（从会话文件）
            short_term = await self._load_short_term_memory(session_id)
            if short_term:
                memory_state["short_term_memory"] = short_term
            
            # 2. 加载中期记忆（从用户画像）
            if user_id:
                medium_term = await self._load_medium_term_memory(user_id)
                if medium_term:
                    memory_state["medium_term_memory"] = medium_term
            
            # 3. 加载长期记忆（从模式数据库）
            long_term = await self._load_long_term_memory()
            if long_term:
                memory_state["long_term_memory"] = long_term
            
            logger.info(f"记忆状态加载完成: {session_id}")
            
        except Exception as e:
            logger.error(f"记忆状态加载失败: {e}")
        
        return memory_state
    
    async def _load_short_term_memory(self, session_id: str) -> List[Dict]:
        """从会话文件加载短期记忆"""
        session_file = os.path.join(self.sessions_dir, f"{session_id}.json")
        
        if not os.path.exists(session_file):
            return []
        
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
                return session_data.get("short_term_memory", [])
        except Exception as e:
            logger.error(f"加载短期记忆失败: {e}")
            return []
    
    async def _load_medium_term_memory(self, user_id: str) -> Dict[str, Any]:
        """从用户画像加载中期记忆"""
        user_profile_file = os.path.join(
            self.memory_dir, "user_profiles", f"{user_id}.json"
        )
        
        if not os.path.exists(user_profile_file):
            return {}
        
        try:
            with open(user_profile_file, 'r', encoding='utf-8') as f:
                user_profile = json.load(f)
                return user_profile.get("medium_term_memory", {})
        except Exception as e:
            logger.error(f"加载中期记忆失败: {e}")
            return {}
    
    async def _load_long_term_memory(self) -> Dict[str, Any]:
        """从模式数据库加载长期记忆"""
        long_term_memory = {}
        
        pattern_files = [
            "collaboration_patterns.json",
            "validation_patterns.json", 
            "preference_patterns.json"
        ]
        
        for pattern_file in pattern_files:
            file_path = os.path.join(self.memory_dir, "patterns", pattern_file)
            
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        patterns = json.load(f)
                        long_term_memory.update(patterns)
                except Exception as e:
                    logger.error(f"加载{pattern_file}失败: {e}")
        
        return long_term_memory
    
    async def cleanup_expired_memories(self):
        """清理过期记忆"""
        logger.info("开始清理过期记忆")
        
        try:
            # 清理过期的短期记忆
            await self._cleanup_short_term_memories()
            
            # 清理过期的中期记忆
            await self._cleanup_medium_term_memories()
            
            # 清理低置信度的长期记忆
            await self._cleanup_long_term_memories()
            
            logger.info("过期记忆清理完成")
            
        except Exception as e:
            logger.error(f"清理过期记忆失败: {e}")
    
    async def _cleanup_short_term_memories(self):
        """清理过期的短期记忆"""
        ttl_days = self.storage_strategies["short_term_memory"]["ttl_days"]
        cutoff_date = datetime.now() - timedelta(days=ttl_days)
        
        # 遍历所有会话文件
        for filename in os.listdir(self.sessions_dir):
            if filename.endswith(".json"):
                file_path = os.path.join(self.sessions_dir, filename)
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        session_data = json.load(f)
                    
                    # 过滤过期的短期记忆
                    short_term_memory = session_data.get("short_term_memory", [])
                    filtered_memory = []
                    
                    for memory_item in short_term_memory:
                        timestamp_str = memory_item.get("timestamp", "")
                        if timestamp_str:
                            try:
                                timestamp = datetime.fromisoformat(timestamp_str)
                                if timestamp > cutoff_date:
                                    filtered_memory.append(memory_item)
                            except:
                                # 如果时间戳解析失败，保留该记忆项
                                filtered_memory.append(memory_item)
                    
                    # 如果有变化，更新文件
                    if len(filtered_memory) != len(short_term_memory):
                        session_data["short_term_memory"] = filtered_memory
                        
                        with open(file_path, 'w', encoding='utf-8') as f:
                            json.dump(session_data, f, ensure_ascii=False, indent=2)
                        
                        logger.info(f"清理了 {len(short_term_memory) - len(filtered_memory)} 个过期短期记忆")
                
                except Exception as e:
                    logger.error(f"清理会话文件 {filename} 失败: {e}")
    
    def get_storage_statistics(self) -> Dict[str, Any]:
        """获取存储统计信息"""
        stats = {
            "storage_directories": {
                "base_dir": self.base_dir,
                "memory_dir": self.memory_dir,
                "sessions_dir": self.sessions_dir
            },
            "file_counts": {},
            "storage_sizes": {},
            "last_updated": datetime.now().isoformat()
        }
        
        try:
            # 统计会话文件
            if os.path.exists(self.sessions_dir):
                session_files = [f for f in os.listdir(self.sessions_dir) if f.endswith('.json')]
                stats["file_counts"]["sessions"] = len(session_files)
            
            # 统计用户画像文件
            user_profiles_dir = os.path.join(self.memory_dir, "user_profiles")
            if os.path.exists(user_profiles_dir):
                profile_files = [f for f in os.listdir(user_profiles_dir) if f.endswith('.json')]
                stats["file_counts"]["user_profiles"] = len(profile_files)
            
            # 统计模式文件
            patterns_dir = os.path.join(self.memory_dir, "patterns")
            if os.path.exists(patterns_dir):
                pattern_files = [f for f in os.listdir(patterns_dir) if f.endswith('.json')]
                stats["file_counts"]["patterns"] = len(pattern_files)
            
        except Exception as e:
            logger.error(f"获取存储统计失败: {e}")
            stats["error"] = str(e)
        
        return stats


# 创建全局实例
memory_persistence_manager = MemoryPersistenceManager()