@echo off
echo ========================================
echo    智能作业批改系统 - 服务停止器
echo ========================================
echo.

echo 正在停止所有后台服务...

echo [1/4] 停止文字提取服务 (端口5000)...
for /f "tokens=2" %%i in ('tasklist /fi "windowtitle eq 文字提取服务*" /fo csv ^| find "python.exe"') do (
    taskkill /PID %%i /F >nul 2>&1
)

echo [2/4] 停止作业批改服务 (端口5001)...
for /f "tokens=2" %%i in ('tasklist /fi "windowtitle eq 作业批改服务*" /fo csv ^| find "python.exe"') do (
    taskkill /PID %%i /F >nul 2>&1
)

echo [3/4] 停止同类题生成服务 (端口5002)...
for /f "tokens=2" %%i in ('tasklist /fi "windowtitle eq 同类题生成服务*" /fo csv ^| find "python.exe"') do (
    taskkill /PID %%i /F >nul 2>&1
)

echo [4/4] 停止前端静态服务器 (端口8080)...
for /f "tokens=2" %%i in ('tasklist /fi "windowtitle eq 前端服务器*" /fo csv ^| find "python.exe"') do (
    taskkill /PID %%i /F >nul 2>&1
)

echo 强制停止所有相关Python进程...
taskkill /f /im python.exe >nul 2>&1

echo.
echo ========================================
echo ✅ 所有服务已停止！
echo ========================================
echo.
pause