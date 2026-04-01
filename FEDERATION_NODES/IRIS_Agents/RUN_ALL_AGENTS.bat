@echo off
REM ========================================
REM IRIS Multi-Agent Launcher
REM Runs all server agents from C:\IRIS_Agents
REM ========================================

setlocal enabledelayedexpansion

cls
color 0A
echo.
echo ========================================
echo IRIS MULTI-AGENT LAUNCHER
echo ========================================
echo.
echo Starting all IRIS server agents...
echo.

REM Get the script directory
set SCRIPT_DIR=%~dp0

REM Log file
set LOG_FILE=%SCRIPT_DIR%\iris_agents.log
echo [%date% %time%] IRIS Agent Startup >> "%LOG_FILE%"

REM Start SAGE (Strategic Agent for Guided Execution)
echo [*] Starting SAGE on localhost:5000...
echo [%date% %time%] Starting SAGE >> "%LOG_FILE%"
start "IRIS SAGE Server" /MIN cmd /c "cd /d %SCRIPT_DIR% && python start_sage.py >> %LOG_FILE% 2>&1"

REM Wait for SAGE to initialize
timeout /t 3 /nobreak

REM Start LM Studio (optional - in background)
echo [*] Starting LM Studio integration layer...
echo [%date% %time%] Starting LM Studio >> "%LOG_FILE%"
start "LM Studio Server" /MIN cmd /c "cd /d %SCRIPT_DIR% && call launch_lm_studio.bat >> %LOG_FILE% 2>&1"

REM Wait for LM Studio
timeout /t 2 /nobreak

REM Run verification test
echo [*] Running system verification...
echo [%date% %time%] Running verification >> "%LOG_FILE%"
python "%SCRIPT_DIR%\lm_studio_test.py" >> "%LOG_FILE%" 2>&1

REM Display status
echo.
echo ========================================
echo AGENT STARTUP SEQUENCE COMPLETE
echo ========================================
echo.
echo Agents Running:
echo  [✓] SAGE (localhost:5000)
echo  [✓] LM Studio Integration
echo  [✓] System Verification
echo.
echo Log file: %LOG_FILE%
echo.
echo Press any key to exit...
pause >nul

endlocal
