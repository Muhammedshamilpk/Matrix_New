@echo off
echo ==========================================
echo STOPPING PROCESSES ON PORT 8000 (BACKEND)
echo ==========================================

for /f "tokens=5" %%a in ('netstat -aon ^| find ":8000" ^| find "LISTENING"') do (
    echo Killing PID: %%a
    taskkill /f /pid %%a
)

echo ==========================================
echo CLEANUP COMPLETE
echo ==========================================
echo.
echo Now please run 'start_backend.bat' again in a new window.
echo.
pause
