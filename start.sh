#!/bin/bash

echo "========================================"
echo "  知识图谱增强RAG系统 - 启动中..."
echo "========================================"

# 进入项目目录
cd "$(dirname "$0")"

# 检查Python
if ! command -v python &> /dev/null; then
    echo "[错误] 未找到Python，请先安装Python"
    exit 1
fi

# 启动API服务
echo "[1/2] 启动API服务 (端口8000)..."
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!

# 等待API启动
sleep 5

# 启动Gradio前端
echo "[2/2] 启动前端界面 (端口7860)..."
python frontend/gradio_app.py &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo "  启动完成！"
echo "========================================"
echo "  前端界面: http://localhost:7860"
echo "  API文档:  http://localhost:8000/docs"
echo "========================================"
echo ""
echo "API PID: $API_PID"
echo "Frontend PID: $FRONTEND_PID"
echo ""
echo "按 Ctrl+C 停止服务"

# 等待子进程
wait