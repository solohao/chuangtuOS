# 统一部署脚本 - 支持开发、本地测试和生产环境
# 用法: .\deploy.ps1 [dev|local|production]

param(
    [string]$Environment = "local"
)

if ($Environment -eq "dev") {
    Write-Host "=== 开发环境部署 ===" -ForegroundColor Cyan
    Write-Host "提示: 开发环境请使用 .\dev.ps1 脚本以获得更好的体验" -ForegroundColor Yellow
    $env:APP_ENV = "dev"
    $env:BASE_URL = $env:PROTOCOL + "://" + $env:DOMAIN_HOST + $env:MAIN_PORT
    $env:API_BASE_URL = $env:PROTOCOL + "://" + $env:DOMAIN_HOST + $env:MAIN_PORT
    $healthUrl = $env:BASE_URL + "/health"
    $accessUrl = $env:BASE_URL
    $composeFile = "docker-compose.dev.yml"
} elseif ($Environment -eq "local") {
    Write-Host "=== 本地Docker环境部署 ===" -ForegroundColor Cyan
    $env:APP_ENV = "local"
    $env:BASE_URL = $env:PROTOCOL + "://" + $env:DOMAIN_HOST + $env:MAIN_PORT
    $env:API_BASE_URL = $env:PROTOCOL + "://" + $env:DOMAIN_HOST + $env:MAIN_PORT
    $healthUrl = $env:BASE_URL + "/health"
    $accessUrl = $env:BASE_URL
} elseif ($Environment -eq "production") {
    Write-Host "=== 生产环境部署 ===" -ForegroundColor Cyan
    $env:APP_ENV = "production"
    $env:BASE_URL = $env:PROTOCOL + "://" + $env:DOMAIN_HOST + $env:MAIN_PORT
    $env:API_BASE_URL = $env:PROTOCOL + "://" + $env:DOMAIN_HOST + $env:MAIN_PORT
    $healthUrl = $env:BASE_URL + "/health"
    $accessUrl = $env:BASE_URL
} else {
    Write-Host "错误: 无效的环境参数。请使用 'dev'、'local' 或 'production'" -ForegroundColor Red
    Write-Host "用法: .\deploy.ps1 [dev|local|production]" -ForegroundColor Yellow
    Write-Host "  dev        - 开发环境（推荐使用 .\dev.ps1）" -ForegroundColor Gray
    Write-Host "  local      - 本地测试环境" -ForegroundColor Gray
    Write-Host "  production - 生产环境" -ForegroundColor Gray
    exit 1
}

# 切换到docker目录
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location "$scriptPath\..\docker"

# 停止现有服务
Write-Host "停止现有服务..." -ForegroundColor Yellow
$composeFile = if ($Environment -eq "dev") { "docker-compose.dev.yml" } else { "docker-compose.prod.yml" }
docker-compose -f $composeFile down

# 构建并启动服务
Write-Host "构建并启动服务..." -ForegroundColor Yellow
$composeFile = if ($Environment -eq "dev") { "docker-compose.dev.yml" } else { "docker-compose.prod.yml" }
docker-compose -f $composeFile up --build -d

# 等待服务启动
Write-Host "等待服务启动..." -ForegroundColor Yellow
$waitTime = if ($Environment -eq "production") { 60 } else { 30 }
Start-Sleep -Seconds $waitTime

# 检查服务状态
Write-Host "检查服务状态..." -ForegroundColor Yellow
docker-compose -f $composeFile ps

# 健康检查
Write-Host "执行健康检查..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri $healthUrl -Method GET -SkipCertificateCheck
    Write-Host "健康检查通过" -ForegroundColor Green
} catch {
    Write-Host "健康检查失败: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "=== $Environment 环境部署完成 ===" -ForegroundColor Green
Write-Host "访问地址: $accessUrl" -ForegroundColor Cyan