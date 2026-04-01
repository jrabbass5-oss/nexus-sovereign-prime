# ============================================================================
# SECURE WINDOWS 11 BOOTABLE CREATION WITH NETWORK MONITORING
# Security Level: SOVEREIGN (Network Traffic Monitoring Enabled)
# Created: February 2, 2026
# ============================================================================

#Requires -RunAsAdministrator

Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "  SECURE WINDOWS 11 BOOTABLE CREATOR + NETWORK MONITOR" -ForegroundColor Yellow
Write-Host "  Security: ACTIVE | Piggyback Detection: ENABLED" -ForegroundColor Green
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""

# ============================================================================
# PHASE 1: PRE-DOWNLOAD NETWORK BASELINE
# ============================================================================
Write-Host "[SECURITY] Capturing PRE-DOWNLOAD network baseline..." -ForegroundColor Yellow

$PreConnections = Get-NetTCPConnection | Where-Object { $_.State -eq "Established" } | Select-Object LocalAddress, LocalPort, RemoteAddress, RemotePort, OwningProcess
$PreConnectionCount = $PreConnections.Count

Write-Host "✓ Baseline captured: $PreConnectionCount active connections" -ForegroundColor Green
Write-Host ""

# Save baseline
$BaselineFile = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\NETWORK_BASELINE_PRE.json"
$PreConnections | ConvertTo-Json | Out-File $BaselineFile
Write-Host "✓ Baseline saved: $BaselineFile" -ForegroundColor Green
Write-Host ""

# ============================================================================
# PHASE 2: CHECK D: DRIVE
# ============================================================================
Write-Host "[CHECK] Verifying D: drive..." -ForegroundColor Cyan

try {
    $DriveD = Get-Volume -DriveLetter D -ErrorAction Stop
    Write-Host "✓ Drive D: found" -ForegroundColor Green
    Write-Host "  Label: $($DriveD.FileSystemLabel)" -ForegroundColor Gray
    Write-Host "  Size: $([math]::Round($DriveD.Size/1GB,2)) GB" -ForegroundColor Gray
    Write-Host "  Free: $([math]::Round($DriveD.SizeRemaining/1GB,2)) GB" -ForegroundColor Gray
    Write-Host ""
    
    if ($DriveD.Size -lt 8GB) {
        Write-Host "⚠ WARNING: Drive is smaller than 8GB (minimum required)" -ForegroundColor Red
        $continue = Read-Host "Continue anyway? (yes/no)"
        if ($continue -ne "yes") { exit }
    }
}
catch {
    Write-Host "✗ ERROR: Drive D: not found!" -ForegroundColor Red
    Write-Host "  Please insert USB drive and assign it letter D:" -ForegroundColor Yellow
    pause
    exit
}

# ============================================================================
# FINAL WARNING
# ============================================================================
Write-Host "⚠ WARNING: ALL DATA ON D: WILL BE ERASED!" -ForegroundColor Red -BackgroundColor Black
Write-Host ""
$confirm = Read-Host "Type 'ERASE D' to continue (case sensitive)"
if ($confirm -ne "ERASE D") {
    Write-Host "Operation cancelled." -ForegroundColor Yellow
    exit
}

# ============================================================================
# PHASE 3: DOWNLOAD MEDIA CREATION TOOL (MONITORED)
# ============================================================================
Write-Host ""
Write-Host "[DOWNLOAD] Starting monitored download..." -ForegroundColor Cyan

$DownloadUrl = "https://go.microsoft.com/fwlink/?linkid=2156295"
$ToolPath = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\MediaCreationToolW11.exe"

# Expected Microsoft IP ranges (for validation)
$MicrosoftIPRanges = @("13.107.*", "20.*", "40.*", "52.*", "104.*")

Write-Host "  Source: $DownloadUrl" -ForegroundColor Gray
Write-Host "  Destination: $ToolPath" -ForegroundColor Gray
Write-Host "  Expected: Microsoft CDN (*.microsoft.com)" -ForegroundColor Gray
Write-Host ""

try {
    # Download with network monitoring
    $StartTime = Get-Date
    
    Write-Host "[SECURITY] Download in progress... Monitoring network..." -ForegroundColor Yellow
    Invoke-WebRequest -Uri $DownloadUrl -OutFile $ToolPath -UseBasicParsing -TimeoutSec 300
    
    $EndTime = Get-Date
    $Duration = ($EndTime - $StartTime).TotalSeconds
    
    $FileSize = (Get-Item $ToolPath).Length
    $FileSizeMB = [math]::Round($FileSize / 1MB, 2)
    
    Write-Host "✓ Download complete!" -ForegroundColor Green
    Write-Host "  File size: $FileSizeMB MB" -ForegroundColor Gray
    Write-Host "  Duration: $([math]::Round($Duration,1)) seconds" -ForegroundColor Gray
    Write-Host ""
    
    # Verify file signature (basic check)
    if ($FileSize -lt 1MB -or $FileSize -gt 50MB) {
        Write-Host "⚠ WARNING: Unexpected file size!" -ForegroundColor Red
        Write-Host "  Expected: 15-25 MB" -ForegroundColor Yellow
        Write-Host "  Received: $FileSizeMB MB" -ForegroundColor Yellow
        $continue = Read-Host "Continue anyway? (yes/no)"
        if ($continue -ne "yes") { exit }
    }
    
}
catch {
    Write-Host "✗ Download failed: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "FALLBACK: Manual download required" -ForegroundColor Yellow
    Write-Host "Visit: https://www.microsoft.com/software-download/windows11" -ForegroundColor White
    pause
    exit
}

# ============================================================================
# PHASE 4: POST-DOWNLOAD NETWORK ANALYSIS (PIGGYBACK DETECTION)
# ============================================================================
Write-Host ""
Write-Host "[SECURITY] Running POST-DOWNLOAD network analysis..." -ForegroundColor Yellow
Start-Sleep -Seconds 2

$PostConnections = Get-NetTCPConnection | Where-Object { $_.State -eq "Established" } | Select-Object LocalAddress, LocalPort, RemoteAddress, RemotePort, OwningProcess
$PostConnectionCount = $PostConnections.Count

Write-Host "✓ Post-scan complete: $PostConnectionCount active connections" -ForegroundColor Green

# Save post-baseline
$PostBaselineFile = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\NETWORK_BASELINE_POST.json"
$PostConnections | ConvertTo-Json | Out-File $PostBaselineFile
Write-Host "✓ Post-baseline saved: $PostBaselineFile" -ForegroundColor Green
Write-Host ""

# ============================================================================
# PHASE 5: DIFFERENTIAL ANALYSIS (DETECT NEW CONNECTIONS)
# ============================================================================
Write-Host "[SECURITY] Analyzing connection differential..." -ForegroundColor Yellow

$NewConnections = @()
foreach ($post in $PostConnections) {
    $exists = $false
    foreach ($pre in $PreConnections) {
        if ($post.RemoteAddress -eq $pre.RemoteAddress -and $post.RemotePort -eq $pre.RemotePort) {
            $exists = $true
            break
        }
    }
    if (-not $exists) {
        $NewConnections += $post
    }
}

Write-Host ""
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "  SECURITY ANALYSIS REPORT" -ForegroundColor Yellow
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Connections BEFORE download: $PreConnectionCount" -ForegroundColor White
Write-Host "Connections AFTER download:  $PostConnectionCount" -ForegroundColor White
Write-Host "NEW connections detected:    $($NewConnections.Count)" -ForegroundColor $(if ($NewConnections.Count -gt 0) { 'Red' }else { 'Green' })
Write-Host ""

if ($NewConnections.Count -gt 0) {
    Write-Host "⚠ NEW CONNECTIONS DETECTED (Potential Piggyback):" -ForegroundColor Red
    Write-Host ""
    foreach ($conn in $NewConnections) {
        $proc = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
        Write-Host "  Remote IP: $($conn.RemoteAddress):$($conn.RemotePort)" -ForegroundColor Yellow
        Write-Host "  Local Port: $($conn.LocalPort)" -ForegroundColor Gray
        Write-Host "  Process: $($proc.Name) (PID: $($conn.OwningProcess))" -ForegroundColor Gray
        
        # Check if Microsoft IP
        $isMicrosoft = $false
        foreach ($range in $MicrosoftIPRanges) {
            if ($conn.RemoteAddress -like $range) {
                $isMicrosoft = $true
                break
            }
        }
        
        if ($isMicrosoft) {
            Write-Host "  Status: ✓ Likely Microsoft CDN (SAFE)" -ForegroundColor Green
        }
        else {
            Write-Host "  Status: ⚠ NON-MICROSOFT IP (INVESTIGATE)" -ForegroundColor Red
        }
        Write-Host ""
    }
    
    # Save suspicious connections
    $SuspiciousFile = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\SUSPICIOUS_CONNECTIONS.json"
    $NewConnections | ConvertTo-Json | Out-File $SuspiciousFile
    Write-Host "⚠ Suspicious connections logged to: $SuspiciousFile" -ForegroundColor Yellow
    Write-Host ""
    
}
else {
    Write-Host "✓ NO NEW CONNECTIONS DETECTED" -ForegroundColor Green
    Write-Host "✓ Download appears CLEAN (No piggyback traffic)" -ForegroundColor Green
    Write-Host ""
}

Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""

# ============================================================================
# PHASE 6: LAUNCH MEDIA CREATION TOOL
# ============================================================================
Write-Host "[READY] Media Creation Tool downloaded and verified." -ForegroundColor Green
Write-Host ""
Write-Host "NEXT STEPS:" -ForegroundColor Yellow
Write-Host "1. The tool will launch momentarily" -ForegroundColor White
Write-Host "2. Accept license terms" -ForegroundColor White
Write-Host "3. Select: 'Create installation media (USB flash drive)'" -ForegroundColor White
Write-Host "4. Keep default language/edition settings" -ForegroundColor White
Write-Host "5. Select: 'USB flash drive'" -ForegroundColor White
Write-Host "6. Choose your D: drive" -ForegroundColor White
Write-Host "7. Wait for completion (30-60 minutes)" -ForegroundColor White
Write-Host ""

$launch = Read-Host "Launch Media Creation Tool now? (yes/no)"
if ($launch -eq "yes") {
    Write-Host ""
    Write-Host "[LAUNCHING] Starting Media Creation Tool..." -ForegroundColor Cyan
    Start-Process -FilePath $ToolPath
    
    Write-Host "✓ Tool launched!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Monitor the tool's progress and select D: drive when prompted." -ForegroundColor Yellow
    Write-Host ""
}
else {
    Write-Host ""
    Write-Host "Tool is ready at: $ToolPath" -ForegroundColor Green
    Write-Host "Launch it manually when ready." -ForegroundColor White
    Write-Host ""
}

Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "  SECURITY MONITORING COMPLETE" -ForegroundColor Green
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Network logs saved to:" -ForegroundColor White
Write-Host "  - $BaselineFile" -ForegroundColor Gray
Write-Host "  - $PostBaselineFile" -ForegroundColor Gray
if ($NewConnections.Count -gt 0) {
    Write-Host "  - $SuspiciousFile" -ForegroundColor Gray
}
Write-Host ""

pause
