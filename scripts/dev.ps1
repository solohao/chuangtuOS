# 开发环境启动脚本 - 支持热重载
# 用法: .\dev.ps1

Write-Host "=== 启动开发环境（热重载模式） ===" -ForegroundColor Cyan

# 设置开发环境变量 - 使用模板中的端口配置
$env:APP_ENV = "dev"
$env:NODE_ENV = "development"

# 从.env文件读取端口配置，如果不存在则使用默认值
$envPath = "..\..\.env"
if (Test-Path $envPath) {
    Get-Content $envPath | ForEach-Object {
        if ($_ -match "^([^#][^=]+)=(.*)$") {
            [Environment]::SetEnvironmentVariable($matches[1], $matches[2], "Process")
        }
    }
}

# 设置默认端口（如果环境变量中没有）
if (!$env:FRONTEND_PORT) { $env:FRONTEND_PORT = "3002" }
if (!$env:NGINX_PORT) { $env:NGINX_PORT = "8081" }
if (!$env:BACKEND_PORT) { $env:BACKEND_PORT = "8080" }
if (!$env:RAG_PORT) { $env:RAG_PORT = "1603" }

# 构建URL
$env:BASE_URL = $env:PROTOCOL + "://" + $env:DOMAIN_HOST + ":" + $env:NGINX_PORT
$env:API_BASE_URL = $env:BASE_URL

# 切换到docker目录
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location "$scriptPath\..\docker"

# 停止现有服务
Write-Host "停止现有服务..." -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml down

# 清理开发环境的镜像缓存（可选）
Write-Host "清理开发环境缓存..." -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml build --no-cache backend-dev

# 启动开发服务
Write-Host "启动开发服务（热重载模式）..." -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml up -d

# 等待服务启动
Write-Host "等待服务启动..." -ForegroundColor Yellow
Start-Sleep -Seconds 45

# 检查服务状态
Write-Host "检查服务状态..." -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml ps

# 显示日志（前几行）
Write-Host "服务启动日志:" -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml logs --tail=10

# 健康检查
Write-Host "执行健康检查..." -ForegroundColor Yellow
try {
    $healthUrl = $env:BASE_URL + "/health"
    $response = Invoke-WebRequest -Uri $healthUrl -Method GET -TimeoutSec 10
    Write-Host "✅ 健康检查通过" -ForegroundColor Green
} catch {
    Write-Host "❌ 健康检查失败: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "请检查服务日志: docker-compose -f docker-compose.dev.yml logs" -ForegroundColor Yellow
}

Write-Host "`n=== 开发环境启动完成 ===" -ForegroundColor Green
Write-Host "🌐 前端开发服务器: $($env:PROTOCOL)://$($env:DOMAIN_HOST):$($env:FRONTEND_PORT) (支持热重载)" -ForegroundColor Cyan
Write-Host "🌐 完整应用访问: $($env:BASE_URL) (通过Nginx代理)" -ForegroundColor Cyan
Write-Host "🔧 后端API: $($env:PROTOCOL)://$($env:DOMAIN_HOST):$($env:BACKEND_PORT)" -ForegroundColor Cyan
Write-Host "📚 RAG服务: $($env:PROTOCOL)://$($env:DOMAIN_HOST):$($env:RAG_PORT)" -ForegroundColor Cyan
Write-Host "🐛 Python调试端口: 5678" -ForegroundColor Cyan

Write-Host "`n📝 开发提示:" -ForegroundColor Yellow
Write-Host "• 修改前端代码会自动热重载" -ForegroundColor White
Write-Host "• 修改后端代码会自动重启服务" -ForegroundColor White
Write-Host "• 查看实时日志: docker-compose -f docker-compose.dev.yml logs -f" -ForegroundColor White
Write-Host "• 停止服务: docker-compose -f docker-compose.dev.yml down" -ForegroundColor White

Write-Host "`n🚀 开始愉快的开发吧！" -ForegroundColor Green