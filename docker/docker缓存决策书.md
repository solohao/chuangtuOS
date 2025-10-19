📊 决策树：我需要清除缓存吗？
    你改了什么？
├─ 代码文件（.ts/.tsx/.py）
│  └─ ❌ 不需要清缓存（有 Volume 挂载）
│     └─ 甚至不需要重启（支持热重载）
│
├─ 依赖文件（package.json/requirements.txt）
│  └─ ✅ 需要清缓存 (--no-cache)
│
├─ Dockerfile
│  └─ ✅ 需要清缓存 (--no-cache)
│
├─ docker-compose.yml
│  └─ ❌ 不需要清缓存（只需 down + up）
│
├─ 环境变量（.env.development）
│  └─ ❌ 不需要清缓存（只需 restart）
│
└─ 配置文件（nginx.conf）
   └─ ❌ 不需要清缓存（只需 restart nginx）