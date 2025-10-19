#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JoyAgent-Core Python版本主应用入口
对应原Java文件: com.jd.genie.GenieApplication
"""

import uvicorn
from fastapi import FastAPI, HTTPException as FastAPIHTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os
import sys
from pathlib import Path
from dotenv import load_dotenv


# 加载环境变量 - 按优先级：.env.local > .env
# 从当前文件向上找到项目根目录
current_file = Path(__file__).resolve()
project_root = current_file

# 向上查找直到找到包含.env文件的目录，最多查找5层
max_levels = 5
for _ in range(max_levels):
    if project_root.parent == project_root:  # 到达根目录
        break
    if (project_root / ".env").exists() or (project_root / ".env.local").exists():
        break
    project_root = project_root.parent

# 如果没找到，使用相对路径（从joyagent-core目录向上两层到项目根目录）
if not (project_root / ".env").exists() and not (project_root / ".env.local").exists():
    # 从 backend/joyagent-core/src/main/python/com/jd/genie/ 向上到项目根目录
    # 路径: backend/joyagent-core/src/main/python/com/jd/genie/GenieApplication.py
    # 需要向上9级到达项目根目录 D:\创业星球\
    project_root = Path(__file__).resolve().parent.parent.parent.parent.parent.parent.parent.parent.parent

print(f"[DEBUG] 项目根目录: {project_root}")
config_dir = project_root / "config"
print(f"[DEBUG] config/.env文件存在: {(config_dir / '.env').exists()}")
print(f"[DEBUG] config/.env.local文件存在: {(config_dir / '.env.local').exists()}")

# 先加载.env，再加载.env.local（后者会覆盖前者）
# 环境变量文件在config目录下
config_dir = project_root / "config"

# 根据环境变量或默认值判断环境
environment = os.getenv("APP_ENV", "development")  # 默认开发环境

# 按优先级选择唯一的环境文件加载
env_files = [
    f".env.{environment}",  # .env.development 或 .env.production (首选)
    ".env.local",           # 本地覆盖文件
    ".env"                  # 通用环境文件（兼容性）
]

loaded_env_file = None
for env_file in env_files:
    env_path = config_dir / env_file
    if env_path.exists():
        load_dotenv(env_path)
        loaded_env_file = env_file
        print(f"[DEBUG] 已加载 {env_file} 文件")
        break  # 只加载第一个找到的文件

if loaded_env_file:
    print(f"[DEBUG] 当前环境: {environment}, 使用配置: {loaded_env_file}")
else:
    print(f"[DEBUG] 警告: 未找到任何环境配置文件！")

# 手动处理变量引用（因为dotenv不支持变量展开）
def expand_env_vars():
    """展开环境变量中的变量引用"""
    import os
    
    # 获取MODELSCOPE_ACCESS_TOKEN
    modelscope_token = os.getenv("MODELSCOPE_ACCESS_TOKEN")
    if modelscope_token:
        # 设置依赖的环境变量
        os.environ["JOYAGENT_API_KEY"] = modelscope_token
        os.environ["OPENAI_API_KEY"] = modelscope_token
        print(f"[DEBUG] 已展开环境变量引用")
    
    # 获取其他URL配置
    modelscope_api_url = os.getenv("MODELSCOPE_API_INFERENCE_URL")
    modelscope_dashscope_url = os.getenv("MODELSCOPE_DASHSCOPE_URL")
    
    if modelscope_dashscope_url:
        os.environ["JOYAGENT_BASE_URL"] = modelscope_dashscope_url
    
    if modelscope_api_url:
        os.environ["OPENAI_BASE_URL"] = modelscope_api_url

# 展开环境变量
expand_env_vars()

# 重新初始化LLM服务以使用更新的环境变量
print("[DEBUG] 重新初始化LLM服务...")
try:
    from com.jd.genie.agent.llm.LLMService import llm_service
    llm_service.reload_config()
    if llm_service.is_available():
        print("[DEBUG] LLM服务重新初始化成功")
    else:
        print("[DEBUG] LLM服务重新初始化后仍不可用")
except Exception as e:
    print(f"[DEBUG] LLM服务重新初始化失败: {e}")

# 验证最终的环境变量状态
print(f"[DEBUG] 最终环境变量状态:")
print(f"[DEBUG] - MODELSCOPE_ACCESS_TOKEN: {'已设置' if os.getenv('MODELSCOPE_ACCESS_TOKEN') else '未设置'}")
print(f"[DEBUG] - JOYAGENT_API_KEY: {'已设置' if os.getenv('JOYAGENT_API_KEY') else '未设置'}")
print(f"[DEBUG] - OPENAI_API_KEY: {'已设置' if os.getenv('OPENAI_API_KEY') else '未设置'}")

# 添加系统路径以便导入模块
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from com.jd.genie.controller.GenieController import router as genie_router
from com.jd.genie.controller.StartupAgentsController import router as startup_agents_router
from com.jd.genie.controller.ChatSessionController import router as chat_session_router
from com.jd.genie.controller.DirectModeController import router as direct_mode_router
from com.jd.genie.controller.DualAgentController import router as dual_agent_router
from com.jd.genie.controller.HypothesesController import router as hypotheses_router
from com.jd.genie.controller.FileUploadController import router as file_upload_router

from com.jd.genie.controller.GuidanceAgentV2Controller import router as guidance_v2_router
from com.jd.genie.controller.ScoringAgentV2Controller import router as scoring_v2_router
from com.jd.genie.config.GenieConfig import GenieConfig
from com.jd.genie.util.SseUtil import setup_sse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    print("JoyAgent-Core Python版本启动中...")
    
    # 初始化配置
    config = GenieConfig()
    app.state.config = config
    
    print("JoyAgent-Core 启动完成")
    yield
    
    # 关闭时清理
    print("JoyAgent-Core 正在关闭...")


def create_app() -> FastAPI:
    """创建FastAPI应用"""
    app = FastAPI(
        title="JoyAgent-Core",
        description="创业星球多智能体系统核心服务 - Python版本",
        version="1.0.0",
        lifespan=lifespan
    )
    
    # CORS中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 注册路由
    app.include_router(genie_router, prefix="")
    app.include_router(startup_agents_router, prefix="/api/startup-agents", tags=["startup-agents"])
    app.include_router(chat_session_router, prefix="/api/chat", tags=["chat-sessions"])
    app.include_router(direct_mode_router, prefix="/api", tags=["direct-mode"])
    app.include_router(dual_agent_router)
    app.include_router(hypotheses_router, prefix="", tags=["hypotheses"])
    app.include_router(file_upload_router, prefix="/api", tags=["file-upload"])
    
    app.include_router(guidance_v2_router, prefix="/api/v2", tags=["guidance-v2"])
    app.include_router(scoring_v2_router, prefix="/api/v2", tags=["scoring-v2"])
    
    # 设置SSE支持
    setup_sse(app)
    
    # 配置静态文件服务
    frontend_dist_path = Path("/app/frontend/dist")
    if frontend_dist_path.exists():
        # 1. 挂载主要静态资源目录
        if (frontend_dist_path / "assets").exists():
            app.mount("/assets", StaticFiles(directory=str(frontend_dist_path / "assets")), name="assets")
            print(f"[INFO] Assets静态文件服务已配置: {frontend_dist_path / 'assets'}")
        
        if (frontend_dist_path / "images").exists():
            app.mount("/images", StaticFiles(directory=str(frontend_dist_path / "images")), name="images")
            print(f"[INFO] Images静态文件服务已配置: {frontend_dist_path / 'images'}")
        
        if (frontend_dist_path / "markers").exists():
            app.mount("/markers", StaticFiles(directory=str(frontend_dist_path / "markers")), name="markers")
            print(f"[INFO] Markers静态文件服务已配置: {frontend_dist_path / 'markers'}")
        
        # 2. 处理根级静态文件（favicon, manifest等）
        @app.get("/favicon.svg")
        async def serve_favicon():
            favicon_path = frontend_dist_path / "favicon.svg"
            if favicon_path.exists():
                return FileResponse(str(favicon_path))
            return {"detail": "Favicon not found"}
        
        @app.get("/manifest.json")
        async def serve_manifest():
            manifest_path = frontend_dist_path / "manifest.json"
            if manifest_path.exists():
                return FileResponse(str(manifest_path))
            return {"detail": "Manifest not found"}
        
        # 3. 根路径返回index.html
        @app.get("/")
        async def serve_frontend():
            index_path = frontend_dist_path / "index.html"
            if index_path.exists():
                return FileResponse(str(index_path))
            return {"message": "Frontend not found"}
        
        # 4. 兜底机制：处理其他可能的静态文件请求
        @app.get("/{file_path:path}")
        async def serve_static_files(file_path: str):
            # 只处理明确的静态文件扩展名，避免与API路由冲突
            static_extensions = {'.js', '.css', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff', '.woff2', '.ttf', '.eot', '.json', '.xml', '.txt'}
            
            # 检查文件扩展名
            file_ext = Path(file_path).suffix.lower()
            if file_ext not in static_extensions:
                # 不是静态文件，返回404让其他路由处理
                raise FastAPIHTTPException(status_code=404, detail="Not found")
            
            # 构建文件路径
            static_file_path = frontend_dist_path / file_path
            
            # 安全检查：确保文件在允许的目录内
            try:
                static_file_path = static_file_path.resolve()
                frontend_dist_path_resolved = frontend_dist_path.resolve()
                if not str(static_file_path).startswith(str(frontend_dist_path_resolved)):
                    raise FastAPIHTTPException(status_code=403, detail="Access denied")
            except Exception as _e:
                raise FastAPIHTTPException(status_code=403, detail="Access denied")
            
            # 返回文件
            if static_file_path.exists() and static_file_path.is_file():
                return FileResponse(str(static_file_path))
            
            raise FastAPIHTTPException(status_code=404, detail="File not found")
        
        print(f"[INFO] 前端静态文件服务已完整配置: {frontend_dist_path}")
    else:
        print(f"[WARNING] 前端文件目录不存在: {frontend_dist_path}")
    
    return app


app = create_app()


def main():
    """主函数"""
    port = int(os.getenv("SERVER_PORT", 8080))
    host = os.getenv("SERVER_HOST", "0.0.0.0")
    
    print(f"启动JoyAgent-Core服务: http://{host}:{port}")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=False,
        log_level="info"
    )


if __name__ == "__main__":
    main()