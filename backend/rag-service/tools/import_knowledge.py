#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识库导入工具
支持批量导入各种格式的文档到RAG知识库
"""

import os
import sys
import asyncio
import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional
from loguru import logger

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent))

from client.rag_client import RAGClient
from models.rag_models import KnowledgeCategory


class KnowledgeImporter:
    """知识库导入器"""
    
    def __init__(self, rag_service_url: str = None):
        if rag_service_url is None:
            rag_service_url = os.getenv('RAG_SERVICE_URL', 'http://localhost:1603')
        self.rag_client = RAGClient(rag_service_url)
        self.supported_extensions = {'.txt', '.md', '.json', '.csv'}
        self.stats = {
            'total_files': 0,
            'successful': 0,
            'failed': 0,
            'skipped': 0
        }
    
    async def import_file(self, file_path: Path, category: str = "general") -> Dict[str, Any]:
        """
        导入单个文件
        
        Args:
            file_path: 文件路径
            category: 知识分类
            
        Returns:
            导入结果
        """
        try:
            # 检查文件是否存在
            if not file_path.exists():
                return {"success": False, "error": "文件不存在"}
            
            # 检查文件扩展名
            if file_path.suffix.lower() not in self.supported_extensions:
                return {"success": False, "error": f"不支持的文件格式: {file_path.suffix}"}
            
            # 读取文件内容
            content = await self._read_file_content(file_path)
            if not content:
                return {"success": False, "error": "文件内容为空"}
            
            # 添加到知识库
            result = await self.rag_client.add_document(
                content=content,
                title=file_path.stem,
                category=category,
                source=str(file_path)
            )
            
            return result
            
        except Exception as e:
            logger.error(f"导入文件失败 {file_path}: {e}")
            return {"success": False, "error": str(e)} 
   async def _read_file_content(self, file_path: Path) -> str:
        """
        读取文件内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件内容
        """
        try:
            # 尝试不同的编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read().strip()
                        if content:
                            logger.debug(f"成功读取文件 {file_path} (编码: {encoding})")
                            return content
                except UnicodeDecodeError:
                    continue
            
            logger.warning(f"无法读取文件 {file_path}: 编码问题")
            return ""
            
        except Exception as e:
            logger.error(f"读取文件失败 {file_path}: {e}")
            return ""
    
    async def import_directory(
        self, 
        directory: Path, 
        category: str = "general",
        recursive: bool = True
    ) -> Dict[str, Any]:
        """
        导入目录中的所有文档
        
        Args:
            directory: 目录路径
            category: 知识分类
            recursive: 是否递归导入子目录
            
        Returns:
            导入结果统计
        """
        if not directory.exists() or not directory.is_dir():
            logger.error(f"目录不存在: {directory}")
            return {"success": False, "error": "目录不存在"}
        
        logger.info(f"开始导入目录: {directory}")
        
        # 获取所有文件
        files = self._get_files_from_directory(directory, recursive)
        self.stats['total_files'] = len(files)
        
        logger.info(f"找到 {len(files)} 个文件")
        
        # 批量导入
        for i, file_path in enumerate(files, 1):
            logger.info(f"导入进度: {i}/{len(files)} - {file_path.name}")
            
            result = await self.import_file(file_path, category)
            
            if result.get("success", False):
                self.stats['successful'] += 1
                logger.success(f"✅ 导入成功: {file_path.name}")
            else:
                self.stats['failed'] += 1
                logger.error(f"❌ 导入失败: {file_path.name} - {result.get('error', '未知错误')}")
            
            # 添加小延迟，避免过度占用资源
            await asyncio.sleep(0.1)
        
        return {
            "success": True,
            "stats": self.stats.copy()
        }    def
 _get_files_from_directory(self, directory: Path, recursive: bool = True) -> List[Path]:
        """
        获取目录中的所有支持的文件
        
        Args:
            directory: 目录路径
            recursive: 是否递归
            
        Returns:
            文件路径列表
        """
        files = []
        
        if recursive:
            # 递归获取所有文件
            for file_path in directory.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                    files.append(file_path)
        else:
            # 只获取当前目录的文件
            for file_path in directory.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                    files.append(file_path)
        
        # 按文件名排序
        files.sort(key=lambda x: x.name)
        return files
    
    async def import_from_config(self, config_file: Path) -> Dict[str, Any]:
        """
        从配置文件导入知识库
        
        Args:
            config_file: 配置文件路径
            
        Returns:
            导入结果
        """
        try:
            import json
            
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            total_stats = {
                'total_files': 0,
                'successful': 0,
                'failed': 0,
                'skipped': 0
            }
            
            # 处理每个导入任务
            for task in config.get('import_tasks', []):
                source_path = Path(task['source'])
                category = task.get('category', 'general')
                recursive = task.get('recursive', True)
                
                logger.info(f"处理导入任务: {source_path} -> {category}")
                
                if source_path.is_file():
                    result = await self.import_file(source_path, category)
                    total_stats['total_files'] += 1
                    if result.get("success", False):
                        total_stats['successful'] += 1
                    else:
                        total_stats['failed'] += 1
                elif source_path.is_dir():
                    result = await self.import_directory(source_path, category, recursive)
                    if result.get("success", False):
                        stats = result['stats']
                        for key in total_stats:
                            total_stats[key] += stats.get(key, 0)
                else:
                    logger.warning(f"跳过不存在的路径: {source_path}")
                    total_stats['skipped'] += 1
            
            return {
                "success": True,
                "stats": total_stats
            }
            
        except Exception as e:
            logger.error(f"从配置文件导入失败: {e}")
            return {"success": False, "error": str(e)}    de
f print_stats(self):
        """打印导入统计信息"""
        print(f"\n📊 导入统计:")
        print(f"  总文件数: {self.stats['total_files']}")
        print(f"  成功导入: {self.stats['successful']}")
        print(f"  导入失败: {self.stats['failed']}")
        print(f"  跳过文件: {self.stats['skipped']}")
        
        if self.stats['total_files'] > 0:
            success_rate = (self.stats['successful'] / self.stats['total_files']) * 100
            print(f"  成功率: {success_rate:.1f}%")


async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='RAG知识库导入工具')
    parser.add_argument('--url', default='http://localhost:1603', 
                       help='RAG服务地址 (默认: http://localhost:1603)')
    parser.add_argument('--category', default='general',
                       choices=[cat.value for cat in KnowledgeCategory],
                       help='知识分类')
    
    # 互斥参数组
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--file', type=Path, help='导入单个文件')
    group.add_argument('--directory', type=Path, help='导入目录')
    group.add_argument('--config', type=Path, help='从配置文件导入')
    
    parser.add_argument('--recursive', action='store_true', default=True,
                       help='递归导入子目录 (默认: True)')
    parser.add_argument('--no-recursive', dest='recursive', action='store_false',
                       help='不递归导入子目录')
    
    args = parser.parse_args()
    
    # 配置日志
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level="INFO"
    )
    
    # 创建导入器
    importer = KnowledgeImporter(args.url)
    
    try:
        # 检查RAG服务是否可用
        async with RAGClient(args.url) as client:
            if not await client.health_check():
                logger.error(f"RAG服务不可用: {args.url}")
                logger.info("请确保RAG服务已启动: python main.py")
                return
        
        logger.info(f"🚀 开始导入知识库 - 服务地址: {args.url}")
        
        # 执行导入
        if args.file:
            logger.info(f"导入单个文件: {args.file}")
            result = await importer.import_file(args.file, args.category)
            
            if result.get("success", False):
                logger.success("✅ 文件导入成功")
            else:
                logger.error(f"❌ 文件导入失败: {result.get('error', '未知错误')}")
                
        elif args.directory:
            logger.info(f"导入目录: {args.directory}")
            result = await importer.import_directory(args.directory, args.category, args.recursive)
            
            if result.get("success", False):
                logger.success("✅ 目录导入完成")
                importer.print_stats()
            else:
                logger.error(f"❌ 目录导入失败: {result.get('error', '未知错误')}")
                
        elif args.config:
            logger.info(f"从配置文件导入: {args.config}")
            result = await importer.import_from_config(args.config)
            
            if result.get("success", False):
                logger.success("✅ 配置文件导入完成")
                stats = result.get('stats', {})
                print(f"\n📊 总体导入统计:")
                print(f"  总文件数: {stats.get('total_files', 0)}")
                print(f"  成功导入: {stats.get('successful', 0)}")
                print(f"  导入失败: {stats.get('failed', 0)}")
                print(f"  跳过文件: {stats.get('skipped', 0)}")
            else:
                logger.error(f"❌ 配置文件导入失败: {result.get('error', '未知错误')}")
        
        logger.info("🎉 导入任务完成")
        
    except KeyboardInterrupt:
        logger.warning("⚠️ 用户中断导入")
    except Exception as e:
        logger.error(f"❌ 导入过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())