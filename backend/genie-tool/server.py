# -*- coding: utf-8 -*-
# =====================
# 
# 
# Author: liumin.423
# Date:   2025/7/7
# =====================
import os
from optparse import OptionParser
from pathlib import Path

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from loguru import logger
from starlette.middleware.cors import CORSMiddleware

from genie_tool.util.middleware_util import UnknownException, HTTPProcessTimeMiddleware

# 按优先级加载环境变量：config目录下的环境文件
import os
from pathlib import Path

# 获取项目根目录和config目录
project_root = Path(__file__).parent.parent.parent
config_dir = project_root / "config"
environment = os.getenv("APP_ENV", "development")

# 按优先级选择唯一的环境文件加载
env_files = [
    config_dir / f".env.{environment}",  # .env.development 或 .env.production (首选)
    config_dir / ".env.local",           # 本地覆盖文件
    config_dir / ".env",                 # 通用环境文件（兼容性）
]

loaded_env_file = None
for env_file in env_files:
    if env_file.exists():
        print(f"[INFO] genie-tool 加载配置文件: {env_file}")
        load_dotenv(env_file)
        loaded_env_file = env_file
        break  # 只加载第一个找到的文件

if not loaded_env_file:
    print(f"[WARNING] genie-tool 警告: 未找到环境配置文件 (.env.{environment})")


def print_logo():
    from pyfiglet import Figlet
    f = Figlet(font="slant")
    print(f.renderText("Genie Tool"))


def log_setting():
    log_path = os.getenv("LOG_PATH", Path(__file__).resolve().parent / "logs" / "server.log")
    log_format = "{time:YYYY-MM-DD HH:mm:ss.SSS} {level} {module}.{function} {message}"
    logger.add(log_path, format=log_format, rotation="200 MB")


def create_app() -> FastAPI:
    _app = FastAPI(
        on_startup=[log_setting, print_logo]
    )

    register_middleware(_app)
    register_router(_app)

    return _app

def register_middleware(app: FastAPI):
    app.add_middleware(UnknownException)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
    )
    app.add_middleware(HTTPProcessTimeMiddleware)


def register_router(app: FastAPI):
    from genie_tool.api import api_router
    app.include_router(api_router)
    
    # 添加健康检查路由
    @app.get("/health")
    async def health_check():
        return {"status": "ok", "service": "genie-tool"}


app = create_app()


if __name__ == "__main__":
    parser = OptionParser()
    parser.add_option("--host", dest="host", type="string", default="0.0.0.0")
    parser.add_option("--port", dest="port", type="int", default=1601)
    parser.add_option("--workers", dest="workers", type="int", default=10)
    (options, args) = parser.parse_args()

    print(f"Start params: {options}")

    uvicorn.run(
        app="server:app",
        host=options.host,
        port=options.port,
        workers=options.workers,
        reload=os.getenv("ENV", "local") == "local",
    )
