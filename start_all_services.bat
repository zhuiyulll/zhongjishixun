@echo off
echo ========================================
echo    智能作业批改系统 - 服务启动器
echo ========================================
echo.

echo [1/6] 启动用户认证服务 (端口5003)...
start "用户认证服务" cmd /k "cd /d %~dp0backend && python user_auth_service.py"

echo [2/6] 启动文字提取服务 (端口5000)...
timeout /t 2 /nobreak >nul
start "文字提取服务" cmd /k "cd /d %~dp0backend && python text_extraction_service.py"

echo [3/6] 启动作业批改服务 (端口5001)...
timeout /t 2 /nobreak >nul
start "作业批改服务" cmd /k "cd /d %~dp0backend && python homework_correction_service.py"

echo [4/6] 启动同类题生成服务 (端口5002)...
timeout /t 2 /nobreak >nul
start "同类题生成服务" cmd /k "cd /d %~dp0backend && python similar_question_generator.py"

echo [5/6] 启动拍照搜题服务 (端口5009)...
timeout /t 2 /nobreak >nul
start "拍照搜题服务" cmd /k "cd /d %~dp0backend && python photo_question_search_service.py"

echo [6/6] 启动前端静态服务器 (端口8080)...
timeout /t 2 /nobreak >nul
start "前端服务器" cmd /k "cd /d %~dp0frontend\前端 && python -m http.server 8080"

echo.
echo ========================================
echo 所有服务正在启动中...
echo 服务窗口将在新的命令行窗口中运行
echo 关闭对应窗口可停止相应服务
echo.
echo 访问地址:
echo - 前端页面: http://localhost:8080
echo - 用户认证服务: http://localhost:5003
echo - 文字提取服务: http://localhost:5000
echo - 作业批改服务: http://localhost:5001
echo - 同类题生成服务: http://localhost:5002
echo - 拍照搜题服务: http://localhost:5009
echo ========================================
echo.
pause