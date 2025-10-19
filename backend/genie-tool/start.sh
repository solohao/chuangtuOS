#!/usr/bin/env bash

# 加载环境变量（使用config目录下的环境文件）
CONFIG_DIR="../../config"
APP_ENV="${APP_ENV:-development}"  # 默认开发环境

echo "[INFO] genie-tool 加载 ${APP_ENV} 环境配置..."

# 按优先级加载环境文件
ENV_FILES=(
    "${CONFIG_DIR}/.env.${APP_ENV}"     # .env.development 或 .env.production
    "${CONFIG_DIR}/.env.local"          # 本地覆盖文件
    "${CONFIG_DIR}/.env"                 # 通用环境文件（兼容性）
)

LOADED_ANY=false
for env_file in "${ENV_FILES[@]}"; do
    if [ -f "$env_file" ]; then
        echo "[INFO] 加载配置文件: $env_file"
        export $(cat "$env_file" | grep -v '^#' | xargs)
        LOADED_ANY=true
    fi
done

if [ "$LOADED_ANY" = false ]; then
    echo "[WARNING] 警告: 未找到任何环境配置文件，请检查 ${CONFIG_DIR} 目录"
fi

export APP_ENV

# 激活虚拟环境
. .venv/bin/activate

# 运行Python服务器
python server.py
