# NEXUS CURRENT STATE DIAGNOSTIC
# Run this to tell AI exactly what's running

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "   NEXUS SOVEREIGN - CURRENT STATE DIAGNOSTIC" -ForegroundColor Cyan
Write-Host "   Time: $(Get-Date)" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host ""

# 1. CHECK PROCESSES
Write-Host "[1] CHECKING RUNNING PROCESSES:" -ForegroundColor Yellow
Write-Host ""

$pythonProcs = Get-Process -Name python -ErrorAction SilentlyContinue
$llamaProcs = Get-Process -Name llama-server -ErrorAction SilentlyContinue

if ($pythonProcs) {
    Write-Host "  Python Processes:" -ForegroundColor Green
    foreach ($proc in $pythonProcs) {
        Write-Host "    PID: $($proc.Id) | Started: $($proc.StartTime)" -ForegroundColor White
    }
}
else {
    Write-Host "  ❌ NO PYTHON PROCESSES RUNNING" -ForegroundColor Red
}

Write-Host ""

if ($llamaProcs) {
    Write-Host "  Llama-Server Processes:" -ForegroundColor Green
    foreach ($proc in $llamaProcs) {
        Write-Host "    PID: $($proc.Id) | Started: $($proc.StartTime)" -ForegroundColor White
    }
}
else {
    Write-Host "  ❌ NO LLAMA-SERVER PROCESSES RUNNING" -ForegroundColor Red
}

Write-Host ""
Write-Host "[2] CHECKING NETWORK PORTS:" -ForegroundColor Yellow
Write-Host ""

$ports = @(4321, 7777, 8765)

foreach ($port in $ports) {
    $connection = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($connection) {
        $proc = Get-Process -Id $connection.OwningProcess -ErrorAction SilentlyContinue
        Write-Host "  ✓ Port $port : LISTENING (Process: $($proc.Name), PID: $($connection.OwningProcess))" -ForegroundColor Green
    }
    else {
        Write-Host "  ❌ Port $port : NOT LISTENING" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "[3] TESTING BACKEND CONNECTIVITY:" -ForegroundColor Yellow
Write-Host ""

# Test if Flask backend is responding
try {
    $response = Invoke-WebRequest -Uri "http://localhost:7777/api/multi-status" -Method GET -TimeoutSec 2 -ErrorAction Stop
    Write-Host "  ✓ Backend Status Endpoint: RESPONDING" -ForegroundColor Green
    Write-Host "    Response: $($response.Content)" -ForegroundColor White
}
catch {
    Write-Host "  ❌ Backend Status Endpoint: NOT RESPONDING" -ForegroundColor Red
    Write-Host "    Error: $($_.Exception.Message)" -ForegroundColor Gray
}

Write-Host ""

# Test if Brain is responding
try {
    $brainTest = @{
        model      = "phi-3-mini-4k-instruct-q4.gguf"
        messages   = @(
            @{
                role    = "user"
                content = "ping"
            }
        )
        max_tokens = 1
    } | ConvertTo-Json

    $response = Invoke-WebRequest -Uri "http://127.0.0.1:4321/v1/chat/completions" -Method POST -Body $brainTest -ContentType "application/json" -TimeoutSec 5 -ErrorAction Stop
    Write-Host "  ✓ Brain (Port 4321): RESPONDING" -ForegroundColor Green
}
catch {
    Write-Host "  ❌ Brain (Port 4321): NOT RESPONDING" -ForegroundColor Red
    Write-Host "    Error: $($_.Exception.Message)" -ForegroundColor Gray
}

Write-Host ""
Write-Host "[4] FILE EXISTENCE CHECK:" -ForegroundColor Yellow
Write-Host ""

$requiredFiles = @(
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\llama-server.exe",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\phi-3-mini-4k-instruct-q4.gguf",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\run_nexus_chat.py",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\nexus_web_client.html"
)

foreach ($file in $requiredFiles) {
    if (Test-Path $file) {
        $size = (Get-Item $file).Length
        Write-Host "  ✓ $(Split-Path $file -Leaf) : EXISTS ($([math]::Round($size/1MB, 2)) MB)" -ForegroundColor Green
    }
    else {
        Write-Host "  ❌ $(Split-Path $file -Leaf) : MISSING" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "   DIAGNOSTIC COMPLETE" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "COPY THE ABOVE OUTPUT AND SEND TO AI" -ForegroundColor Yellow
Write-Host ""
