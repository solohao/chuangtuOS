# ========================================
# Step 1: 停止所有开发环境容器
# ========================================
cd docker
docker-compose -f docker-compose.dev.yml down

# ========================================
# Step 2: 删除所有相关容器（如果有残留）
# ========================================
docker ps -a | findstr "chuangyexingqiu-dev"
# 如果有残留容器，手动删除：
# docker rm -f <容器ID>

# ========================================
# Step 3: 删除开发环境镜像
# ========================================
docker images | findstr "chuangyexingqiu-dev"
docker rmi chuangyexingqiu-dev-backend-dev
docker rmi node:18-alpine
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
# Step 6: 重新构建并启动（不使用缓存）
# ========================================
docker-compose -f docker-compose.dev.yml build --no-cache

# ========================================
# Step 7: 启动所有服务
# ========================================
docker-compose -f docker-compose.dev.yml up -d

# ========================================
# Step 8: 查看启动状态
# ========================================
docker-compose -f docker-compose.dev.yml ps

# ========================================
# Step 9: 查看日志
# ========================================
docker-compose -f docker-compose.dev.yml logs -f