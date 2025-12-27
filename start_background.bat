@echo off
echo ========================================
echo    智能作业批改系统 - 后台启动器
echo ========================================
echo.

echo 正在后台启动所有服务...
echo 服务将在后台持续运行，即使关闭此窗口
echo.

echo [1/4] 启动文字提取服务 (端口5000)...
start /B python "%~dp0backend\text_extraction_service.py" > "%~dp0logs\text_service.log" 2>&1

echo [2/4] 启动作业批改服务 (端口5001)...
timeout /t 2 /nobreak >nul
start /B python "%~dp0backend\homework_correction_service.py" > "%~dp0logs\correction_service.log" 2>&1

echo [3/4] 启动同类题生成服务 (端口5002)...
timeout /t 2 /nobreak >nul
start /B python "%~dp0backend\similar_question_generator.py" > "%~dp0logs\question_service.log" 2>&1

echo [4/4] 启动前端静态服务器 (端口8080)...
timeout /t 2 /nobreak >nul
start /B python -m http.server 8080 > "%~dp0logs\frontend_service.log" 2>&1

echo.
echo ========================================
echo 🎉 所有服务已在后台启动！
echo ========================================
echo.
echo 访问地址:
echo - 前端页面: http://localhost:8080
echo - 文字提取服务: http://localhost:5000
echo - 作业批改服务: http://localhost:5001
echo - 同类题生成服务: http://localhost:5002
echo.
echo 日志文件位置: %~dp0logs\
echo.
echo 要停止服务，请运行 stop_services.bat
echo ========================================
echo.
pause