#!/bin/bash
# ZebraRBAC 启动脚本（集成 Nacos）

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [[ -x "$SCRIPT_DIR/venv/bin/python" ]]; then
	PYTHON_BIN="$SCRIPT_DIR/venv/bin/python"
else
	PYTHON_BIN="python"
fi

# Nacos 连接配置
export NACOS_SERVER_ADDR="localhost:8848"
export NACOS_NAMESPACE=""
export NACOS_USERNAME="nacos"
export NACOS_PASSWORD="nacos"

# 服务配置（可选，用于服务注册）
export SERVICE_IP="127.0.0.1"
export SERVICE_PORT="8000"

echo "=========================================="
echo "启动 ZebraRBAC 服务"
echo "=========================================="
echo "Nacos 服务器: $NACOS_SERVER_ADDR"
echo "命名空间: ${NACOS_NAMESPACE:-public(default)}"
echo "服务地址: $SERVICE_IP:$SERVICE_PORT"
echo "Python: $PYTHON_BIN"
echo "=========================================="
echo ""

# 启动服务
"$PYTHON_BIN" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
