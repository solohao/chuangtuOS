FROM python:3.11-slim

WORKDIR /app

# 网络优化环境变量
ENV UV_TIMEOUT=300
ENV UV_RETRIES=3
ENV PIP_DEFAULT_TIMEOUT=300

# 替换APT源为阿里云镜像
RUN rm -f /etc/apt/sources.list.d/debian.sources && \
    echo 'deb https://mirrors.aliyun.com/debian/ bookworm main contrib non-free non-free-firmware' > /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian-security bookworm-security main contrib non-free non-free-firmware' >> /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian/ bookworm-updates main contrib non-free non-free-firmware' >> /etc/apt/sources.list

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/* && apt-get clean

# 配置pip镜像源
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple && \
    pip install --upgrade pip

# 创建优化的requirements文件（保留核心功能，减少构建时间）
RUN echo "fastapi>=0.100.0" > requirements.optimized.txt && \
    echo "uvicorn[standard]>=0.23.0" >> requirements.optimized.txt && \
    echo "pydantic>=2.0.0" >> requirements.optimized.txt && \
    echo "python-dotenv>=1.0.0" >> requirements.optimized.txt && \
    echo "loguru>=0.7.0" >> requirements.optimized.txt && \
    echo "httpx>=0.24.0" >> requirements.optimized.txt && \
    echo "aiofiles>=23.0.0" >> requirements.optimized.txt && \
    echo "python-multipart>=0.0.6" >> requirements.optimized.txt && \
    echo "chromadb>=0.4.0" >> requirements.optimized.txt && \
    echo "scikit-learn>=1.3.0" >> requirements.optimized.txt && \
    echo "numpy>=1.24.0" >> requirements.optimized.txt && \
    echo "jieba>=0.42.1" >> requirements.optimized.txt && \
    echo "sentence-transformers>=2.2.0" >> requirements.optimized.txt && \
    echo "openai>=1.0.0" >> requirements.optimized.txt && \
    echo "PyPDF2>=3.0.0" >> requirements.optimized.txt && \
    echo "python-docx>=0.8.11" >> requirements.optimized.txt && \
    echo "orjson>=3.8.0" >> requirements.optimized.txt && \
    echo "jinja2" >> requirements.optimized.txt && \
    echo "langchain-core>=0.1.0" >> requirements.optimized.txt && \
    echo "tiktoken>=0.5.0" >> requirements.optimized.txt

# 多重备份安装策略
RUN (pip install --no-cache-dir -i https://pypi.douban.com/simple -r requirements.optimized.txt) || \
    (pip install --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple -r requirements.optimized.txt) || \
    (pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.optimized.txt) || \
    (pip install --no-cache-dir -i https://pypi.org/simple -r requirements.optimized.txt)

# 下载轻量嵌入模型作为备份
RUN python -c "\
try:\
    from sentence_transformers import SentenceTransformer;\
    print('📦 下载轻量嵌入模型...');\
    model = SentenceTransformer('all-MiniLM-L6-v2');\
    print('✅ 轻量嵌入模型下载完成')\
except Exception as e:\
    print(f'⚠️ 嵌入模型下载失败，将使用API模式: {e}')\
"

# 复制应用代码
COPY . .

# 创建存储目录
RUN mkdir -p /app/storage/chroma /app/logs

# 设置环境变量
ENV PYTHONPATH=/app
ENV STORAGE_PATH=/app/storage
ENV LOG_LEVEL=INFO

# 暴露端口
EXPOSE 1603

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD curl -f http://localhost:1603/health || exit 1

# 启动命令
CMD ["python", "main.py"]