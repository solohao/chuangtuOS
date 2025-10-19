# ========================================
# Step 1: 停止所有生产环境容器
# ========================================
cd docker
docker-compose -f docker-compose.prod.yml down

# ========================================
# Step 2: 删除所有相关容器（如果有残留）
# ========================================
docker ps -a | findstr "chuangyexingqiu"
# 如果有残留容器，手动删除：
# docker rm -f <容器ID>

# ========================================
# Step 3: 删除生产环境镜像
# ========================================
docker images | findstr "chuangyexingqiu"
docker rmi chuangyexingqiu-chuangyexingqiu
docker rmi chuangyexingqiu-rag-service
docker rmi nginx:alpine

# ========================================
# Step 4: 清理 Docker 缓存
# ========================================
docker builder prune -f
docker system prune -f
docker volume prune -f

# ========================================
# Step 5: 清理构建缓存（可选，最彻底）
# ========================================
docker builder prune -a -f

# ========================================
# Step 6: 确保环境变量文件存在
# ========================================
# 检查 config/.env.production 是否存在
dir ..\config\.env.production

# ========================================
# Step 7: 重新构建镜像（不使用缓存）
# ========================================
docker-compose -f docker-compose.prod.yml build --no-cache

# ========================================
# Step 8: 启动所有服务
# ========================================
docker-compose -f docker-compose.prod.yml up -d

# ========================================
# Step 9: 查看启动状态
# ========================================
docker-compose -f docker-compose.prod.yml ps

# ========================================
# Step 10: 查看日志
# ========================================
docker-compose -f docker-compose.prod.yml logs -f

# ========================================
# Step 11: 健康检查
# ========================================
curl http://localhost/health
# 或访问实际域名
# curl https://chuangyexingqiu.guangliangzhisuan.com/health