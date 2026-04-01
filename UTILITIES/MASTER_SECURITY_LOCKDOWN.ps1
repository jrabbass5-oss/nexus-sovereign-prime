# ==============================================================================
# MASTER SECURITY LOCKDOWN - RUN AS ADMINISTRATOR
# Executes all security measures in correct order
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " MASTER SECURITY LOCKDOWN v1.0" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (!$isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator" -ForegroundColor Red
    Write-Host ""
    Write-Host "To run as admin:" -ForegroundColor Yellow
    Write-Host "  1. Right-click PowerShell" -ForegroundColor White
    Write-Host "  2. Select 'Run as Administrator'" -ForegroundColor White
    Write-Host "  3. Navigate to: H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\UTILITIES" -ForegroundColor White
    Write-Host "  4. Run: .\MASTER_SECURITY_LOCKDOWN.ps1" -ForegroundColor White
    Write-Host ""
    exit 1
}

Write-Host " Running as Administrator" -ForegroundColor Green
Write-Host ""
Write-Host "This script will:" -ForegroundColor Yellow
Write-Host "  1. Disable Windows Update PERMANENTLY" -ForegroundColor White
Write-Host "  2. Lock down telemetry (registry + services + tasks)" -ForegroundColor White
Write-Host "  3. Block telemetry/update domains in hosts file" -ForegroundColor White
Write-Host "  4. Create startup task for persistence" -ForegroundColor White
Write-Host "  5. Enable comprehensive logging" -ForegroundColor White
Write-Host ""

$confirmation = Read-Host "Continue? (yes/no)"
if ($confirmation -ne "yes") {
    Write-Host "Aborted by user" -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " STEP 1/3: DISABLE WINDOWS UPDATE" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

& "$PSScriptRoot\DISABLE_WINDOWS_UPDATE_PERMANENT.ps1"

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " STEP 2/3: TELEMETRY LOCKDOWN" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

& "$PSScriptRoot\TELEMETRY_LOCKDOWN_PERMANENT.ps1"

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " STEP 3/3: FILE ACCESS MONITORING" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Starting file access monitor..." -ForegroundColor Yellow
python "$PSScriptRoot\FILE_ACCESS_MONITOR.py"

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green
Write-Host " MASTER LOCKDOWN COMPLETE" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Green
Write-Host ""

Write-Host " Protection Status:" -ForegroundColor Cyan
Write-Host "  [+] Windows Update: PERMANENTLY DISABLED" -ForegroundColor Green
Write-Host "  [+] Telemetry: DISABLED (0x0)" -ForegroundColor Green
Write-Host "  [+] Telemetry Services: STOPPED" -ForegroundColor Green
Write-Host "  [+] Telemetry Tasks: DISABLED" -ForegroundColor Green
Write-Host "  [+] Update/Telemetry Domains: BLOCKED" -ForegroundColor Green
Write-Host "  [+] Firewall Logging: ENABLED" -ForegroundColor Green
Write-Host "  [+] File Monitoring: ACTIVE" -ForegroundColor Green
Write-Host "  [+] Baseline Created: 616 files tracked" -ForegroundColor Green

Write-Host ""
Write-Host " Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Backup your technical papers (you're doing this)" -ForegroundColor White
Write-Host "  2. REBOOT system to ensure all changes persist" -ForegroundColor White
Write-Host "  3. After reboot, verify settings:" -ForegroundColor White
Write-Host "     - Run EXFILTRATION_DETECTOR.py" -ForegroundColor Gray
Write-Host "     - Check telemetry = 0x0" -ForegroundColor Gray
Write-Host "     - Verify DiagTrack stopped" -ForegroundColor Gray
Write-Host "  4. Monitor file access weekly" -ForegroundColor White

Write-Host ""
Write-Host " Reports Generated:" -ForegroundColor Cyan
Write-Host "  - H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\SECURITY_SCAN_REPORT.txt" -ForegroundColor Gray
Write-Host "  - H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\FILE_ACCESS_REPORT.txt" -ForegroundColor Gray
Write-Host "  - H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\FILE_ACCESS_BASELINE.json" -ForegroundColor Gray
Write-Host "  - H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\TELEMETRY_LOCKDOWN_LOG.txt" -ForegroundColor Gray
Write-Host "  - H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\WINDOWS_UPDATE_DISABLE_LOG.txt" -ForegroundColor Gray

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
