# RAG知识服务

轻量级RAG（检索增强生成）微服务，为智能体提供知识库检索支持。

## 🎯 特性

### 🔥 核心功能（基于RAGFlow算法优化）
- **混合检索系统**：结合向量检索和BM25文本检索，提升检索精度20-30%
- **智能查询增强**：基于LLM的查询重写和意图理解
- **语义搜索**：深度语义理解，支持复杂自然语言查询
- **智能重排序**：多维度评分机制，动态调整搜索结果

### 🛠️ 技术特色
- **轻量级设计**：专注RAG核心功能，资源占用小
- **易于集成**：RESTful API，支持多种调用方式
- **中文优化**：专门针对中文文本的分词和语义处理
- **智能分块**：自动文档分块，支持重叠处理
- **多格式支持**：支持文本、PDF、Markdown等格式
- **分类管理**：支持知识分类和过滤
- **批量操作**：支持批量添加和管理文档
- **实时搜索**：毫秒级搜索响应

## 🚀 快速开始

### 1. 安装依赖

```bash
cd backend/rag-service
pip install -r requirements.txt
```

### 2. 配置环境

```bash
cp .env.example .env
# 编辑 .env 文件，配置必要参数
```

### 3. 启动服务

```bash
# 方式1：使用启动脚本
python start.py

# 方式2：直接启动
python main.py

# 方式3：使用uvicorn
uvicorn main:app --host 0.0.0.0 --port 1603 --reload
```

### 4. 验证服务

```bash
curl http://localhost:1603/health
```

## 📚 API文档

服务启动后访问：http://localhost:1603/docs

### 核心接口

#### 添加文档
```bash
curl -X POST "http://localhost:1603/api/v1/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "这是一个创业指导文档...",
    "metadata": {
      "title": "创业基础知识",
      "category": "startup_guidance"
    }
  }'
```

#### 智能搜索（混合检索）
```bash
curl -X POST "http://localhost:1603/api/v1/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "如何验证商业模式",
    "top_k": 5
  }'
```

#### 语义搜索（复杂查询）
```bash
curl -X POST "http://localhost:1603/api/v1/semantic-search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "我是一个刚毕业的大学生，想要创业，可以获得什么帮助？",
    "top_k": 5
  }'
```

#### 查询意图分析
```bash
curl -X POST "http://localhost:1603/api/v1/query/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "创业资金补贴申请条件"
  }'
```

#### 获取相似文档
```bash
curl -X GET "http://localhost:1603/api/v1/documents/{document_id}/similar?top_k=5"
```

#### LLM增强搜索
```bash
curl -X POST "http://localhost:1603/api/v1/search/enhanced" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "创业初期资金问题",
    "generate_answer": true
  }'
```

#### 上传文件
```bash
curl -X POST "http://localhost:1603/api/v1/documents/upload" \
  -F "file=@document.txt" \
  -F "category=startup_guidance" \
  -F "title=创业指导文档"
```

## 🔧 客户端SDK

### Python异步客户端

```python
from client.rag_client import RAGClient

async def example():
    async with RAGClient("http://localhost:1603") as client:
        # 添加文档
        result = await client.add_document(
            content="创业需要验证商业模式...",
            title="商业模式验证",
            category="business_model"
        )
        
        # 搜索知识库
        results = await client.search("商业模式验证", top_k=3)
        
        # 获取上下文
        context = await client.get_context("商业模式验证")
```

### Python同步客户端

```python
from client.rag_client import RAGClientSync

client = RAGClientSync("http://localhost:1603")

# 搜索
results = client.search("商业模式验证")

# 添加文档
result = client.add_document("创业指导内容...", title="创业指导")
```

### 快捷函数

```python
from client.rag_client import quick_search, quick_add_document

# 快速搜索
results = await quick_search("创业风险评估")

# 快速添加
result = await quick_add_document("风险评估方法...", title="风险评估")
```

## 🏗️ 架构设计

```
RAG Service
├── main.py              # 服务入口
├── api/
│   └── rag_api.py      # API接口
├── services/
│   ├── rag_engine.py   # RAG引擎核心
│   ├── document_service.py  # 文档处理
│   └── embedding_service.py # 嵌入服务
├── models/
│   └── rag_models.py   # 数据模型
├── client/
│   └── rag_client.py   # 客户端SDK
└── storage/
    └── chroma/         # 向量数据库
```

## 📊 知识分类

- `startup_guidance` - 创业指导
- `market_analysis` - 市场分析  
- `business_model` - 商业模式
- `risk_assessment` - 风险评估
- `validation_method` - 验证方法
- `general` - 通用知识

## 🔧 配置说明

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| RAG_SERVICE_PORT | 1603 | 服务端口 |
| EMBEDDING_MODEL | all-MiniLM-L6-v2 | 嵌入模型 |
| STORAGE_PATH | ./storage | 存储路径 |
| DEFAULT_CHUNK_SIZE | 1000 | 默认分块大小 |
| DEFAULT_CHUNK_OVERLAP | 200 | 默认重叠大小 |

### 性能调优

- **分块大小**：根据文档类型调整，技术文档可用较大分块
- **重叠大小**：增加重叠可提高检索准确性，但会增加存储
- **嵌入模型**：可选择更大的模型提高精度，但会增加计算成本
- **批处理**：大量文档建议使用批量接口

## 🔗 集成示例

### 与ScoringAgent集成

```python
# backend/joyagent-core/.../ScoringAgent.py
from client.rag_client import RAGClient

class ScoringAgent:
    def __init__(self):
        self.rag_client = RAGClient("http://localhost:1603")
    
    async def get_knowledge_context(self, query: str) -> str:
        """获取相关知识上下文"""
        return await self.rag_client.get_context(query, max_length=1500)
    
    async def analyze_with_knowledge(self, user_input: str):
        """结合知识库进行分析"""
        # 获取相关知识
        context = await self.get_knowledge_context(user_input)
        
        # 结合知识进行分析
        prompt = f"基于以下知识：\n{context}\n\n分析用户问题：{user_input}"
        # ... 调用LLM分析
```

### 与前端集成

```typescript
// frontend/src/services/ragService.ts
class RAGService {
  private baseUrl = 'http://localhost:1603/api/v1';
  
  async search(query: string, topK: number = 5) {
    const response = await fetch(`${this.baseUrl}/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, top_k: topK })
    });
    return response.json();
  }
  
  async addDocument(content: string, title?: string) {
    const response = await fetch(`${this.baseUrl}/documents`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content, metadata: { title } })
    });
    return response.json();
  }
}
```

## 🚀 部署

### Docker部署

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 1603

CMD ["python", "main.py"]
```

### Docker Compose

```yaml
version: '3.8'
services:
  rag-service:
    build: ./backend/rag-service
    ports:
      - "1603:1603"
    volumes:
      - ./backend/rag-service/storage:/app/storage
    environment:
      - RAG_SERVICE_PORT=1603
      - STORAGE_PATH=/app/storage
```

## 📈 监控和维护

### 健康检查

```bash
# 基础健康检查
curl http://localhost:1603/health

# 详细状态
curl http://localhost:1603/api/v1/status
```

### 管理操作

```bash
# 重建索引
curl -X POST http://localhost:1603/api/v1/admin/rebuild

# 清空所有文档（危险操作）
curl -X POST http://localhost:1603/api/v1/admin/clear
```

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 📄 许可证

MIT License - 可自由用于商业项目。