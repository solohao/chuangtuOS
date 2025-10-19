# 🚀 创业星球快速启动指南

## 📋 启动方式总结

### 方式1：统一启动所有后端服务（推荐）

```bash
# 启动所有Python后端服务（RAG服务已简化为前端直接调用）
python start_backend.py

# 启动特定服务
python start_backend.py --services joyagent-core genie-client

# 查看帮助
python start_backend.py --help
```

**包含的服务：**
- `joyagent-core` - 智能体核心服务 (端口: 8080)
- `genie-tool` - Python工具服务 (端口: 1601) 
- `genie-client` - Python客户端服务 (端口: 8188)
- ~~`rag-service`~~ - RAG知识库服务已简化为前端直接调用MiniMax-M1

### 方式2：分别启动各服务

```bash
# 前端服务
cd frontend && pnpm run dev  # 端口: 3000

# 智能体核心服务
cd backend/joyagent-core/src/main/python && python -m com.jd.genie.GenieApplication  # 端口: 8080

# 工具服务
cd backend/genie-tool && python server.py  # 端口: 1601

# 客户端服务  
cd backend/genie-client && python server.py  # 端口: 8188

# RAG知识服务
cd backend/rag-service && python main.py  # 端口: 1603
```

### 方式3：Docker部署

```bash
# 启动开发环境
docker-compose -f docker/docker-compose.dev.yml up -d

# 只启动RAG服务
docker-compose -f docker/docker-compose.dev.yml up -d rag-service-dev
```

## 🔧 RAG知识服务配置

### 1. 环境配置

```bash
cd backend/rag-service
cp .env.example .env
```

编辑 `.env` 文件，配置ModelScope API密钥：
```bash
MODELSCOPE_ACCESS_TOKEN=your_modelscope_api_key_here
GLM45_MODEL=ZhipuAI/GLM-4.5
```

### 2. 安装依赖

```bash
pip install -r backend/rag-service/requirements.txt
```

### 3. 验证服务

访问以下地址验证RAG服务（开发环境示例）：
- 健康检查: ${RAG_SERVICE_URL}/health
- API文档: ${RAG_SERVICE_URL}/docs
- 服务状态: ${RAG_SERVICE_URL}/api/v1/status

注意：实际URL会根据环境配置自动生成，开发环境默认为 http://localhost:1603

## 📚 知识库导入

### 快速导入示例

```bash
cd backend/rag-service

# 导入单个文件
python tools/import_knowledge.py --file docs/startup_guide.txt --category startup_guidance

# 导入目录
python tools/import_knowledge.py --directory docs/knowledge --category general

# 从配置文件批量导入
python tools/import_knowledge.py --config tools/import_config_example.json
```

### 知识库管理

```bash
# 查看状态
python tools/manage_knowledge.py status

# 列出文档
python tools/manage_knowledge.py list

# 测试搜索
python tools/manage_knowledge.py search "创业风险"

# 测试GLM4.5集成
python tools/test_glm45.py
```

## 🌐 服务访问地址

启动成功后，可以访问以下地址：

| 服务 | 开发环境地址 | 说明 |
|------|------|------|
| 前端应用 | ${PROTOCOL}://${DOMAIN_HOST}${FRONTEND_PORT} | React前端界面 |
| 智能体核心 | ${BASE_URL} | 创业引导智能体 |
| 工具服务 | ${GENIE_TOOL_URL} | Python工具服务 |
| 客户端服务 | ${GENIE_CLIENT_URL} | Python客户端服务 |
| RAG知识库 | ${RAG_SERVICE_URL} | 知识检索服务 |
| RAG API文档 | ${RAG_SERVICE_URL}/docs | RAG服务API文档 |

注意：实际地址会根据环境配置自动生成。开发环境示例：
- 前端：http://localhost:3000
- 后端：http://localhost:8080
- 工具服务：http://localhost:1601

## ⚠️ 常见问题

### 1. 端口被占用
```bash
# 检查端口占用
netstat -an | grep 1603

# 修改端口（在.env文件中）
RAG_SERVICE_PORT=1604
```

### 2. ModelScope API密钥未配置
确保在 `backend/rag-service/.env` 文件中设置了正确的 `MODELSCOPE_ACCESS_TOKEN`

### 3. 依赖安装失败
```bash
# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. 服务启动失败
检查Python版本（需要3.9+）：
```bash
python --version
```

## 🧪 测试验证

### 1. 基础功能测试
```bash
cd backend/rag-service
python test_rag.py
```

### 2. GLM4.5集成测试
```bash
python tools/test_glm45.py
```

### 3. API测试
```bash
# 健康检查（开发环境示例）
curl http://localhost:1603/health

# 搜索测试（开发环境示例）
curl -X POST "http://localhost:1603/api/v1/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "创业风险", "top_k": 3}'

# 生产环境请使用配置的域名，例如：
# curl https://chuangyexingqiu.guangliangzhisuan.com:1603/health
```

## 📖 详细文档

- **RAG服务详细指南**: [backend/rag-service/STARTUP_GUIDE.md](backend/rag-service/STARTUP_GUIDE.md)
- **RAG服务README**: [backend/rag-service/README.md](backend/rag-service/README.md)
- **项目文档中心**: [docs/README.md](docs/README.md)

## 🆘 获取帮助

如果遇到问题：
1. 查看服务日志输出
2. 检查端口是否被占用
3. 确认环境配置是否正确
4. 运行测试脚本验证功能

---

**快速启动完成！** 🎉 现在你可以开始使用创业星球的智能体系统和RAG知识库服务了。