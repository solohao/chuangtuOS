# 文档提取功能测试脚本使用说明

## 📋 概述

`test_document_extraction.py` 是一个综合性的测试脚本，用于测试AI对话界面的文档上传和文本提取功能。

## 🚀 使用方法

### 1. 准备测试文件

确保在项目根目录下的 `test_files` 文件夹中有以下测试文件：
- `test.txt` - 纯文本文件
- `test.md` - Markdown文件  
- `test.json` - JSON文件
- `sample.DOCX` - Word文档文件

### 2. 运行测试

```bash
# 基本测试 (默认服务器地址: http://localhost:8080)
python scripts/test_document_extraction.py

# 指定服务器地址
python scripts/test_document_extraction.py --url http://localhost:3000
```

### 3. 测试内容

脚本会自动执行以下测试：

#### 🔍 1. 健康检查测试
- 测试 `/api/upload/health` 端点
- 验证服务器状态和支持的文件格式

#### 📄 2. 文件上传和文本提取测试
- 测试各种格式文件的上传
- 验证文本提取功能
- 检查关键词匹配率
- 测试专用API端点

#### ⚡ 3. 性能测试
- 并发上传测试 (5个并发请求)
- 处理时间统计
- 成功率分析

#### 🚫 4. 错误处理测试
- 空文件上传测试
- 大文件上传测试
- 不支持格式文件测试

## 📊 测试结果

### 控制台输出
脚本会实时显示测试进度和结果：
- ✅ 成功的测试项目
- ❌ 失败的测试项目
- 处理时间、文件大小、文本长度等统计信息
- 关键词匹配情况

### 详细报告
测试完成后会生成JSON格式的详细报告：
- 文件名格式: `test_report_YYYYMMDD_HHMMSS.json`
- 包含完整的测试数据和统计信息

## 🔧 配置说明

### 测试文件配置
脚本中的 `test_files_config` 定义了测试文件和预期结果：

```python
{
    "filename": "test.txt",
    "endpoint": "/api/upload-document", 
    "description": "纯文本文件测试",
    "expected_keywords": ["AI对话界面", "文档上传功能", "项目概述"]
}
```

### API端点映射
- 通用上传: `/api/upload-document`
- PDF提取: `/api/extract-pdf-text`
- Word提取: `/api/extract-word-text`
- PowerPoint提取: `/api/extract-pptx-text`
- Excel提取: `/api/extract-xlsx-text`

## 📈 性能指标

脚本会测量和报告以下性能指标：
- **处理时间**: 单个文件的处理耗时
- **并发性能**: 5个并发请求的总耗时和平均耗时
- **成功率**: 测试通过的百分比
- **文本提取效果**: 提取文本的长度和关键词匹配率

## 🛠️ 故障排除

### 常见问题

1. **连接错误**
   ```
   错误: Connection refused
   解决: 确保后端服务器正在运行
   ```

2. **文件不存在**
   ```
   错误: 测试文件检查失败
   解决: 确保test_files目录下有所需的测试文件
   ```

3. **依赖缺失**
   ```
   错误: ModuleNotFoundError: No module named 'aiohttp'
   解决: pip install aiohttp
   ```

### 依赖安装
```bash
pip install aiohttp asyncio
```

## 📝 示例输出

```
🚀 开始文档提取功能综合测试
📡 测试服务器: http://localhost:8080
============================================================

📁 检查测试文件...
   ✅ test.txt (1234 bytes)
   ✅ test.md (2345 bytes)
   ✅ test.json (3456 bytes)
   ✅ sample.DOCX (4567 bytes)

✅ 所有测试文件都已准备就绪 (共4个文件)

1️⃣ 健康检查测试
   状态: ✅ 成功
   支持格式: PDF, DOCX, DOC, PPTX, XLSX, XLS, TXT, MD, JSON

2️⃣ 文件上传和文本提取测试
   📄 测试 1/4: 纯文本文件测试
      文件: test.txt
      端点: /api/upload-document
      状态: ✅ 成功
      处理时间: 0.123秒
      文件大小: 1234 字节
      提取文本长度: 1200 字符
      关键词匹配: 3/3 (100.0%)
      匹配关键词: AI对话界面, 文档上传功能, 项目概述
```

## 🎯 最佳实践

1. **定期运行测试**: 在代码更改后运行测试确保功能正常
2. **监控性能**: 关注处理时间和成功率的变化趋势
3. **更新测试文件**: 根据新功能更新测试文件内容
4. **保存测试报告**: 定期保存测试报告用于性能分析

## 📞 支持

如果遇到问题或需要添加新的测试用例，请联系开发团队。