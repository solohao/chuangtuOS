#!/bin/bash

# 加载环境变量（使用config目录下的环境文件）
CONFIG_DIR="../../config"
APP_ENV="${APP_ENV:-development}"  # 默认开发环境

echo "[INFO] 加载 ${APP_ENV} 环境配置..."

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
        set -a
        source "$env_file"
        set +a
        LOADED_ANY=true
    fi
done

if [ "$LOADED_ANY" = false ]; then
    echo "[WARNING] 警告: 未找到任何环境配置文件，请检查 ${CONFIG_DIR} 目录"
fi

export APP_ENV

# 开始启动后端程序
BASEDIR="./target/genie-backend"
CLASSPATH="$BASEDIR/conf/:$BASEDIR/lib/*"
MAIN_MODULE="com.jd.genie.GenieApplication"
LOGFILE="./genie-backend_startup.log"

echo "starting $APP_NAME :)"
java -classpath "$CLASSPATH" -Dbasedir="$BASEDIR" -Dfile.encoding="UTF-8" ${MAIN_MODULE} > $LOGFILE 2>&1 &
