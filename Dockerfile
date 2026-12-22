# 使用包含 Python 3.12 运行环境的官方基础镜像
FROM python:3.12-slim

# 从官方镜像复制 uv，容器内的 Python 环境与依赖全部由 uv 管理
COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# 先复制锁文件与元数据，按 pyproject.toml + uv.lock 可复现地安装依赖（含 dev 组 pytest）
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --group dev --no-install-project

# 再复制项目源码和测试代码，并以可编辑方式安装项目本身
COPY src ./src
COPY tests ./tests
RUN uv sync --frozen --group dev

# 默认启动命令：直接运行容器即执行项目全部 pytest 测试
CMD ["uv", "run", "--no-sync", "pytest", "-q"]
