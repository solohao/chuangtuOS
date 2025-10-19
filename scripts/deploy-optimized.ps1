# 网络优化的Docker部署脚本
# 用法: .\deploy-optimized.ps1 [dev|production]

param(
    [string]$Environment = "dev"
)

Write-Host "🚀 开始Docker网络优化部署..." -ForegroundColor Cyan

# 设置环境变量
$env:DOCKER_BUILDKIT = "1"
$env:BUILDKIT_PROGRESS = "plain"

if ($Environment -eq "dev") {
    $composeFile = "docker-compose.dev.yml"
    Write-Host "=== 开发环境部署（网络优化） ===" -ForegroundColor Green
} else {
    $composeFile = "docker-compose.prod.yml"
    Write-Host "=== 生产环境部署（网络优化） ===" -ForegroundColor Green
}

# 切换到docker目录
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location "$scriptPath\..\docker"

Write-Host "📦 清理Docker环境..." -ForegroundColor Yellow
# 停止现有服务
docker-compose -f $composeFile down 2>$null

# 清理Docker缓存
docker system prune -f

Write-Host "🔧 构建并启动服务（网络优化模式）..." -ForegroundColor Yellow

# 构建镜像（带重试机制）
$buildSuccess = $false
for ($i = 1; $i -le 3; $i++) {
    Write-Host "📦 构建尝试 $i/3..." -ForegroundColor Cyan
    
    try {
        # 使用网络优化参数构建
        docker-compose -f $composeFile build --no-cache
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ 构建成功！" -ForegroundColor Green
            $buildSuccess = $true
            break
        }
    }
    catch {
        Write-Host "❌ 构建失败，错误: $($_.Exception.Message)" -ForegroundColor Red
    }
    
    if ($i -lt 3) {
        Write-Host "⏳ 等待10秒后重试..." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
    }
}

if (-not $buildSuccess) {
    Write-Host "❌ 构建失败，请检查网络连接和配置" -ForegroundColor Red
    exit 1
}

# 启动服务
Write-Host "🎯 启动服务..." -ForegroundColor Yellow
docker-compose -f $composeFile up -d

# 等待服务启动
Write-Host "⏳ 等待服务启动..." -ForegroundColor Yellow
$waitTime = if ($Environment -eq "dev") { 60 } else { 90 }
Start-Sleep -Seconds $waitTime

# 检查服务状态
Write-Host "🔍 检查服务状态..." -ForegroundColor Yellow
docker-compose -f $composeFile ps

# 显示服务日志
Write-Host "📋 服务启动日志:" -ForegroundColor Yellow
docker-compose -f $composeFile logs --tail=10

# 健康检查
Write-Host "🏥 执行健康检查..." -ForegroundColor Yellow
try {
    $healthUrl = if ($Environment -eq "dev") { "http://localhost:8081/health" } else { "http://localhost/health" }
    $response = Invoke-WebRequest -Uri $healthUrl -Method GET -TimeoutSec 15
    Write-Host "✅ 健康检查通过" -ForegroundColor Green
} catch {
    Write-Host "⚠️ 健康检查失败: $($_.Exception.Message)" -ForegroundColor Yellow
    Write-Host "服务可能仍在启动中，请稍后手动检查" -ForegroundColor Yellow
}

Write-Host "`n🎉 部署完成！" -ForegroundColor Green

if ($Environment -eq "dev") {
    Write-Host "🌐 访问地址:" -ForegroundColor Cyan
    Write-Host "  • 前端开发服务器: http://localhost:3002 (支持热重载)" -ForegroundColor White
    Write-Host "  • 完整应用: http://localhost:8081 (通过Nginx代理)" -ForegroundColor White
    Write-Host "  • 后端API: http://localhost:8080" -ForegroundColor White
    Write-Host "  • RAG服务: http://localhost:1603" -ForegroundColor White
    Write-Host "  • RAG API文档: http://localhost:1603/docs" -ForegroundColor White
} else {
    Write-Host "🌐 访问地址:" -ForegroundColor Cyan
    Write-Host "  • 应用: http://localhost" -ForegroundColor White
    Write-Host "  • HTTPS: https://localhost (需要SSL证书)" -ForegroundColor White
}

Write-Host "`n📝 有用的命令:" -ForegroundColor Yellow
Write-Host "  • 查看日志: docker-compose -f $composeFile logs -f" -ForegroundColor White
Write-Host "  • 停止服务: docker-compose -f $composeFile down" -ForegroundColor White
Write-Host "  • 重启服务: docker-compose -f $composeFile restart" -ForegroundColor White

Write-Host "`n🚀 享受你的高速Docker部署体验！" -ForegroundColor Green
