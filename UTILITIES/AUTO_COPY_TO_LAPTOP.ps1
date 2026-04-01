# ==============================================================================
# AUTO-COPY TO USB TETHERED LAPTOP
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " AUTO-COPY TO USB TETHERED LAPTOP" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

$packagePath = "H:\AIR_GAP_PACKAGE_2026-01-31_110659"

if (!(Test-Path $packagePath)) {
    Write-Host "ERROR: Package not found at $packagePath" -ForegroundColor Red
    exit 1
}

Write-Host "Package found: $packagePath" -ForegroundColor Green
$fileCount = (Get-ChildItem $packagePath -Recurse -File).Count
$packageSize = [math]::Round((Get-ChildItem $packagePath -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB, 2)
Write-Host "  Files: $fileCount" -ForegroundColor White
Write-Host "  Size: $packageSize MB" -ForegroundColor White
Write-Host ""

# Method 1: Check for removable drives
Write-Host "[Method 1] Checking for removable drives..." -ForegroundColor Yellow
$removableDrives = Get-WmiObject Win32_LogicalDisk | Where-Object { $_.DriveType -eq 2 }
if ($removableDrives) {
    foreach ($drive in $removableDrives) {
        Write-Host "  Found removable drive: $($drive.DeviceID)" -ForegroundColor Green
        Write-Host "  Available space: $([math]::Round($drive.FreeSpace/1GB, 2)) GB" -ForegroundColor White
        
        $use = Read-Host "  Copy to $($drive.DeviceID)? (yes/no)"
        if ($use -eq "yes") {
            $destPath = "$($drive.DeviceID)\AIR_GAP_PACKAGE"
            Write-Host "  Copying to $destPath..." -ForegroundColor Yellow
            Copy-Item -Path $packagePath -Destination $destPath -Recurse -Force
            Write-Host "  [OK] Package copied to $destPath" -ForegroundColor Green
            exit 0
        }
    }
}

# Method 2: Check for network paths
Write-Host "[Method 2] Checking for network devices..." -ForegroundColor Yellow

$localIPs = @("192.168.4.32", "192.168.4.180", "192.168.4.190", "192.168.4.27", "192.168.4.30")

foreach ($ip in $localIPs) {
    Write-Host "  Testing: $ip" -ForegroundColor Gray
    
    # Test if host is reachable
    $ping = Test-Connection -ComputerName $ip -Count 1 -Quiet -ErrorAction SilentlyContinue
    
    if ($ping) {
        Write-Host "    [ONLINE] $ip" -ForegroundColor Green
        
        # Try to access C$ share
        $uncPath = "\\$ip\C$"
        if (Test-Path $uncPath -ErrorAction SilentlyContinue) {
            Write-Host "    [ACCESS] Can access $uncPath" -ForegroundColor Green
            
            $use = Read-Host "    Copy to $ip? (yes/no)"
            if ($use -eq "yes") {
                $destPath = "$uncPath\AIR_GAP_PACKAGE"
                Write-Host "    Copying to $destPath..." -ForegroundColor Yellow
                
                try {
                    Copy-Item -Path $packagePath -Destination $destPath -Recurse -Force -ErrorAction Stop
                    Write-Host "    [OK] Package copied to $destPath" -ForegroundColor Green
                    Write-Host ""
                    Write-Host "================================================================================" -ForegroundColor Green
                    Write-Host " TRANSFER COMPLETE" -ForegroundColor Green
                    Write-Host "================================================================================" -ForegroundColor Green
                    Write-Host ""
                    Write-Host "Package copied to: $destPath" -ForegroundColor Cyan
                    Write-Host ""
                    Write-Host "NEXT STEPS ON THE LAPTOP:" -ForegroundColor Yellow
                    Write-Host "1. Navigate to C:\AIR_GAP_PACKAGE" -ForegroundColor White
                    Write-Host "2. Read README.txt" -ForegroundColor White
                    Write-Host "3. DISCONNECT FROM INTERNET IMMEDIATELY" -ForegroundColor Red
                    Write-Host "4. Follow setup instructions" -ForegroundColor White
                    Write-Host ""
                    exit 0
                }
                catch {
                    Write-Host "    [ERROR] $_" -ForegroundColor Red
                }
            }
        }
        else {
            # Try other common shares
            $shares = @("Users", "Public", "Temp")
            foreach ($share in $shares) {
                $sharePath = "\\$ip\$share"
                if (Test-Path $sharePath -ErrorAction SilentlyContinue) {
                    Write-Host "    [ACCESS] Can access $sharePath" -ForegroundColor Green
                    
                    $use = Read-Host "    Copy to $sharePath? (yes/no)"
                    if ($use -eq "yes") {
                        $destPath = "$sharePath\AIR_GAP_PACKAGE"
                        Write-Host "    Copying..." -ForegroundColor Yellow
                        Copy-Item -Path $packagePath -Destination $destPath -Recurse -Force
                        Write-Host "    [OK] Copied!" -ForegroundColor Green
                        exit 0
                    }
                }
            }
        }
    }
}

# Method 3: Manual entry
Write-Host ""
Write-Host "[Method 3] Manual entry..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Could not auto-detect. Please provide destination:" -ForegroundColor White
Write-Host ""
Write-Host "Examples:" -ForegroundColor Gray
Write-Host "  D:\ (if laptop appears as drive D)" -ForegroundColor Gray
Write-Host "  \\192.168.4.32\C$ (for network access)" -ForegroundColor Gray
Write-Host "  \\LAPTOP-NAME\C$ (using computer name)" -ForegroundColor Gray
Write-Host ""

$manualDest = Read-Host "Enter destination path (or 'cancel')"

if ($manualDest -ne "cancel") {
    try {
        Write-Host "Copying to $manualDest..." -ForegroundColor Yellow
        Copy-Item -Path $packagePath -Destination "$manualDest\AIR_GAP_PACKAGE" -Recurse -Force
        Write-Host "[OK] Package copied!" -ForegroundColor Green
    }
    catch {
        Write-Host "[ERROR] $_" -ForegroundColor Red
        Write-Host ""
        Write-Host "ALTERNATIVE: Copy manually" -ForegroundColor Yellow
        Write-Host "1. Open File Explorer" -ForegroundColor White
        Write-Host "2. Navigate to: H:\AIR_GAP_PACKAGE_2026-01-31_110659" -ForegroundColor White
        Write-Host "3. Copy this folder to your laptop (any method)" -ForegroundColor White
    }
}

Write-Host ""
