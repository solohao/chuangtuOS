# 创业星球配置管理系统

## 📁 配置文件结构

```
config/
├── .env.template      # 配置模板（定义所有变量结构）
├── .env.development   # 开发环境变量值
├── .env.production    # 生产环境变量值
├── .env.local         # 本地覆盖配置（不提交git）
├── build-config.py    # 配置构建脚本
├── build-dev.sh       # 开发环境构建脚本
├── build-prod.sh      # 生产环境构建脚本
└── README.md          # 本文档
```

## 🎯 设计理念

### 模板化配置管理
- **统一模板**：所有URL和配置在`.env.template`中统一定义
- **变量替换**：使用`{{变量名}}`占位符，部署时自动替换
- **环境隔离**：不同环境只需定义基础变量值
- **自动构建**：通过脚本自动生成最终配置文件

### 核心优势
- ✅ **根本性解决localhost问题**：模板化确保所有URL正确
- ✅ **维护成本极低**：修改一个变量，所有相关URL自动更新
- ✅ **环境切换简单**：只需运行不同的构建脚本
- ✅ **错误率降低**：自动化减少人为配置错误

## 🚀 使用方法

### 开发环境

```bash
# 方法1：使用便捷脚本
cd config
./build-dev.sh

# 方法2：直接使用Python脚本
cd config
python3 build-config.py development --validate
```

### 生产环境

```bash
# 方法1：使用便捷脚本
cd config
./build-prod.sh

# 方法2：直接使用Python脚本
cd config
python3 build-config.py production --validate
```

### 本地开发者配置

如果你需要覆盖某些配置（如使用不同的API Token），可以编辑`config/.env.local`：

```bash
# 在 .env.local 中添加你的个人配置
MODELSCOPE_ACCESS_TOKEN=your_personal_token
MAIN_PORT=:8081
DEBUG=true
```

## 📋 配置变量说明

### 基础环境变量
- `ENVIRONMENT`: 环境标识（development/production）
- `DOMAIN_HOST`: 域名（localhost 或 生产域名）
- `PROTOCOL`: 协议（http 或 https）
- `WS_PROTOCOL`: WebSocket协议（ws 或 wss）

### 端口配置
- `MAIN_PORT`: 主服务端口（开发环境:8080，生产环境为空）
- `TOOL_PORT`: 工具服务端口（:1601）
- `CLIENT_PORT`: 客户端服务端口（:8188）

### 自动构建的URL
这些URL会根据基础变量自动构建，无需手动配置：
- `BASE_URL`: ${PROTOCOL}://${DOMAIN_HOST}${MAIN_PORT}
- `AUTH_CALLBACK_URL`: ${BASE_URL}/auth/callback
- `FILE_UPLOAD_URL`: ${BASE_URL}/api/upload
- `WS_URL`: ${WS_PROTOCOL}://${DOMAIN_HOST}${MAIN_PORT}/ws

## 🔧 配置构建流程

1. **加载模板**：读取`.env.template`文件
2. **加载环境变量**：读取对应环境的变量文件
3. **加载本地覆盖**：读取`.env.local`（如果存在）
4. **替换占位符**：将`{{变量}}`替换为实际值
5. **展开变量引用**：处理`${变量}`格式的引用
6. **生成配置文件**：输出到项目根目录的`.env`文件
7. **验证配置**：检查必需变量和URL格式

## ⚠️ 注意事项

### 文件管理
- ✅ **提交到git**：`.env.template`, `.env.development`, `.env.production`
- ❌ **不提交git**：`.env.local`, 生成的`.env`文件

### 部署流程
1. 在CI/CD中运行配置构建脚本
2. 验证生成的配置文件
3. 启动服务

### 故障排除
- 如果服务启动失败，首先检查生成的`.env`文件
- 使用`--validate`参数验证配置完整性
- 检查是否有未定义的变量

## 🔧 添加新变量的完整流程

### 场景示例：添加新数据库配置

#### **步骤1：修改模板文件 (.env.template)**
```bash
# 在模板中添加变量定义和URL构建
DATABASE_URL=${PROTOCOL}://${DATABASE_HOST}:${DATABASE_PORT}/${DATABASE_NAME}
DATABASE_HOST={{DATABASE_HOST}}
DATABASE_PORT={{DATABASE_PORT}}
DATABASE_NAME={{DATABASE_NAME}}
DATABASE_USER={{DATABASE_USER}}
DATABASE_PASSWORD={{DATABASE_PASSWORD}}
```

#### **步骤2：修改环境配置文件**

**开发环境 (.env.development)**
```bash
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=startup_dev
DATABASE_USER=dev_user
DATABASE_PASSWORD=dev_password
```

**生产环境 (.env.production)**
```bash
DATABASE_HOST=prod-db.guangliangzhisuan.com
DATABASE_PORT=5432
DATABASE_NAME=startup_prod
DATABASE_USER=prod_user
DATABASE_PASSWORD=secure_prod_password
```

#### **步骤3：重新构建配置**
```bash
# 开发环境
cd config
./build-dev.sh

# 生产环境
cd config
./build-prod.sh
```

### 变量类型说明

#### **1. 简单变量（直接值）**
```bash
# 模板中：
API_TIMEOUT={{API_TIMEOUT}}

# 环境文件中：
API_TIMEOUT=30
```

#### **2. 组合变量（使用其他变量）**
```bash
# 模板中：
DATABASE_URL=${PROTOCOL}://${DATABASE_HOST}:${DATABASE_PORT}/${DATABASE_NAME}

# 环境文件中只需定义基础变量：
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=mydb
```

#### **3. 条件变量（环境特定）**
```bash
# 开发环境：
DEBUG=true
LOG_LEVEL=debug

# 生产环境：
DEBUG=false
LOG_LEVEL=info
```

## 🛡️ 敏感信息安全处理（后续规划）

> **注意**：当前配置包含敏感信息（API密钥等），建议在生产部署前实施以下安全措施。

### **安全风险评估**
```bash
当前风险：
⚠️ API密钥直接写在配置文件中
⚠️ 数据库密码明文存储
⚠️ 第三方服务密钥暴露

影响：
- 如果Git仓库泄露，敏感信息会被暴露
- 团队成员都能看到生产环境密钥
- 密钥轮换困难
```

### **推荐的安全方案**

#### **方案A：GitHub Secrets + 环境变量注入（推荐）**
```bash
1. 将敏感信息移到GitHub Secrets
2. 配置文件使用占位符：MODELSCOPE_ACCESS_TOKEN={{MODELSCOPE_ACCESS_TOKEN}}
3. CI/CD时通过环境变量注入真实值
4. 云服务器不存储明文密钥
```

#### **方案B：分层配置文件**
```bash
config/
├── .env.production.public  # 公开配置（提交Git）
├── .env.production.secret  # 敏感配置（不提交Git）
└── .gitignore             # 忽略.secret文件
```

#### **方案C：环境变量优先级**
```bash
# 配置文件中：
MODELSCOPE_ACCESS_TOKEN=${MODELSCOPE_ACCESS_TOKEN:-default_value}

# 云服务器上设置：
export MODELSCOPE_ACCESS_TOKEN="real_token_value"
```

### **安全实施计划**
```bash
阶段1：评估和分类
- 识别所有敏感信息
- 分类：公开信息 vs 敏感信息

阶段2：重构配置
- 分离敏感和非敏感配置
- 设置GitHub Secrets
- 更新.gitignore

阶段3：CI/CD集成
- 配置GitHub Actions
- 实现自动化安全部署
- 测试部署流程

阶段4：安全加固
- 设置Private仓库
- 定期轮换密钥
- 访问控制和审计
```

### **立即可采取的临时措施**
```bash
1. 设置Git仓库为Private模式
2. 限制协作者权限
3. 在.gitignore中添加：
   .env
   .env.local
   *.secret
   *.key
```

## 🎯 最佳实践

### 日常开发流程
```bash
1. 修改代码
2. 如需新配置 → 按上述流程添加变量
3. 重新构建开发配置：./build-dev.sh
4. 启动开发服务
```

### 部署生产流程
```bash
1. 代码开发完成
2. 确认所有配置变量已添加
3. 构建生产配置：./build-prod.sh
4. 验证生成的.env文件
5. 部署到云服务器
```

### 团队协作流程
```bash
1. 开发者A添加新功能需要新配置
2. 修改模板和环境文件
3. 提交代码（包含配置文件修改）
4. 开发者B拉取代码后运行：./build-dev.sh
5. 自动获得正确的开发环境配置
```

### 添加新配置
1. 在`.env.template`中定义变量结构
2. 在各环境文件中添加对应的值
3. 重新构建配置文件

### 修改URL结构
1. 只需修改`.env.template`中的URL模板
2. 所有环境自动继承变更

### 环境特定配置
- 将通用配置放在模板中
- 将环境差异放在对应的环境文件中

## 📞 技术支持

如果遇到配置问题：
1. 检查构建脚本输出的错误信息
2. 验证环境变量文件格式
3. 确认模板中的变量都有对应的值定义
4. 使用`--validate`参数检查配置完整性

### 常见问题排查
```bash
问题：变量没有被替换
解决：检查变量名是否在环境文件中定义

问题：URL格式不正确
解决：验证基础变量（PROTOCOL, DOMAIN_HOST等）是否正确

问题：服务启动失败
解决：检查生成的.env文件，确认所有必需变量都有值
```