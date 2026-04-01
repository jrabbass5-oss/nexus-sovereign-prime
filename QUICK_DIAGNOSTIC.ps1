Write-Host "NEXUS DIAGNOSTIC" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1] PROCESSES:" -ForegroundColor Yellow
Get-Process -Name python, llama-server -ErrorAction SilentlyContinue | Format-Table Name, Id, StartTime -AutoSize

Write-Host "[2] PORTS:" -ForegroundColor Yellow
Get-NetTCPConnection -LocalPort 4321, 7777, 8765 -State Listen -ErrorAction SilentlyContinue | Format-Table LocalPort, State, OwningProcess -AutoSize

Write-Host "[3] BACKEND TEST:" -ForegroundColor Yellow
try {
    Invoke-WebRequest -Uri "http://localhost:7777/api/multi-status" -Method GET -TimeoutSec 2 -UseBasicParsing | Select-Object StatusCode, Content
}
catch {
    Write-Host "ERROR: $_" -ForegroundColor Red
}

Write-Host "[4] FILES:" -ForegroundColor Yellow
Test-Path "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\llama-server.exe"
Test-Path "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\run_nexus_chat.py"
