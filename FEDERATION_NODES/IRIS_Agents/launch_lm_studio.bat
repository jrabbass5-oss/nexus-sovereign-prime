@echo off
REM LM Studio Local Server Launcher
REM Starts LM Studio API server on localhost:1234
REM 
REM Usage: launch_lm_studio.bat
REM
REM Models available:
REM   - gpt-oss-20b (11.5 GB, excellent quality)
REM   - ministral-14b (7.8 GB, balanced)
REM   - deepseek-8b (4.8 GB, fast)

echo.
echo ========================================
echo  LM Studio Integration Launcher
echo ========================================
echo.
echo Starting LM Studio local server...
echo Server will be available at: http://localhost:1234/v1
echo.
echo Open this URL in LM Studio app:
echo   http://localhost:1234
echo.
echo Available models in your library:
echo   1. gpt-oss-20b-MXFP4.gguf (11.5 GB)
echo   2. Ministral-3-14B-Reasoning-2512-Q4_K_M.gguf (7.8 GB)
echo   3. DeepSeek-R1-0528-Qwen3-8B-Q4_K_M.gguf (4.8 GB)
echo.
echo To use with SAGE/EZRA, set use_local_model=True
echo.
pause
REM Note: LM Studio must be installed separately from lmstudio.ai
echo Opening LM Studio...
start "" "C:\Program Files\LM Studio\LM Studio.exe"
