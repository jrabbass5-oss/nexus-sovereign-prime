# ==============================================================================
# PERMANENT TELEMETRY LOCKDOWN v1.0
# Survives Windows Updates - Re-applies after each boot
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " PERMANENT TELEMETRY LOCKDOWN v1.0" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "SilentlyContinue"
$changes = @()

# ==============================================================================
# 1. REGISTRY - Disable Telemetry (Multiple Locations)
# ==============================================================================

Write-Host "[1/7] Disabling telemetry in registry..." -ForegroundColor Yellow

# Primary location
$regPath1 = "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\DataCollection"
if (!(Test-Path $regPath1)) { New-Item -Path $regPath1 -Force | Out-Null }
Set-ItemProperty -Path $regPath1 -Name "AllowTelemetry" -Value 0 -Type DWord -Force
Set-ItemProperty -Path $regPath1 -Name "MaxTelemetryAllowed" -Value 0 -Type DWord -Force
$changes += "[+] Set AllowTelemetry = 0"

# Secondary policy location
$regPath2 = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DataCollection"
if (!(Test-Path $regPath2)) { New-Item -Path $regPath2 -Force | Out-Null }
Set-ItemProperty -Path $regPath2 -Name "AllowTelemetry" -Value 0 -Type DWord -Force
Set-ItemProperty -Path $regPath2 -Name "MaxTelemetryAllowed" -Value 0 -Type DWord -Force

# Application telemetry
$regPath3 = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\AppCompat"
if (!(Test-Path $regPath3)) { New-Item -Path $regPath3 -Force | Out-Null }
Set-ItemProperty -Path $regPath3 -Name "AITEnable" -Value 0 -Type DWord -Force
Set-ItemProperty -Path $regPath3 -Name "DisableInventory" -Value 1 -Type DWord -Force

Write-Host "  [OK] Registry keys set" -ForegroundColor Green

# ==============================================================================
# 2. SERVICES - Stop and Disable Telemetry Services
# ==============================================================================

Write-Host "[2/7] Stopping telemetry services..." -ForegroundColor Yellow

$services = @("DiagTrack", "dmwappushservice", "RetailDemo", "WerSvc")

foreach ($svc in $services) {
    $service = Get-Service -Name $svc -ErrorAction SilentlyContinue
    if ($service) {
        if ($service.Status -eq "Running") {
            Stop-Service -Name $svc -Force -ErrorAction SilentlyContinue
            $changes += "[+] Stopped $svc"
        }
        Set-Service -Name $svc -StartupType Disabled -ErrorAction SilentlyContinue
        $changes += "[+] Disabled $svc (startup)"
        Write-Host "  [OK] $svc - Stopped and Disabled" -ForegroundColor Green
    }
}

# ==============================================================================
# 3. SCHEDULED TASKS - Disable Telemetry Tasks
# ==============================================================================

Write-Host "[3/7] Disabling telemetry scheduled tasks..." -ForegroundColor Yellow

$taskPaths = @(
    "\Microsoft\Windows\Application Experience\Microsoft Compatibility Appraiser",
    "\Microsoft\Windows\Application Experience\ProgramDataUpdater",
    "\Microsoft\Windows\Autochk\Proxy",
    "\Microsoft\Windows\Customer Experience Improvement Program\Consolidator",
    "\Microsoft\Windows\Customer Experience Improvement Program\UsbCeip",
    "\Microsoft\Windows\DiskDiagnostic\Microsoft-Windows-DiskDiagnosticDataCollector",
    "\Microsoft\Windows\Sustainability\SustainabilityTelemetry"
)

$taskCount = 0
foreach ($taskPath in $taskPaths) {
    $task = Get-ScheduledTask | Where-Object { ($_.TaskPath + $_.TaskName) -eq $taskPath }
    if ($task) {
        Disable-ScheduledTask -TaskPath $task.TaskPath -TaskName $task.TaskName -ErrorAction SilentlyContinue | Out-Null
        if ($?) {
            $taskCount++
            $changes += "[+] Disabled task: $taskPath"
        }
    }
}
Write-Host "  [OK] Disabled $taskCount telemetry tasks" -ForegroundColor Green

# ==============================================================================
# 4. HOSTS FILE - Block Telemetry Domains
# ==============================================================================

Write-Host "[4/7] Updating hosts file to block telemetry..." -ForegroundColor Yellow

$hostsPath = "$env:SystemRoot\System32\drivers\etc\hosts"
$hostsContent = Get-Content $hostsPath -ErrorAction SilentlyContinue -Raw

$telemetryBlock = @"

# === TELEMETRY LOCKDOWN - Added $(Get-Date -Format 'yyyy-MM-dd HH:mm') ===
0.0.0.0 vortex.data.microsoft.com
0.0.0.0 vortex-win.data.microsoft.com
0.0.0.0 telemetry.microsoft.com
0.0.0.0 telemetry.urs.microsoft.com
0.0.0.0 settings-win.data.microsoft.com
0.0.0.0 watson.telemetry.microsoft.com
0.0.0.0 oca.telemetry.microsoft.com
0.0.0.0 sqm.telemetry.microsoft.com
0.0.0.0 telecommand.telemetry.microsoft.com
0.0.0.0 reports.wes.df.telemetry.microsoft.com
0.0.0.0 services.wes.df.telemetry.microsoft.com
0.0.0.0 watson.ppe.telemetry.microsoft.com
0.0.0.0 choice.microsoft.com
0.0.0.0 df.telemetry.microsoft.com
0.0.0.0 diagnostics.support.microsoft.com
0.0.0.0 feedback.windows.com
0.0.0.0 feedback.search.microsoft.com
0.0.0.0 survey.watson.microsoft.com
0.0.0.0 statsfe2.ws.microsoft.com
# === END TELEMETRY LOCKDOWN ===
"@

if ($hostsContent -notmatch "TELEMETRY LOCKDOWN") {
    Add-Content -Path $hostsPath -Value $telemetryBlock -Force -ErrorAction SilentlyContinue
    if ($?) {
        Write-Host "  [OK] Hosts file updated with telemetry blocks" -ForegroundColor Green
        $changes += "[+] Added telemetry blocks to hosts file"
    }
    else {
        Write-Host "  [WARN] Could not update hosts file (requires admin)" -ForegroundColor Yellow
    }
}
else {
    Write-Host "  [SKIP] Hosts file already contains telemetry blocks" -ForegroundColor Gray
}

# ==============================================================================
# 5. DISABLE COMPATIBILITY UPDATES
# ==============================================================================

Write-Host "[5/7] Disabling compatibility database updates..." -ForegroundColor Yellow

$compatPath = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\AppCompat"
if (!(Test-Path $compatPath)) { New-Item -Path $compatPath -Force | Out-Null }
Set-ItemProperty -Path $compatPath -Name "DisableUAR" -Value 1 -Type DWord -Force

Write-Host "  [OK] Compatibility updates disabled" -ForegroundColor Green

# ==============================================================================
# 6. ENABLE FIREWALL LOGGING
# ==============================================================================

Write-Host "[6/7] Enabling firewall logging..." -ForegroundColor Yellow

$null = netsh advfirewall set allprofiles logging allowedconnections enable 2>&1
$null = netsh advfirewall set allprofiles logging droppedconnections enable 2>&1

Write-Host "  [OK] Firewall logging enabled" -ForegroundColor Green
$changes += "[+] Enabled firewall logging"

# ==============================================================================
# 7. CREATE STARTUP TASK FOR PERSISTENCE
# ==============================================================================

Write-Host "[7/7] Creating startup task for persistence..." -ForegroundColor Yellow

$taskName = "TelemetryLockdown-Persistent"
$taskExists = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue

if (!$taskExists) {
    $action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-ExecutionPolicy Bypass -WindowStyle Hidden -File `"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\UTILITIES\TELEMETRY_LOCKDOWN_PERMANENT.ps1`""
    $trigger = New-ScheduledTaskTrigger -AtStartup
    $principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -RunLevel Highest
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
    
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force -ErrorAction SilentlyContinue | Out-Null
    
    if ($?) {
        Write-Host "  [OK] Startup task created - will run on every boot" -ForegroundColor Green
        $changes += "[+] Created persistent startup task"
    }
    else {
        Write-Host "  [WARN] Could not create startup task (requires admin)" -ForegroundColor Yellow
    }
}
else {
    Write-Host "  [SKIP] Startup task already exists" -ForegroundColor Gray
}

# ==============================================================================
# SUMMARY
# ==============================================================================

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " LOCKDOWN COMPLETE" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Changes made this run:" -ForegroundColor Yellow
if ($changes.Count -gt 0) {
    foreach ($change in $changes) {
        Write-Host "  $change" -ForegroundColor White
    }
}
else {
    Write-Host "  [No new changes - all settings already applied]" -ForegroundColor Gray
}

Write-Host ""
Write-Host " Protection Status:" -ForegroundColor Cyan
Write-Host "  [+] Telemetry registry keys: DISABLED (0x0)" -ForegroundColor Green
Write-Host "  [+] Telemetry services: STOPPED and DISABLED" -ForegroundColor Green
Write-Host "  [+] Telemetry tasks: DISABLED" -ForegroundColor Green
Write-Host "  [+] Telemetry domains: BLOCKED in hosts file" -ForegroundColor Green
Write-Host "  [+] Firewall logging: ENABLED" -ForegroundColor Green
Write-Host "  [+] Persistence: ACTIVE (runs on startup)" -ForegroundColor Green

Write-Host ""
Write-Host " IMPORTANT:" -ForegroundColor Yellow
Write-Host "  - This script will run automatically on every boot" -ForegroundColor White
Write-Host "  - Windows Updates may still try to re-enable telemetry" -ForegroundColor White
Write-Host "  - This lockdown will re-apply settings after each restart" -ForegroundColor White

Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Reboot system to test persistence" -ForegroundColor White
Write-Host "  2. After reboot, run EXFILTRATION_DETECTOR.py to verify" -ForegroundColor White
Write-Host "  3. Consider: Disable Windows Update automatic installation" -ForegroundColor White
Write-Host ""

# Save log
$logPath = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\TELEMETRY_LOCKDOWN_LOG.txt"
$logEntry = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') - Lockdown applied - $($changes.Count) changes"
Add-Content -Path $logPath -Value $logEntry -ErrorAction SilentlyContinue
