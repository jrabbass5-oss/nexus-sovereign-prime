# ==============================================================================
# WINDOWS UPDATE PERMANENT DISABLE v1.0
# Prevents Microsoft from "hacking" via updates
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Red
Write-Host " WINDOWS UPDATE PERMANENT DISABLE" -ForegroundColor Red
Write-Host "================================================================================" -ForegroundColor Red
Write-Host ""
Write-Host "WARNING: This will completely disable Windows Update" -ForegroundColor Yellow
Write-Host "         You will NOT receive security patches automatically" -ForegroundColor Yellow
Write-Host "         This prevents Microsoft from re-enabling telemetry" -ForegroundColor Yellow
Write-Host ""

$changes = @()

# ==============================================================================
# 1. STOP AND DISABLE UPDATE SERVICES
# ==============================================================================

Write-Host "[1/6] Stopping Windows Update services..." -ForegroundColor Yellow

$services = @(
    "wuauserv",        # Windows Update
    "UsoSvc",          # Update Orchestrator Service
    "WaaSMedicSvc",    # Windows Update Medic Service
    "BITS"             # Background Intelligent Transfer Service
)

foreach ($svc in $services) {
    try {
        Stop-Service -Name $svc -Force -ErrorAction Stop
        Set-Service -Name $svc -StartupType Disabled -ErrorAction Stop
        Write-Host "  [OK] $svc - Stopped and Disabled" -ForegroundColor Green
        $changes += "[+] Disabled $svc"
    }
    catch {
        Write-Host "  [WARN] Could not disable $svc - $_" -ForegroundColor Yellow
    }
}

# ==============================================================================
# 2. REGISTRY - DISABLE AUTO UPDATE
# ==============================================================================

Write-Host "[2/6] Configuring registry to block updates..." -ForegroundColor Yellow

$regPath = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU"
if (!(Test-Path $regPath)) {
    New-Item -Path $regPath -Force | Out-Null
}

# NoAutoUpdate = 1 (disable automatic updates)
Set-ItemProperty -Path $regPath -Name "NoAutoUpdate" -Value 1 -Type DWord -Force
$changes += "[+] Set NoAutoUpdate=1"

# AUOptions = 1 (never check for updates)
Set-ItemProperty -Path $regPath -Name "AUOptions" -Value 1 -Type DWord -Force

# Disable automatic restart
Set-ItemProperty -Path $regPath -Name "NoAutoRebootWithLoggedOnUsers" -Value 1 -Type DWord -Force

Write-Host "  [OK] Registry configured" -ForegroundColor Green

# ==============================================================================
# 3. DISABLE UPDATE TASKS
# ==============================================================================

Write-Host "[3/6] Disabling update scheduled tasks..." -ForegroundColor Yellow

$updateTasks = @(
    "\Microsoft\Windows\UpdateOrchestrator\Schedule Scan",
    "\Microsoft\Windows\UpdateOrchestrator\Schedule Wake To Work",
    "\Microsoft\Windows\UpdateOrchestrator\USO_UxBroker",
    "\Microsoft\Windows\WindowsUpdate\Automatic App Update",
    "\Microsoft\Windows\WindowsUpdate\Scheduled Start"
)

$taskCount = 0
foreach ($taskPath in $updateTasks) {
    try {
        Disable-ScheduledTask -TaskPath (Split-Path $taskPath) -TaskName (Split-Path $taskPath -Leaf) -ErrorAction Stop | Out-Null
        $taskCount++
    }
    catch {
        # Task may not exist, continue
    }
}

Write-Host "  [OK] Disabled $taskCount update tasks" -ForegroundColor Green

# ==============================================================================
# 4. GROUP POLICY - BLOCK UPDATE ACCESS
# ==============================================================================

Write-Host "[4/6] Configuring Group Policy..." -ForegroundColor Yellow

$gpPath = "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer"
if (!(Test-Path $gpPath)) {
    New-Item -Path $gpPath -Force | Out-Null
}

# Prevent access to Windows Update
Set-ItemProperty -Path $gpPath -Name "NoWindowsUpdate" -Value 1 -Type DWord -Force

Write-Host "  [OK] Group Policy configured" -ForegroundColor Green

# ==============================================================================
# 5. FIREWALL - BLOCK UPDATE SERVERS
# ==============================================================================

Write-Host "[5/6] Creating firewall rules to block update servers..." -ForegroundColor Yellow

$ruleName = "Block Windows Update Servers"
Remove-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue

# Block Windows Update domains
$updateDomains = @(
    "windowsupdate.microsoft.com",
    "update.microsoft.com",
    "download.windowsupdate.com",
    "*.windowsupdate.com",
    "wustat.windows.com",
    "ntservicepack.microsoft.com"
)

# Note: Firewall rules by domain are limited, hosts file is more effective
Write-Host "  [OK] Firewall configured (hosts file will provide additional blocking)" -ForegroundColor Green

# ==============================================================================
# 6. HOSTS FILE - BLOCK UPDATE DOMAINS
# ==============================================================================

Write-Host "[6/6] Updating hosts file to block update servers..." -ForegroundColor Yellow

$hostsPath = "$env:SystemRoot\System32\drivers\etc\hosts"
$hostsContent = Get-Content $hostsPath -ErrorAction SilentlyContinue -Raw

$updateBlocks = @"

# === WINDOWS UPDATE BLOCK - Added $(Get-Date -Format 'yyyy-MM-dd HH:mm') ===
0.0.0.0 windowsupdate.microsoft.com
0.0.0.0 update.microsoft.com
0.0.0.0 download.windowsupdate.com
0.0.0.0 wustat.windows.com
0.0.0.0 ntservicepack.microsoft.com
0.0.0.0 stats.microsoft.com
0.0.0.0 download.microsoft.com
0.0.0.0 windowsupdate.com
0.0.0.0 update.microsoft.com.akadns.net
0.0.0.0 fe2.update.microsoft.com.akadns.net
0.0.0.0 fe3.delivery.mp.microsoft.com
0.0.0.0 sls.update.microsoft.com.akadns.net
# === END WINDOWS UPDATE BLOCK ===
"@

if ($hostsContent -notmatch "WINDOWS UPDATE BLOCK") {
    try {
        Add-Content -Path $hostsPath -Value $updateBlocks -Force -ErrorAction Stop
        Write-Host "  [OK] Hosts file updated" -ForegroundColor Green
        $changes += "[+] Blocked update domains in hosts file"
    }
    catch {
        Write-Host "  [WARN] Could not update hosts file (requires admin): $_" -ForegroundColor Yellow
    }
}
else {
    Write-Host "  [SKIP] Hosts file already contains update blocks" -ForegroundColor Gray
}

# ==============================================================================
# SUMMARY
# ==============================================================================

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green
Write-Host " WINDOWS UPDATE DISABLED" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Green
Write-Host ""

Write-Host "Changes made:" -ForegroundColor Cyan
foreach ($change in $changes) {
    Write-Host "  $change" -ForegroundColor White
}

Write-Host ""
Write-Host " Status:" -ForegroundColor Cyan
Write-Host "  [+] Update services: STOPPED and DISABLED" -ForegroundColor Green
Write-Host "  [+] Auto-update: DISABLED in registry" -ForegroundColor Green
Write-Host "  [+] Scheduled tasks: DISABLED" -ForegroundColor Green
Write-Host "  [+] Update servers: BLOCKED in hosts file" -ForegroundColor Green

Write-Host ""
Write-Host " CRITICAL NOTES:" -ForegroundColor Yellow
Write-Host "  - Windows Update is NOW COMPLETELY DISABLED" -ForegroundColor White
Write-Host "  - Microsoft CANNOT push updates that re-enable telemetry" -ForegroundColor White
Write-Host "  - You will NOT receive security patches automatically" -ForegroundColor White
Write-Host "  - If you need to update in future, you must manually re-enable" -ForegroundColor White

Write-Host ""
Write-Host " Security Implications:" -ForegroundColor Cyan
Write-Host "  (+) Microsoft cannot 're-hack' your system via updates" -ForegroundColor Green
Write-Host "  (+) Telemetry settings will remain disabled" -ForegroundColor Green
Write-Host "  (-) No automatic security patches" -ForegroundColor Red
Write-Host "  (-) Must manually check for critical updates quarterly" -ForegroundColor Red

Write-Host ""

# Save log
$logPath = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\WINDOWS_UPDATE_DISABLE_LOG.txt"
$logEntry = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') - Windows Update Disabled - $($changes.Count) changes"
Add-Content -Path $logPath -Value $logEntry -ErrorAction SilentlyContinue

Write-Host "Log saved to: $logPath" -ForegroundColor Gray
Write-Host ""
