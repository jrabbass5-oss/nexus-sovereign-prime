# ==============================================================================
# COPY TO LINUX & AIR-GAP LAPTOP
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " COPY TO LINUX PARTITION & AIR-GAP LAPTOP" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

$packagePath = "H:\AIR_GAP_PACKAGE_2026-01-31_110659"

if (!(Test-Path $packagePath)) {
    Write-Host "ERROR: Package not found!" -ForegroundColor Red
    exit 1
}

$fileCount = (Get-ChildItem $packagePath -Recurse -File).Count
$packageSize = [math]::Round((Get-ChildItem $packagePath -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB, 2)

Write-Host "Package ready:" -ForegroundColor Green
Write-Host "  Location: $packagePath" -ForegroundColor White
Write-Host "  Files: $fileCount" -ForegroundColor White
Write-Host "  Size: $packageSize MB" -ForegroundColor White
Write-Host ""

# ==============================================================================
# OPTION 1: COPY TO WSL/LINUX
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " OPTION 1: COPY TO LINUX (WSL)" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Check for WSL
$wslDistros = wsl --list --quiet 2>$null

if ($wslDistros) {
    Write-Host "Found WSL distributions:" -ForegroundColor Green
    $wslDistros | ForEach-Object { Write-Host "  - $_" -ForegroundColor White }
    Write-Host ""
    
    $copyToWSL = Read-Host "Copy to WSL Linux? (yes/no)"
    
    if ($copyToWSL -eq "yes") {
        # Use docker-desktop or first available distro
        $distro = "docker-desktop"
        
        Write-Host ""
        Write-Host "Starting WSL..." -ForegroundColor Yellow
        wsl --distribution $distro --exec echo "WSL Ready" | Out-Null
        
        # Create directory in Linux
        $linuxPath = "/mnt/h/AIR_GAP_PACKAGE_2026-01-31_110659"
        $linuxDest = "/root/AIR_GAP_PACKAGE"
        
        Write-Host "Copying to Linux filesystem..." -ForegroundColor Yellow
        Write-Host "  Source: $linuxPath" -ForegroundColor Gray
        Write-Host "  Destination: $linuxDest" -ForegroundColor Gray
        
        # Copy within WSL
        wsl --distribution $distro --exec cp -r $linuxPath $linuxDest
        
        if ($?) {
            Write-Host ""
            Write-Host "  [OK] Package copied to Linux!" -ForegroundColor Green
            Write-Host "       Location in Linux: $linuxDest" -ForegroundColor White
            Write-Host ""
            Write-Host "  To access in WSL, run:" -ForegroundColor Cyan
            Write-Host "    wsl" -ForegroundColor Gray
            Write-Host "    cd $linuxDest" -ForegroundColor Gray
            Write-Host "    ls -la" -ForegroundColor Gray
            Write-Host ""
        }
        else {
            Write-Host "  [WARN] Could not copy to WSL" -ForegroundColor Yellow
        }
    }
}
else {
    Write-Host "No WSL found. Installing WSL Ubuntu?" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "To install Ubuntu Linux on this Windows system:" -ForegroundColor Cyan
    Write-Host "  1. Open PowerShell as Administrator" -ForegroundColor White
    Write-Host "  2. Run: wsl --install -d Ubuntu" -ForegroundColor Gray
    Write-Host "  3. Reboot" -ForegroundColor White
    Write-Host "  4. Run this script again to copy to Linux" -ForegroundColor White
    Write-Host ""
    
    $installNow = Read-Host "Install Ubuntu WSL now? (requires admin) (yes/no)"
    
    if ($installNow -eq "yes") {
        Write-Host ""
        Write-Host "Installing Ubuntu WSL..." -ForegroundColor Yellow
        wsl --install -d Ubuntu
        Write-Host ""
        Write-Host "After reboot, run this script again to copy to Linux" -ForegroundColor Cyan
    }
}

# ==============================================================================
# OPTION 2: COPY TO USB TETHERED LAPTOP
# ==============================================================================

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " OPTION 2: COPY TO USB TETHERED LAPTOP" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Online devices found:" -ForegroundColor Yellow
Write-Host "  192.168.4.180" -ForegroundColor White
Write-Host "  192.168.4.190" -ForegroundColor White
Write-Host "  192.168.4.27" -ForegroundColor White
Write-Host "  192.168.4.30" -ForegroundColor White
Write-Host "  192.168.4.32" -ForegroundColor White
Write-Host ""

Write-Host "Method 1: Try Network Path" -ForegroundColor Cyan
Write-Host "  Example: \\192.168.4.180\C$" -ForegroundColor Gray
Write-Host ""

$tryNetwork = Read-Host "Try copying via network? (yes/no)"

if ($tryNetwork -eq "yes") {
    $targetIP = Read-Host "Enter laptop IP (e.g., 192.168.4.180)"
    $networkPath = "\\$targetIP\C$\AIR_GAP_PACKAGE"
    
    Write-Host ""
    Write-Host "Testing access to \\$targetIP\C$..." -ForegroundColor Yellow
    
    if (Test-Path "\\$targetIP\C$" -ErrorAction SilentlyContinue) {
        Write-Host "  [OK] Can access \\$targetIP\C$" -ForegroundColor Green
        Write-Host ""
        Write-Host "Copying package (this may take several minutes)..." -ForegroundColor Yellow
        
        try {
            Copy-Item -Path $packagePath -Destination $networkPath -Recurse -Force -ErrorAction Stop
            Write-Host ""
            Write-Host "  [OK] Package copied to laptop!" -ForegroundColor Green
            Write-Host "       Location: C:\AIR_GAP_PACKAGE" -ForegroundColor White
        }
        catch {
            Write-Host "  [ERROR] $_" -ForegroundColor Red
        }
    }
    else {
        Write-Host "  [ERROR] Cannot access \\$targetIP\C$" -ForegroundColor Red
        Write-Host ""
        Write-Host "Possible reasons:" -ForegroundColor Yellow
        Write-Host "  1. Network sharing not enabled on laptop" -ForegroundColor White
        Write-Host "  2. Firewall blocking access" -ForegroundColor White
        Write-Host "  3. Wrong IP address" -ForegroundColor White
        Write-Host ""
        Write-Host "Try Method 2 below..." -ForegroundColor Cyan
    }
}

Write-Host ""
Write-Host "Method 2: Manual Copy via File Explorer" -ForegroundColor Cyan
Write-Host ""
Write-Host "Since USB tether didn't create a drive letter, you can:" -ForegroundColor White
Write-Host ""
Write-Host "1. On the tethered laptop:" -ForegroundColor Yellow
Write-Host "   - Create a shared folder (e.g., C:\Shared)" -ForegroundColor White
Write-Host "   - Right-click → Properties → Sharing → Share" -ForegroundColor White
Write-Host "   - Set permissions to 'Everyone' (temporarily)" -ForegroundColor White
Write-Host ""
Write-Host "2. On this PC:" -ForegroundColor Yellow
Write-Host "   - Open File Explorer" -ForegroundColor White
Write-Host "   - In address bar type: \\192.168.4.XXX\Shared" -ForegroundColor White
Write-Host "   - Copy H:\AIR_GAP_PACKAGE_2026-01-31_110659 there" -ForegroundColor White
Write-Host ""
Write-Host "3. Alternative - Use regular USB drive:" -ForegroundColor Yellow
Write-Host "   - Insert USB flash drive into this PC" -ForegroundColor White
Write-Host "   - Copy package to USB" -ForegroundColor White
Write-Host "   - Move USB to laptop" -ForegroundColor White
Write-Host "   - Copy from USB to laptop" -ForegroundColor White
Write-Host ""

$openExplorer = Read-Host "Open File Explorer to package location? (yes/no)"

if ($openExplorer -eq "yes") {
    explorer $packagePath
}

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green
Write-Host " SUMMARY" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Package ready at: $packagePath" -ForegroundColor Cyan
Write-Host ""
Write-Host "Choose copy method:" -ForegroundColor Yellow
Write-Host "  [BEST] Copy to WSL Ubuntu Linux on this PC (most secure)" -ForegroundColor White
Write-Host "  [GOOD] Copy to tethered laptop via network share" -ForegroundColor White
Write-Host "  [OK] Manual copy using USB flash drive" -ForegroundColor White
Write-Host ""
Write-Host "After copying to air-gap laptop:" -ForegroundColor Yellow
Write-Host "  1. DISCONNECT FROM INTERNET IMMEDIATELY" -ForegroundColor Red
Write-Host "  2. Read README.txt in the package" -ForegroundColor White
Write-Host "  3. Never reconnect this laptop to internet" -ForegroundColor Red
Write-Host ""
