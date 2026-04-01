@echo off
REM EZRA Backend - Gunicorn Deployment Script (Windows)
REM Usage: deploy.bat [start|stop|status|logs]

setlocal enabledelayedexpansion

set PROJECT_DIR=%~dp0
set VENV_DIR=%PROJECT_DIR%venv
set WORKERS=4
set PORT=5000
set BIND=0.0.0.0:%PORT%
set LOGDIR=%PROJECT_DIR%logs
set PIDFILE=%LOGDIR%\gunicorn.pid

if not exist "%LOGDIR%" mkdir "%LOGDIR%"

if "%1"=="" goto status
if "%1"=="start" goto start_server
if "%1"=="stop" goto stop_server
if "%1"=="restart" goto restart_server
if "%1"=="status" goto status_server
if "%1"=="logs" goto show_logs

echo Usage: deploy.bat [start^|stop^|restart^|status^|logs]
goto end

:start_server
echo [INFO] Starting EZRA Backend...

if not exist "%VENV_DIR%" (
    echo [INFO] Creating virtual environment...
    python -m venv "%VENV_DIR%"
    echo [INFO] Installing dependencies...
    call "%VENV_DIR%\Scripts\pip.exe" install -r "%PROJECT_DIR%requirements-prod.txt"
)

cd /d "%PROJECT_DIR%"
call "%VENV_DIR%\Scripts\activate.bat"

echo [INFO] Starting Gunicorn with %WORKERS% workers on %BIND%
start "EZRA Backend" cmd /k gunicorn ^
    --workers %WORKERS% ^
    --bind %BIND% ^
    --config gunicorn_config.py ^
    --log-file "%LOGDIR%\access.log" ^
    --error-logfile "%LOGDIR%\error.log" ^
    wsgi:application

echo [INFO] ^✅ Server started
echo [INFO] ^📝 Logs: %LOGDIR%\access.log
goto end

:stop_server
echo [INFO] Stopping EZRA Backend...
taskkill /FI "WINDOWTITLE eq EZRA Backend" /T /F >nul 2>&1
if %ERRORLEVEL% == 0 (
    echo [INFO] ^✅ Server stopped
) else (
    echo [WARN] No server process found
)
goto end

:restart_server
echo [INFO] Restarting EZRA Backend...
call :stop_server
timeout /t 2 /nobreak
call :start_server
goto end

:status_server
echo [INFO] Checking EZRA Backend status...
tasklist | find /i "python.exe" >nul
if %ERRORLEVEL% == 0 (
    echo [INFO] ^✅ Server appears to be running
    tasklist /v | find /i "python"
) else (
    echo [ERROR] Server is NOT running
)
goto end

:show_logs
echo [INFO] ^📜 Recent logs:
if exist "%LOGDIR%\access.log" (
    echo.
    echo === ACCESS LOG ===
    powershell -Command "Get-Content '%LOGDIR%\access.log' | Select-Object -Last 20"
)
if exist "%LOGDIR%\error.log" (
    echo.
    echo === ERROR LOG ===
    powershell -Command "Get-Content '%LOGDIR%\error.log' | Select-Object -Last 20"
)
goto end

:end
endlocal
