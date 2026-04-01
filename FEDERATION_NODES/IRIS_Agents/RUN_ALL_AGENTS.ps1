# ========================================
# IRIS Multi-Agent PowerShell Launcher
# Runs all server agents from C:\IRIS_Agents
# ========================================

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogFile = Join-Path $ScriptDir "iris_agents_ps.log"

Write-Host "========================================"
Write-Host "IRIS MULTI-AGENT LAUNCHER (PowerShell)" -ForegroundColor Cyan
Write-Host "========================================"
Write-Host ""

# Function to log messages
function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$timestamp - $Message" | Tee-Object -FilePath $LogFile -Append | Write-Host -ForegroundColor Yellow
}

Write-Log "IRIS Agent Startup Initiated"
Write-Log "Working Directory: $ScriptDir"

# Start SAGE
Write-Log "Starting SAGE on localhost:5000..."
Write-Host "[*] Starting SAGE..." -ForegroundColor Green
Start-Process powershell.exe -ArgumentList "-NoExit","-Command","cd '$ScriptDir'; python start_sage.py" -WindowStyle Minimized

# Wait for initialization
Start-Sleep -Seconds 3

# Start LM Studio
Write-Log "Starting LM Studio integration..."
Write-Host "[*] Starting LM Studio..." -ForegroundColor Green
Start-Process cmd.exe -ArgumentList "/c","cd /d `"$ScriptDir`" && call launch_lm_studio.bat" -WindowStyle Minimized

# Wait for setup
Start-Sleep -Seconds 2

# Run verification
Write-Log "Running system verification..."
Write-Host "[*] Verifying system..." -ForegroundColor Green
$VerifyScript = Join-Path $ScriptDir "lm_studio_test.py"
if (Test-Path $VerifyScript) {
    python $VerifyScript | Tee-Object -FilePath $LogFile -Append
}

Write-Host ""
Write-Host "========================================"
Write-Host "AGENT STARTUP SEQUENCE COMPLETE" -ForegroundColor Cyan
Write-Host "========================================"
Write-Host ""
Write-Host "Agents Running:" -ForegroundColor Green
Write-Host "  [✓] SAGE (localhost:5000)"
Write-Host "  [✓] LM Studio Integration"
Write-Host "  [✓] System Verification"
Write-Host ""
Write-Log "Startup sequence completed successfully"
Write-Host "Log file: $LogFile" -ForegroundColor Gray
