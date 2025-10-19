#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文档提取功能综合测试脚本
测试不同格式文档的文本提取效果
"""

import os
import sys
import json
import time
import asyncio
import aiohttp
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class DocumentExtractionTester:
    """文档提取测试器"""
    
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url
        self.test_results = []
        self.test_files_dir = project_root / "test_files"
        
        # 定义测试文件和对应的API端点
        self.test_files_config = [
            {
                "filename": "test.txt",
                "endpoint": "/api/upload-document",
                "description": "纯文本文件测试",
                "expected_keywords": ["AI对话界面", "文档上传功能", "项目概述"]
            },
            {
                "filename": "test.md", 
                "endpoint": "/api/upload-document",
                "description": "Markdown文件测试",
                "expected_keywords": ["智能对话系统", "核心特性", "技术架构"]
            },
            {
                "filename": "test.json",
                "endpoint": "/api/upload-document", 
                "description": "JSON文件测试",
                "expected_keywords": ["project", "features", "api_endpoints"]
            },
            {
                "filename": "sample.DOCX",
                "endpoint": "/api/extract-word-text",
                "description": "Word文档测试",
                "expected_keywords": ["Word", "文档", "内容"]
            }
        ]
    
    def check_test_files(self):
        """检查测试文件是否存在"""
        print("📁 检查测试文件...")
        
        if not self.test_files_dir.exists():
            print(f"❌ 测试文件目录不存在: {self.test_files_dir}")
            return False
        
        missing_files = []
        existing_files = []
        
        for config in self.test_files_config:
            file_path = self.test_files_dir / config["filename"]
            if file_path.exists():
                file_size = file_path.stat().st_size
                existing_files.append(f"✅ {config['filename']} ({file_size} bytes)")
            else:
                missing_files.append(f"❌ {config['filename']}")
        
        print("\n文件检查结果:")
        for file_info in existing_files:
            print(f"   {file_info}")
        
        if missing_files:
            print("\n缺失的文件:")
            for file_info in missing_files:
                print(f"   {file_info}")
            return False
        
        print(f"\n✅ 所有测试文件都已准备就绪 (共{len(existing_files)}个文件)")
        return True

    async def test_file_upload(self, session: aiohttp.ClientSession, file_config: Dict[str, Any]) -> Dict[str, Any]:
        """测试文件上传和文本提取"""
        file_path = self.test_files_dir / file_config["filename"]
        endpoint = file_config["endpoint"]
        
        start_time = time.time()
        
        try:
            with open(file_path, 'rb') as f:
                data = aiohttp.FormData()
                data.add_field('file', f, filename=file_path.name)
                
                async with session.post(f"{self.base_url}{endpoint}", data=data) as response:
                    response_data = await response.json()
                    
                    end_time = time.time()
                    processing_time = end_time - start_time
                    
                    # 检查关键词
                    extracted_text = response_data.get("text", "")
                    keyword_matches = []
                    for keyword in file_config["expected_keywords"]:
                        if keyword in extracted_text:
                            keyword_matches.append(keyword)
                    
                    result = {
                        "file_name": file_path.name,
                        "file_size": file_path.stat().st_size,
                        "description": file_config["description"],
                        "endpoint": endpoint,
                        "status_code": response.status,
                        "processing_time": round(processing_time, 3),
                        "success": response_data.get("success", False),
                        "extracted_text_length": len(extracted_text),
                        "extracted_text_preview": extracted_text[:300] + "..." if len(extracted_text) > 300 else extracted_text,
                        "keyword_matches": keyword_matches,
                        "keyword_match_rate": len(keyword_matches) / len(file_config["expected_keywords"]) * 100 if file_config["expected_keywords"] else 0,
                        "error": response_data.get("error", ""),
                        "response_data": response_data
                    }
                    
                    return result
                    
        except Exception as e:
            end_time = time.time()
            processing_time = end_time - start_time
            
            return {
                "file_name": file_path.name,
                "file_size": file_path.stat().st_size if file_path.exists() else 0,
                "description": file_config["description"],
                "endpoint": endpoint,
                "status_code": 0,
                "processing_time": round(processing_time, 3),
                "success": False,
                "extracted_text_length": 0,
                "extracted_text_preview": "",
                "keyword_matches": [],
                "keyword_match_rate": 0,
                "error": str(e),
                "response_data": {}
            }

    async def test_health_check(self, session: aiohttp.ClientSession) -> Dict[str, Any]:
        """测试健康检查端点"""
        try:
            async with session.get(f"{self.base_url}/api/upload/health") as response:
                response_data = await response.json()
                return {
                    "endpoint": "/api/upload/health",
                    "status_code": response.status,
                    "success": response.status == 200,
                    "response_data": response_data
                }
        except Exception as e:
            return {
                "endpoint": "/api/upload/health",
                "status_code": 0,
                "success": False,
                "error": str(e)
            }

    async def run_comprehensive_tests(self):
        """运行综合测试"""
        print("🚀 开始文档提取功能综合测试")
        print(f"📡 测试服务器: {self.base_url}")
        print("=" * 60)
        
        # 检查测试文件
        if not self.check_test_files():
            print("❌ 测试文件检查失败，请确保所有测试文件都已创建")
            return
        
        async with aiohttp.ClientSession() as session:
            # 1. 健康检查测试
            print("\n1️⃣ 健康检查测试")
            health_result = await self.test_health_check(session)
            print(f"   状态: {'✅ 成功' if health_result['success'] else '❌ 失败'}")
            if health_result['success']:
                supported_formats = health_result['response_data'].get('supported_formats', [])
                print(f"   支持格式: {', '.join(supported_formats)}")
            else:
                print(f"   错误: {health_result.get('error', '未知错误')}")
            
            # 2. 文件上传测试
            print("\n2️⃣ 文件上传和文本提取测试")
            
            for i, file_config in enumerate(self.test_files_config, 1):
                print(f"\n   📄 测试 {i}/{len(self.test_files_config)}: {file_config['description']}")
                print(f"      文件: {file_config['filename']}")
                print(f"      端点: {file_config['endpoint']}")
                
                result = await self.test_file_upload(session, file_config)
                self.test_results.append(result)
                
                print(f"      状态: {'✅ 成功' if result['success'] else '❌ 失败'}")
                print(f"      处理时间: {result['processing_time']}秒")
                print(f"      文件大小: {result['file_size']} 字节")
                print(f"      提取文本长度: {result['extracted_text_length']} 字符")
                print(f"      关键词匹配: {len(result['keyword_matches'])}/{len(file_config['expected_keywords'])} ({result['keyword_match_rate']:.1f}%)")
                
                if result['keyword_matches']:
                    print(f"      匹配关键词: {', '.join(result['keyword_matches'])}")
                
                if result['success'] and result['extracted_text_preview']:
                    print(f"      文本预览: {result['extracted_text_preview']}")
                elif not result['success']:
                    print(f"      错误信息: {result['error']}")
            
            # 3. 性能测试
            print("\n3️⃣ 性能测试")
            await self.run_performance_tests(session)
            
            # 4. 错误处理测试
            print("\n4️⃣ 错误处理测试")
            await self.run_error_handling_tests(session)

    async def run_performance_tests(self, session: aiohttp.ClientSession):
        """运行性能测试"""
        print("   📊 并发上传测试...")
        
        # 选择一个较小的文件进行并发测试
        test_file_config = None
        for config in self.test_files_config:
            if config["filename"] == "test.txt":
                test_file_config = config
                break
        
        if not test_file_config:
            print("   ⚠️  跳过性能测试 (未找到合适的测试文件)")
            return
        
        # 并发测试
        concurrent_tasks = []
        for i in range(5):
            task = self.test_file_upload(session, test_file_config)
            concurrent_tasks.append(task)
        
        start_time = time.time()
        results = await asyncio.gather(*concurrent_tasks, return_exceptions=True)
        end_time = time.time()
        
        successful_results = [r for r in results if isinstance(r, dict) and r.get('success', False)]
        failed_results = [r for r in results if not (isinstance(r, dict) and r.get('success', False))]
        
        print(f"      并发请求数: 5")
        print(f"      总耗时: {round(end_time - start_time, 3)}秒")
        print(f"      成功数: {len(successful_results)}")
        print(f"      失败数: {len(failed_results)}")
        
        if successful_results:
            avg_time = sum(r['processing_time'] for r in successful_results) / len(successful_results)
            print(f"      平均处理时间: {round(avg_time, 3)}秒")

    async def run_error_handling_tests(self, session: aiohttp.ClientSession):
        """运行错误处理测试"""
        print("   🚫 错误处理测试...")
        
        # 测试1: 上传空文件
        try:
            empty_file = self.test_files_dir / "empty.txt"
            empty_file.write_text("", encoding='utf-8')
            
            empty_config = {
                "filename": "empty.txt",
                "endpoint": "/api/upload-document",
                "description": "空文件测试",
                "expected_keywords": []
            }
            
            result = await self.test_file_upload(session, empty_config)
            print(f"      空文件测试: {'✅ 正确处理' if not result['success'] or result['extracted_text_length'] == 0 else '❌ 未正确处理'}")
            
            # 清理临时文件
            if empty_file.exists():
                empty_file.unlink()
                
        except Exception as e:
            print(f"      空文件测试: ❌ 异常 - {e}")
        
        # 测试2: 上传大文件 (模拟)
        try:
            large_content = "测试内容 " * 100000  # 创建较大内容
            large_file = self.test_files_dir / "large.txt"
            large_file.write_text(large_content, encoding='utf-8')
            
            large_config = {
                "filename": "large.txt",
                "endpoint": "/api/upload-document",
                "description": "大文件测试",
                "expected_keywords": []
            }
            
            result = await self.test_file_upload(session, large_config)
            print(f"      大文件测试: {'✅ 成功处理' if result['success'] else '⚠️ 被拒绝 (正常)'}")
            
            # 清理临时文件
            if large_file.exists():
                large_file.unlink()
                
        except Exception as e:
            print(f"      大文件测试: ❌ 异常 - {e}")
        
        # 测试3: 不支持的文件类型
        try:
            unsupported_file = self.test_files_dir / "test.xyz"
            unsupported_file.write_text("不支持的文件类型", encoding='utf-8')
            
            unsupported_config = {
                "filename": "test.xyz",
                "endpoint": "/api/upload-document",
                "description": "不支持格式测试",
                "expected_keywords": []
            }
            
            result = await self.test_file_upload(session, unsupported_config)
            print(f"      不支持格式测试: {'✅ 正确拒绝' if not result['success'] else '❌ 未正确拒绝'}")
            
            # 清理临时文件
            if unsupported_file.exists():
                unsupported_file.unlink()
                
        except Exception as e:
            print(f"      不支持格式测试: ❌ 异常 - {e}")

    def generate_test_report(self):
        """生成测试报告"""
        print("\n" + "=" * 60)
        print("📋 测试报告")
        print("=" * 60)
        
        if not self.test_results:
            print("❌ 没有测试结果")
            return
        
        successful_tests = [r for r in self.test_results if r['success']]
        failed_tests = [r for r in self.test_results if not r['success']]
        
        print(f"📊 测试统计:")
        print(f"   总测试数: {len(self.test_results)}")
        print(f"   成功数: {len(successful_tests)}")
        print(f"   失败数: {len(failed_tests)}")
        print(f"   成功率: {len(successful_tests) / len(self.test_results) * 100:.1f}%")
        
        if successful_tests:
            avg_time = sum(r['processing_time'] for r in successful_tests) / len(successful_tests)
            avg_text_length = sum(r['extracted_text_length'] for r in successful_tests) / len(successful_tests)
            avg_keyword_match = sum(r['keyword_match_rate'] for r in successful_tests) / len(successful_tests)
            
            print(f"   平均处理时间: {avg_time:.3f}秒")
            print(f"   平均提取文本长度: {avg_text_length:.0f}字符")
            print(f"   平均关键词匹配率: {avg_keyword_match:.1f}%")
        
        # 详细结果
        print(f"\n📄 详细结果:")
        for result in self.test_results:
            status = "✅" if result['success'] else "❌"
            print(f"   {status} {result['file_name']} ({result['description']})")
            print(f"      处理时间: {result['processing_time']}秒")
            print(f"      文本长度: {result['extracted_text_length']}字符")
            print(f"      关键词匹配: {result['keyword_match_rate']:.1f}%")
            
            if not result['success'] and result['error']:
                print(f"      错误: {result['error']}")
            print()
        
        # 保存详细报告到文件
        report_file = project_root / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "base_url": self.base_url,
                "summary": {
                    "total_tests": len(self.test_results),
                    "successful_tests": len(successful_tests),
                    "failed_tests": len(failed_tests),
                    "success_rate": len(successful_tests) / len(self.test_results) * 100 if self.test_results else 0,
                    "avg_processing_time": sum(r['processing_time'] for r in successful_tests) / len(successful_tests) if successful_tests else 0,
                    "avg_text_length": sum(r['extracted_text_length'] for r in successful_tests) / len(successful_tests) if successful_tests else 0,
                    "avg_keyword_match_rate": sum(r['keyword_match_rate'] for r in successful_tests) / len(successful_tests) if successful_tests else 0
                },
                "results": self.test_results
            }, f, indent=2, ensure_ascii=False)
        
        print(f"💾 详细报告已保存到: {report_file}")


async def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="文档提取功能综合测试")
    parser.add_argument("--url", default="http://localhost:8080", help="API服务器地址")
    
    args = parser.parse_args()
    
    tester = DocumentExtractionTester(args.url)
    
    try:
        await tester.run_comprehensive_tests()
        tester.generate_test_report()
    except KeyboardInterrupt:
        print("\n⚠️ 测试被用户中断")
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())