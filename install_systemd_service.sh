#!/bin/bash
# 创业星球后端服务 - systemd服务安装脚本

set -e

SERVICE_NAME="chuangyexingqiu-backend"
SERVICE_FILE="${SERVICE_NAME}.service"
SYSTEMD_DIR="/etc/systemd/system"
PROJECT_DIR="/www/wwwroot/chuangyexingqiu.guangliangzhisuan.com"

echo "🚀 创业星球后端服务 - systemd安装脚本"
echo "========================================"

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then
    echo "❌ 请使用root用户运行此脚本"
    exit 1
fi

# 检查项目目录
if [ ! -d "$PROJECT_DIR" ]; then
    echo "❌ 项目目录不存在: $PROJECT_DIR"
    exit 1
fi

# 检查start_backend.py
if [ ! -f "$PROJECT_DIR/start_backend.py" ]; then
    echo "❌ start_backend.py文件不存在: $PROJECT_DIR/start_backend.py"
    exit 1
fi

# 停止已存在的服务
if systemctl is-active --quiet "$SERVICE_NAME"; then
    echo "🔄 停止现有服务..."
    systemctl stop "$SERVICE_NAME"
fi

# 复制服务文件
echo "📁 安装systemd服务文件..."
cp "$SERVICE_FILE" "$SYSTEMD_DIR/"
chmod 644 "$SYSTEMD_DIR/$SERVICE_FILE"

# 重新加载systemd
echo "🔄 重新加载systemd配置..."
systemctl daemon-reload

# 启用服务（开机自启）
echo "✅ 启用服务开机自启..."
systemctl enable "$SERVICE_NAME"

# 启动服务
echo "🚀 启动后端服务..."
systemctl start "$SERVICE_NAME"

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 5

# 检查服务状态
echo "📊 检查服务状态..."
if systemctl is-active --quiet "$SERVICE_NAME"; then
    echo "✅ 服务启动成功！"
    
    echo ""
    echo "📋 服务管理命令："
    echo "  启动服务: systemctl start $SERVICE_NAME"
    echo "  停止服务: systemctl stop $SERVICE_NAME"
    echo "  重启服务: systemctl restart $SERVICE_NAME"
    echo "  查看状态: systemctl status $SERVICE_NAME"
    echo "  查看日志: journalctl -u $SERVICE_NAME -f"
    echo "  禁用自启: systemctl disable $SERVICE_NAME"
    
    echo ""
    echo "🔍 当前服务状态："
    systemctl status "$SERVICE_NAME" --no-pager -l
    
else
    echo "❌ 服务启动失败！"
    echo "查看详细错误："
    echo "journalctl -u $SERVICE_NAME --no-pager -l"
    exit 1
fi

echo ""
echo "🎉 systemd服务安装完成！"
