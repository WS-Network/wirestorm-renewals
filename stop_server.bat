@echo off
REM Stop all Python processes

echo Stopping wirestorm-renewals server...

REM Kill all Python processes
taskkill /F /IM python.exe 2>nul
taskkill /F /IM pythonw.exe 2>nul

REM Also try to kill specific port
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    taskkill /F /PID %%a 2>nul
)

echo Server stopped.
echo.
echo To restart, run: start_server.bat
pause
