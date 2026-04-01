# ============================================================================
# NEXUS DIAGNOSTIC TOOL - Find EXACTLY What's Broken
# Run this EVERY TIME before starting Nexus to identify issues
# ============================================================================

Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "  NEXUS SYSTEM DIAGNOSTIC REPORT" -ForegroundColor Yellow
Write-Host "  Date: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""

$issues = @()
$warnings = @()

# ============================================================================
# TEST 1: Critical Files Exist
# ============================================================================
Write-Host "[TEST 1] Checking Critical Files..." -ForegroundColor Cyan

$criticalFiles = @(
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\run_nexus_chat.py",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\nexus_web_client.html",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\NEXUS_SOVEREIGN.py",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\llama-server.exe",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\phi-3-mini-4k-instruct-q4.gguf"
)

foreach ($file in $criticalFiles) {
    if (Test-Path $file) {
        Write-Host "  ✓ $(Split-Path $file -Leaf)" -ForegroundColor Green
    }
    else {
        Write-Host "  ✗ MISSING: $(Split-Path $file -Leaf)" -ForegroundColor Red
        $issues += "Missing file: $file"
    }
}
Write-Host ""

# ============================================================================
# TEST 2: Check for Path Conflicts (Old NEXUS folder)
# ============================================================================
Write-Host "[TEST 2] Checking for Path Conflicts..." -ForegroundColor Cyan

$runNexusContent = Get-Content "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\run_nexus_chat.py" -Raw

if ($runNexusContent -match 'H:\\Rabbass_Bridge\\NEXUS\\') {
    Write-Host "  ✗ FOUND OLD PATHS in run_nexus_chat.py!" -ForegroundColor Red
    $issues += "run_nexus_chat.py contains references to old NEXUS folder"
    
    # Show the problematic lines
    $runNexusContent -split "`n" | Select-String "H:\\Rabbass_Bridge\\NEXUS\\" | ForEach-Object {
        Write-Host "    Line: $_" -ForegroundColor Yellow
    }
}
else {
    Write-Host "  ✓ No old path references in run_nexus_chat.py" -ForegroundColor Green
}
Write-Host ""

# ============================================================================
# TEST 3: Check Running Processes
# ============================================================================
Write-Host "[TEST 3] Checking Running Processes..." -ForegroundColor Cyan

$pythonProcs = Get-Process | Where-Object { $_.Name -like "*python*" }
$llamaProcs = Get-Process | Where-Object { $_.Name -like "*llama*" }

if ($pythonProcs) {
    Write-Host "  ⚠ Python processes running:" -ForegroundColor Yellow
    $pythonProcs | ForEach-Object {
        Write-Host "    PID $($_.Id): Started $(('{ 0:HH:mm:ss}' -f $_.StartTime))" -ForegroundColor Gray
    }
    $warnings += "Python already running - may need to restart"
}
else {
    Write-Host "  ✓ No Python processes detected" -ForegroundColor Green
}

if ($llamaProcs) {
    Write-Host "  ⚠ Llama-server processes running:" -ForegroundColor Yellow
    $llamaProcs | ForEach-Object {
        Write-Host "    PID $($_.Id): Started $($_.StartTime.ToString('HH:mm:ss'))" -ForegroundColor Gray
    }
    $warnings += "Llama-server already running - may cause port conflicts"
}
else {
    Write-Host "  ✓ No llama-server processes detected" -ForegroundColor Green
}
Write-Host ""

# ============================================================================
# TEST 4: Check Port Availability
# ============================================================================
Write-Host "[TEST 4] Checking Required Ports..." -ForegroundColor Cyan

$requiredPorts = @{
    "4321" = "Neural Core (llama-server)"
    "7777" = "Web Interface (run_nexus_chat)"
    "8765" = "Federation Relay"
    "7778" = "Aether Core (if used)"
}

foreach ($port in $requiredPorts.Keys) {
    $connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    if ($connection) {
        $proc = Get-Process -Id $connection.OwningProcess -ErrorAction SilentlyContinue
        Write-Host "  ✗ Port $port OCCUPIED by $($proc.Name) (PID: $($proc.Id))" -ForegroundColor Red
        $issues += "Port $port ($($requiredPorts[$port])) is already in use"
    }
    else {
        Write-Host "  ✓ Port $port available ($($requiredPorts[$port]))" -ForegroundColor Green
    }
}
Write-Host ""

# ============================================================================
# TEST 5: Verify File Paths in Python Files
# ============================================================================
Write-Host "[TEST 5] Verifying File Integrity..." -ForegroundColor Cyan

# Check GUI_PATH in run_nexus_chat.py
$guiPathMatch = $runNexusContent | Select-String -Pattern 'GUI_PATH\s*=\s*r?"([^"]+)"'
if ($guiPathMatch) {
    $guiPath = $guiPathMatch.Matches[0].Groups[1].Value
    Write-Host "  GUI_PATH set to: $guiPath" -ForegroundColor Gray
    
    if (Test-Path $guiPath) {
        Write-Host "  ✓ GUI file exists at configured path" -ForegroundColor Green
    }
    else {
        Write-Host "  ✗ GUI file NOT FOUND at: $guiPath" -ForegroundColor Red
        $issues += "GUI_PATH points to non-existent file: $guiPath"
    }
}
Write-Host ""

# ============================================================================
# TEST 6: Check Python Cache (May cause old code to run)
# ============================================================================
Write-Host "[TEST 6] Checking for Stale Python Cache..." -ForegroundColor Cyan

$pycacheDir = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\__pycache__"
if (Test-Path $pycacheDir) {
    $cacheFiles = Get-ChildItem $pycacheDir -Filter "*.pyc"
    if ($cacheFiles.Count -gt 0) {
        Write-Host "  ⚠ Found $($cacheFiles.Count) cached .pyc files" -ForegroundColor Yellow
        Write-Host "    These may contain old code!" -ForegroundColor Yellow
        $warnings += "Python cache exists - consider clearing: Remove-Item -Recurse $pycacheDir"
    }
    else {
        Write-Host "  ✓ Cache directory empty" -ForegroundColor Green
    }
}
else {
    Write-Host "  ✓ No cache directory" -ForegroundColor Green
}
Write-Host ""

# ============================================================================
# FINAL REPORT
# ============================================================================
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "  DIAGNOSTIC SUMMARY" -ForegroundColor Yellow
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""

if ($issues.Count -eq 0) {
    Write-Host "✓ NO CRITICAL ISSUES FOUND" -ForegroundColor Green -BackgroundColor DarkGreen
    Write-Host ""
    Write-Host "System appears ready to start." -ForegroundColor Green
}
else {
    Write-Host "✗ CRITICAL ISSUES DETECTED: $($issues.Count)" -ForegroundColor Red -BackgroundColor DarkRed
    Write-Host ""
    foreach ($issue in $issues) {
        Write-Host "  • $issue" -ForegroundColor Red
    }
}

Write-Host ""

if ($warnings.Count -gt 0) {
    Write-Host "⚠ WARNINGS: $($warnings.Count)" -ForegroundColor Yellow
    Write-Host ""
    foreach ($warning in $warnings) {
        Write-Host "  • $warning" -ForegroundColor Yellow
    }
    Write-Host ""
}

# ============================================================================
# RECOMMENDED ACTIONS
# ============================================================================
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "  RECOMMENDED ACTIONS" -ForegroundColor Yellow
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""

if ($issues -match "Port.*already in use") {
    Write-Host "→ Kill existing processes:" -ForegroundColor White
    Write-Host "  taskkill /F /IM python.exe" -ForegroundColor Gray
    Write-Host "  taskkill /F /IM llama-server.exe" -ForegroundColor Gray
    Write-Host ""
}

if ($warnings -match "Python cache") {
    Write-Host "→ Clear Python cache:" -ForegroundColor White
    Write-Host "  Remove-Item -Recurse -Force '$pycacheDir'" -ForegroundColor Gray
    Write-Host ""
}

if ($issues -match "old.*folder") {
    Write-Host "→ Fix hardcoded paths - edit these files manually:" -ForegroundColor White
    Write-Host "  - run_nexus_chat.py (change GUI_PATH)" -ForegroundColor Gray
    Write-Host "  - NEXUS_AETHER_CORE.py (change MEMORY_DIR)" -ForegroundColor Gray
    Write-Host ""
}

Write-Host "✓ RUN THIS SCRIPT DAILY before starting Nexus!" -ForegroundColor Green
Write-Host ""

Write-Host "============================================================================" -ForegroundColor Cyan
pause
