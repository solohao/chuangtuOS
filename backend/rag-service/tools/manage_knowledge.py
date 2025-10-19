#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识库管理工具
提供知识库的查看、清理、重建等管理功能
"""

import sys
import asyncio
import argparse
from pathlib import Path
from typing import List, Dict, Any
from loguru import logger

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent))

from client.rag_client import RAGClient


class KnowledgeManager:
    """知识库管理器"""
    
    def __init__(self, rag_service_url: str = None):
        if rag_service_url is None:
            rag_service_url = os.getenv('RAG_SERVICE_URL', 'http://localhost:1603')
        self.rag_client = RAGClient(rag_service_url)
    
    async def show_status(self) -> Dict[str, Any]:
        """显示知识库状态"""
        try:
            async with self.rag_client as client:
                status = await client.get_status()
                
                print("📊 RAG知识库状态:")
                print(f"  状态: {status.get('status', 'unknown')}")
                print(f"  文档数量: {status.get('total_documents', 0)}")
                print(f"  分块数量: {status.get('total_chunks', 0)}")
                print(f"  索引大小: {status.get('index_size', 0)}")
                
                categories = status.get('categories', {})
                if categories:
                    print(f"  分类统计:")
                    for category, count in categories.items():
                        print(f"    - {category}: {count} 个文档")
                
                last_updated = status.get('last_updated')
                if last_updated:
                    print(f"  最后更新: {last_updated}")
                
                return status
                
        except Exception as e:
            logger.error(f"获取状态失败: {e}")
            return {}
    
    async def list_documents(self, limit: int = 20) -> List[Dict[str, Any]]:
        """列出文档"""
        try:
            async with self.rag_client as client:
                documents = await client.list_documents(limit=limit)
                
                print(f"📚 知识库文档列表 (前{limit}个):")
                
                if not documents:
                    print("  暂无文档")
                    return []
                
                for i, doc in enumerate(documents, 1):
                    print(f"  {i}. {doc.get('metadata', {}).get('title', '无标题')}")
                    print(f"     ID: {doc.get('document_id', 'unknown')}")
                    print(f"     分类: {doc.get('metadata', {}).get('category', 'unknown')}")
                    print(f"     分块数: {doc.get('chunk_count', 0)}")
                    print(f"     大小: {doc.get('total_size', 0)} 字符")
                    print(f"     创建时间: {doc.get('created_at', 'unknown')}")
                    print()
                
                return documents
                
        except Exception as e:
            logger.error(f"列出文档失败: {e}")
            return []    asyn
c def search_test(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """测试搜索功能"""
        try:
            async with self.rag_client as client:
                print(f"🔍 搜索测试: '{query}'")
                
                # 普通搜索
                results = await client.search(query, top_k=top_k)
                
                if not results.get('results'):
                    print("  没有找到相关结果")
                    return results
                
                print(f"  找到 {len(results['results'])} 个结果:")
                
                for i, result in enumerate(results['results'], 1):
                    score = result.get('score', 0)
                    content = result.get('content', '')
                    preview = content[:100] + "..." if len(content) > 100 else content
                    
                    print(f"    {i}. 相似度: {score:.3f}")
                    print(f"       内容预览: {preview}")
                    print()
                
                return results
                
        except Exception as e:
            logger.error(f"搜索测试失败: {e}")
            return {}
    
    async def clear_knowledge_base(self, confirm: bool = False) -> bool:
        """清空知识库"""
        if not confirm:
            response = input("⚠️ 确定要清空整个知识库吗？这个操作不可恢复！(输入 'yes' 确认): ")
            if response.lower() != 'yes':
                print("操作已取消")
                return False
        
        try:
            # 这里需要调用管理API
            print("🔄 正在清空知识库...")
            
            # 由于我们的客户端没有清空功能，这里提示用户手动操作
            print("请通过以下方式清空知识库:")
            print("1. 重启RAG服务")
            print("2. 或者调用管理API: POST /api/v1/admin/clear")
            print("3. 或者删除storage目录下的数据文件")
            
            return True
            
        except Exception as e:
            logger.error(f"清空知识库失败: {e}")
            return False
    
    async def health_check(self) -> bool:
        """健康检查"""
        try:
            async with self.rag_client as client:
                is_healthy = await client.health_check()
                
                if is_healthy:
                    print("✅ RAG服务运行正常")
                else:
                    print("❌ RAG服务不可用")
                
                return is_healthy
                
        except Exception as e:
            logger.error(f"健康检查失败: {e}")
            print("❌ RAG服务连接失败")
            return False


async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='RAG知识库管理工具')
    parser.add_argument('--url', default=os.getenv('RAG_SERVICE_URL', 'http://localhost:1603'),
                       help='RAG服务地址 (默认: 从环境变量RAG_SERVICE_URL获取)')
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 状态命令
    subparsers.add_parser('status', help='显示知识库状态')
    
    # 列出文档命令
    list_parser = subparsers.add_parser('list', help='列出文档')
    list_parser.add_argument('--limit', type=int, default=20, help='显示数量限制')
    
    # 搜索测试命令
    search_parser = subparsers.add_parser('search', help='测试搜索功能')
    search_parser.add_argument('query', help='搜索查询')
    search_parser.add_argument('--top-k', type=int, default=5, help='返回结果数量')
    
    # 清空命令
    clear_parser = subparsers.add_parser('clear', help='清空知识库')
    clear_parser.add_argument('--yes', action='store_true', help='跳过确认')
    
    # 健康检查命令
    subparsers.add_parser('health', help='健康检查')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 配置日志
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level="INFO"
    )
    
    # 创建管理器
    manager = KnowledgeManager(args.url)
    
    try:
        if args.command == 'status':
            await manager.show_status()
            
        elif args.command == 'list':
            await manager.list_documents(args.limit)
            
        elif args.command == 'search':
            await manager.search_test(args.query, args.top_k)
            
        elif args.command == 'clear':
            await manager.clear_knowledge_base(args.yes)
            
        elif args.command == 'health':
            await manager.health_check()
            
    except KeyboardInterrupt:
        logger.warning("⚠️ 用户中断操作")
    except Exception as e:
        logger.error(f"❌ 操作失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())