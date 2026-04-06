@echo off
chcp 65001 >nul
echo ========================================
echo   知识图谱增强RAG系统 - 启动中...
echo ========================================

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python
    pause
    exit /b 1
)

:: 启动API服务
echo [1/2] 启动API服务 (端口8000)...
start "RAG-API" cmd /k "cd /d %~dp0 && python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000"

:: 等待API启动
timeout /t 5 /nobreak >nul

:: 启动Gradio前端
echo [2/2] 启动前端界面 (端口7860)...
start "RAG-Frontend" cmd /k "cd /d %~dp0 && python frontend/gradio_app.py"

echo.
echo ========================================
echo   启动完成！
echo ========================================
echo   前端界面: http://localhost:7860
echo   API文档:  http://localhost:8000/docs
echo ========================================
echo.
echo 按任意键打开浏览器...
pause >nul
start http://localhost:7860