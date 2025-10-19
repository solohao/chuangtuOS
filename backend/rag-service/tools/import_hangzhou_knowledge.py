#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
杭州市创业政策知识库导入脚本
将杭州市相关政策文档导入RAG知识库
"""

import asyncio
import os
import sys
from pathlib import Path
from loguru import logger

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent))

from client.rag_client import RAGClient


async def import_hangzhou_knowledge():
    """导入杭州市创业政策知识库"""
    
    rag_url = os.getenv('RAG_SERVICE_URL', 'http://localhost:1603')
    
    # 定义要导入的文档
    documents = [
        {
            "file_path": "knowledge/startup_guidance/资金类政策.txt",
            "title": "杭州市创业资金类政策汇总",
            "category": "funding_policy",  # 资金政策使用funding_policy分类
            "description": "包含个人创业担保贷款、企业吸纳就业贷款、各类贷款贴息政策等资金支持政策"
        },
        {
            "file_path": "knowledge/startup_guidance/杭州市企业全生命周期政策.txt", 
            "title": "杭州市企业全生命周期政策指南",
            "category": "lifecycle_policy",  # 生命周期政策使用lifecycle_policy分类
            "description": "涵盖企业从初创到发展各阶段的政策支持，包括大学生创业、人才引进、项目扶持等"
        },
        {
            "file_path": "knowledge/startup_guidance/杭州市政策汇编.txt",
            "title": "杭州市创业政策综合汇编",
            "category": "student_policy",  # 包含大学生政策，使用student_policy分类
            "description": "杭州市各类创业扶持政策的综合汇编，包含科技创新、产业发展、营商环境等多个方面"
        }
    ]
    
    logger.info("🚀 开始导入杭州市创业政策知识库...")
    
    async with RAGClient(rag_url) as client:
        
        # 1. 健康检查
        logger.info("1️⃣ 检查RAG服务状态...")
        is_healthy = await client.health_check()
        if not is_healthy:
            logger.error("❌ RAG服务不可用，请先启动服务")
            return False
        logger.success("✅ RAG服务正常运行")
        
        # 2. 获取初始状态
        initial_status = await client.get_status()
        logger.info(f"📊 导入前状态: {initial_status.get('total_documents', 0)} 个文档")
        
        # 3. 导入文档
        success_count = 0
        total_count = len(documents)
        
        for i, doc_info in enumerate(documents, 1):
            logger.info(f"📄 导入文档 {i}/{total_count}: {doc_info['title']}")
            logger.info(f"📁 文件路径: {doc_info['file_path']}")
            logger.info(f"🏷️ 分类: {doc_info['category']}")
            
            try:
                # 读取文件内容 - 修复路径问题
                # 获取当前脚本所在目录的父目录（rag-service目录）
                rag_service_dir = Path(__file__).parent.parent
                file_path = rag_service_dir / doc_info["file_path"]
                logger.info(f"🔍 检查文件: {file_path.absolute()}")
                
                if not file_path.exists():
                    logger.error(f"❌ 文件不存在: {file_path.absolute()}")
                    continue
                
                logger.info(f"✅ 文件存在，大小: {file_path.stat().st_size} 字节")
                
                # 尝试多种编码读取文件
                content = None
                encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
                
                for encoding in encodings:
                    try:
                        with open(file_path, 'r', encoding=encoding) as f:
                            content = f.read().strip()
                            if content:
                                logger.debug(f"成功使用 {encoding} 编码读取文件")
                                break
                    except UnicodeDecodeError:
                        continue
                
                if not content:
                    logger.error(f"❌ 无法读取文件内容: {file_path}")
                    continue
                
                logger.info(f"📝 文件内容长度: {len(content)} 字符")
                
                # 添加到知识库
                logger.info(f"🚀 开始添加文档到知识库...")
                result = await client.add_document(
                    content=content,
                    title=doc_info["title"],
                    category=doc_info["category"],
                    source=str(file_path)
                )
                logger.info(f"📋 添加结果: {result}")
                
                if result.get("success", False):
                    success_count += 1
                    chunk_count = result.get("chunk_count", 0)
                    logger.success(f"✅ 导入成功: {doc_info['title']} ({chunk_count} 个分块)")
                else:
                    logger.error(f"❌ 导入失败: {doc_info['title']} - {result.get('error', '未知错误')}")
                
                # 添加延迟，避免过快请求
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"❌ 处理文档时出错 {doc_info['title']}: {e}")
        
        # 4. 获取最终状态
        final_status = await client.get_status()
        logger.info(f"📊 导入后状态: {final_status.get('total_documents', 0)} 个文档")
        
        # 5. 导入结果统计
        logger.info(f"\n🎉 导入完成!")
        logger.info(f"📈 导入统计:")
        logger.info(f"  - 总文档数: {total_count}")
        logger.info(f"  - 成功导入: {success_count}")
        logger.info(f"  - 失败数量: {total_count - success_count}")
        logger.info(f"  - 成功率: {(success_count/total_count)*100:.1f}%")
        
        return success_count > 0


if __name__ == "__main__":
    # 配置日志 - 修复Windows编码问题
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level="INFO"
    )
    
    logger.info("📚 杭州市创业政策知识库导入工具")
    logger.info("📝 请确保RAG服务已启动 (python main.py)")
    logger.info("")
    
    # 运行导入
    success = asyncio.run(import_hangzhou_knowledge())
    
    if success:
        logger.info("🎊 知识库导入成功！现在可以运行测试脚本验证效果")
    else:
        logger.error("💥 知识库导入失败，请检查错误信息")
        sys.exit(1)