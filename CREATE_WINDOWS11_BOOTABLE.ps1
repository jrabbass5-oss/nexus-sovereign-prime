# ============================================================================
# WINDOWS 11 BOOTABLE USB CREATOR
# Created: February 2, 2026
# Purpose: Download and run Microsoft Media Creation Tool to create bootable drive
# ============================================================================

# Require Administrator
if (-NOT ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Warning "This script requires Administrator privileges!"
    Write-Host "Right-click this script and select 'Run as Administrator'"
    pause
    exit
}

# Configuration
$DownloadUrl = "https://go.microsoft.com/fwlink/?linkid=2156295"
$ToolPath = "$env:TEMP\MediaCreationToolW11.exe"
$TargetDrive = "D:"

# Display warning
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "  WINDOWS 11 BOOTABLE USB CREATOR" -ForegroundColor Yellow
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "WARNING: This will ERASE everything on drive $TargetDrive" -ForegroundColor Red
Write-Host ""

# Check if D: exists
if (-not (Test-Path $TargetDrive)) {
    Write-Host "ERROR: Drive $TargetDrive not found!" -ForegroundColor Red
    Write-Host "Please plug in your USB drive and try again."
    pause
    exit
}

# Show D: drive info
Write-Host "Target Drive Information:" -ForegroundColor Green
Get-Volume -DriveLetter D | Format-Table -AutoSize

$continue = Read-Host "`nDo you want to continue? All data on $TargetDrive will be DELETED! (yes/no)"
if ($continue -ne "yes") {
    Write-Host "Operation cancelled by user." -ForegroundColor Yellow
    exit
}

# Step 1: Download Media Creation Tool
Write-Host "`n[Step 1/2] Downloading Windows 11 Media Creation Tool..." -ForegroundColor Cyan
Write-Host "URL: $DownloadUrl"
Write-Host "Saving to: $ToolPath"
Write-Host ""

try {
    # Download with progress
    $ProgressPreference = 'Continue'
    Invoke-WebRequest -Uri $DownloadUrl -OutFile $ToolPath -UseBasicParsing
    Write-Host "✓ Download complete!" -ForegroundColor Green
} catch {
    Write-Host "✗ Download failed: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "MANUAL FALLBACK:" -ForegroundColor Yellow
    Write-Host "1. Open browser and go to: https://www.microsoft.com/software-download/windows11"
    Write-Host "2. Download 'Media Creation Tool'"
    Write-Host "3. Run it manually and select drive D:"
    pause
    exit
}

# Step 2: Launch Media Creation Tool
Write-Host "`n[Step 2/2] Launching Media Creation Tool..." -ForegroundColor Cyan
Write-Host ""
Write-Host "IMPORTANT INSTRUCTIONS:" -ForegroundColor Yellow
Write-Host "1. Accept the license terms" -ForegroundColor White
Write-Host "2. Select: 'Create installation media (USB flash drive, DVD, or ISO)'" -ForegroundColor White
Write-Host "3. Click Next (keep default language/edition settings)" -ForegroundColor White
Write-Host "4. Select: 'USB flash drive'" -ForegroundColor White
Write-Host "5. Choose your D: drive from the list" -ForegroundColor White
Write-Host "6. Wait for download and creation (30-60 minutes)" -ForegroundColor White
Write-Host ""

$launch = Read-Host "Ready to launch Media Creation Tool? (yes/no)"
if ($launch -ne "yes") {
    Write-Host "Tool downloaded to: $ToolPath" -ForegroundColor Green
    Write-Host "You can run it manually later."
    exit
}

# Launch the tool
try {
    Write-Host "Launching Media Creation Tool..." -ForegroundColor Cyan
    Start-Process -FilePath $ToolPath -Wait
    
    Write-Host "`n============================================================================" -ForegroundColor Green
    Write-Host "  Process Complete!" -ForegroundColor Green
    Write-Host "============================================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "If the tool completed successfully, your D: drive is now bootable!" -ForegroundColor Green
    Write-Host ""
    Write-Host "NEXT STEPS TO INSTALL WINDOWS 11:" -ForegroundColor Yellow
    Write-Host "1. Safely eject the USB drive" -ForegroundColor White
    Write-Host "2. Plug it into your new system" -ForegroundColor White
    Write-Host "3. Power on and press the boot menu key:" -ForegroundColor White
    Write-Host "   - Dell: F12" -ForegroundColor Gray
    Write-Host "   - HP: F9 or Esc" -ForegroundColor Gray
    Write-Host "   - Lenovo: F12" -ForegroundColor Gray
    Write-Host "   - ASUS: F8 or Esc" -ForegroundColor Gray
    Write-Host "   - MSI: F11" -ForegroundColor Gray
    Write-Host "4. Select the USB drive from boot menu" -ForegroundColor White
    Write-Host "5. Follow Windows 11 installation wizard" -ForegroundColor White
    Write-Host ""
    
} catch {
    Write-Host "✗ Failed to launch tool: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please run the tool manually from: $ToolPath" -ForegroundColor Yellow
}

pause
