# ==============================================================================
# TRANSFER TO AIR-GAP LAPTOP v1.0
# Comprehensive data transfer for IP protection
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " TRANSFER TO AIR-GAP LAPTOP" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# ==============================================================================
# STEP 1: DETECT TARGET DRIVE
# ==============================================================================

Write-Host "[1/5] Detecting connected drives..." -ForegroundColor Yellow
Write-Host ""

Get-Volume | Where-Object { $_.DriveLetter -ne $null } | 
Select-Object DriveLetter, FileSystemLabel, @{N = 'SizeGB'; E = { [math]::Round($_.Size / 1GB, 2) } }, @{N = 'FreeGB'; E = { [math]::Round($_.SizeRemaining / 1GB, 2) } } |
Format-Table -AutoSize

Write-Host ""
Write-Host "Current drives:" -ForegroundColor Cyan
Write-Host "  C: - Windows (your main system - SOURCE)" -ForegroundColor White
Write-Host "  H: - Extreme SSD (your data drive - SOURCE)" -ForegroundColor White
Write-Host ""

$targetDrive = Read-Host "Enter the drive letter of the USB-tethered laptop (e.g., D, E, F)"
$targetDrive = $targetDrive.TrimEnd(':')
$targetPath = "${targetDrive}:"

# Verify drive exists
if (!(Test-Path $targetPath)) {
    Write-Host ""
    Write-Host "ERROR: Drive $targetPath not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "  1. Is the USB tether connected?" -ForegroundColor White
    Write-Host "  2. Is the laptop turned on?" -ForegroundColor White
    Write-Host "  3. Does the laptop appear in 'This PC'?" -ForegroundColor White
    Write-Host "  4. Try a different USB port" -ForegroundColor White
    Write-Host ""
    exit 1
}

# Check available space
$volume = Get-Volume -DriveLetter $targetDrive
$freeGB = [math]::Round($volume.SizeRemaining / 1GB, 2)

Write-Host ""
Write-Host "Target: $targetPath\" -ForegroundColor Green
Write-Host "  Free space: $freeGB GB" -ForegroundColor White
Write-Host ""

if ($freeGB -lt 10) {
    Write-Host "WARNING: Less than 10GB free. Transfer may fail." -ForegroundColor Yellow
    $continue = Read-Host "Continue anyway? (yes/no)"
    if ($continue -ne "yes") { exit 0 }
}

# ==============================================================================
# STEP 2: CREATE DESTINATION STRUCTURE
# ==============================================================================

Write-Host "[2/5] Creating destination folders..." -ForegroundColor Yellow

$timestamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
$destRoot = "$targetPath\AIR_GAP_TRANSFER_$timestamp"

New-Item -Path $destRoot -ItemType Directory -Force | Out-Null
New-Item -Path "$destRoot\TECHNICAL_PAPERS" -ItemType Directory -Force | Out-Null
New-Item -Path "$destRoot\CODE" -ItemType Directory -Force | Out-Null
New-Item -Path "$destRoot\EXTENSIONS" -ItemType Directory -Force | Out-Null
New-Item -Path "$destRoot\CONFIG" -ItemType Directory -Force | Out-Null

Write-Host "  [OK] Created: $destRoot" -ForegroundColor Green

# ==============================================================================
# STEP 3: TRANSFER TECHNICAL PAPERS & IP
# ==============================================================================

Write-Host "[3/5] Transferring technical documents..." -ForegroundColor Yellow

$techSources = @(
    @{Path = "H:\TECHNICAL_PAPERS"; Name = "TECHNICAL_PAPERS" },
    @{Path = "H:\COORDINATOR_CHANNEL_GUIDE.md"; Name = "COORDINATOR_CHANNEL_GUIDE.md" },
    @{Path = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\UTILITIES"; Name = "SECURITY_UTILITIES" },
    @{Path = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\FEDERATION_RESTORATION_STATUS.md"; Name = "FEDERATION_RESTORATION_STATUS.md" },
    @{Path = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\SECURITY_INCIDENT_SUMMARY.md"; Name = "SECURITY_INCIDENT_SUMMARY.md" },
    @{Path = "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\ROGUE_AI_DETECTION_TRAINING_MANUAL.md"; Name = "ROGUE_AI_DETECTION_TRAINING_MANUAL.md" }
)

$fileCount = 0
foreach ($source in $techSources) {
    if (Test-Path $source.Path) {
        Write-Host "  Copying: $($source.Name)..." -ForegroundColor Gray
        
        $dest = "$destRoot\TECHNICAL_PAPERS\$($source.Name)"
        
        try {
            if (Test-Path $source.Path -PathType Container) {
                Copy-Item -Path $source.Path -Destination $dest -Recurse -Force
                $count = (Get-ChildItem $dest -Recurse -File).Count
            }
            else {
                Copy-Item -Path $source.Path -Destination $dest -Force
                $count = 1
            }
            
            Write-Host "    [OK] Copied ($count files)" -ForegroundColor Green
            $fileCount += $count
        }
        catch {
            Write-Host "    [ERROR] $_" -ForegroundColor Red
        }
    }
}

Write-Host "  [OK] Total technical files: $fileCount" -ForegroundColor Green

# ==============================================================================
# STEP 4: TRANSFER CODE EXTENSIONS & PLUGINS
# ==============================================================================

Write-Host "[4/5] Transferring code extensions and plugins..." -ForegroundColor Yellow

# Antigravity extensions
if (Test-Path "C:\Users\jrabb\AppData\Roaming\Antigravity") {
    Write-Host "  Copying: Antigravity extensions..." -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Roaming\Antigravity" -Destination "$destRoot\EXTENSIONS\Antigravity" -Recurse -Force
    Write-Host "    [OK] Antigravity extensions" -ForegroundColor Green
}

# VSCode extensions
if (Test-Path "C:\Users\jrabb\AppData\Roaming\Code") {
    Write-Host "  Copying: VSCode configuration..." -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Roaming\Code" -Destination "$destRoot\EXTENSIONS\VSCode" -Recurse -Force
    Write-Host "    [OK] VSCode configuration" -ForegroundColor Green
}

# VSCode Insiders
if (Test-Path "C:\Users\jrabb\AppData\Roaming\Code - Insiders") {
    Write-Host "  Copying: VSCode Insiders configuration..." -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Roaming\Code - Insiders" -Destination "$destRoot\EXTENSIONS\VSCode-Insiders" -Recurse -Force
    Write-Host "    [OK] VSCode Insiders configuration" -ForegroundColor Green
}

# Python pip packages list
if (Test-Path "C:\Users\jrabb\AppData\Local\pip") {
    Write-Host "  Copying: Python pip cache..." -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Local\pip" -Destination "$destRoot\CONFIG\pip" -Recurse -Force
    Write-Host "    [OK] Python pip cache" -ForegroundColor Green
}

# Node/npm global packages
if (Test-Path "C:\Users\jrabb\AppData\Roaming\npm") {
    Write-Host "  Copying: npm global packages..." -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Roaming\npm" -Destination "$destRoot\CONFIG\npm" -Recurse -Force
    Write-Host "    [OK] npm configuration" -ForegroundColor Green
}

# Git configuration
if (Test-Path "C:\Users\jrabb\.gitconfig") {
    Write-Host "  Copying: Git configuration..." -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\.gitconfig" -Destination "$destRoot\CONFIG\.gitconfig" -Force
    Write-Host "    [OK] Git config" -ForegroundColor Green
}

# LM Studio models (if you have local AI models)
if (Test-Path "C:\Users\jrabb\AppData\Roaming\LM Studio") {
    Write-Host "  Copying: LM Studio configuration..." -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Roaming\LM Studio" -Destination "$destRoot\CONFIG\LM-Studio" -Recurse -Force
    Write-Host "    [OK] LM Studio config" -ForegroundColor Green
}

# Ollama models (if applicable)
if (Test-Path "C:\Users\jrabb\AppData\Local\Ollama") {
    Write-Host "  Copying: Ollama configuration..." -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Local\Ollama" -Destination "$destRoot\CONFIG\Ollama" -Recurse -Force
    Write-Host "    [OK] Ollama config" -ForegroundColor Green
}

# ==============================================================================
# STEP 5: CREATE MANIFEST & VERIFICATION
# ==============================================================================

Write-Host "[5/5] Creating manifest and checksums..." -ForegroundColor Yellow

$manifest = @{
    'created'       = (Get-Date).ToString('o')
    'source_system' = $env:COMPUTERNAME
    'destination'   = $destRoot
    'purpose'       = 'Air-gap transfer - IP protection'
    'files'         = @()
}

# Calculate checksums for all files
$allFiles = Get-ChildItem -Path $destRoot -Recurse -File
$totalSize = 0

foreach ($file in $allFiles) {
    $hash = (Get-FileHash -Path $file.FullName -Algorithm SHA256).Hash
    $relativePath = $file.FullName.Replace($destRoot, '').TrimStart('\')
    
    $manifest['files'] += @{
        'path'     = $relativePath
        'size'     = $file.Length
        'modified' = $file.LastWriteTime.ToString('o')
        'sha256'   = $hash
    }
    
    $totalSize += $file.Length
}

# Save manifest
$manifestPath = "$destRoot\TRANSFER_MANIFEST.json"
$manifest | ConvertTo-Json -Depth 10 | Set-Content -Path $manifestPath -Encoding UTF8

Write-Host "  [OK] Manifest created with $($allFiles.Count) files" -ForegroundColor Green

# Create README
$readme = @"
================================================================================
AIR-GAP TRANSFER PACKAGE
================================================================================

Created: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
Source: $env:COMPUTERNAME (Windows PC)
Destination: Air-gapped laptop

PURPOSE:
Protect intellectual property from Microsoft telemetry and unauthorized access.

CONTENTS:
1. TECHNICAL_PAPERS/   - Patent disclosures, technical docs ($fileCount files)
2. EXTENSIONS/         - Antigravity, VSCode extensions
3. CONFIG/             - Python, Node, Git configurations
4. TRANSFER_MANIFEST.json - SHA256 checksums for verification

TOTAL FILES: $($allFiles.Count)
TOTAL SIZE: $([math]::Round($totalSize/1MB, 2)) MB

NEXT STEPS ON AIR-GAP LAPTOP:

1. VERIFY TRANSFER:
   - Open TRANSFER_MANIFEST.json
   - Verify file count matches: $($allFiles.Count) files
   - Check for any failed transfers

2. DISABLE NETWORK:
   - Turn off Wi-Fi
   - Disable Ethernet
   - Put in airplane mode
   - NEVER connect to internet with this laptop

3. SET UP DEVELOPMENT ENVIRONMENT:
   Ubuntu Linux (recommended):
   - Install: sudo apt install git python3 python3-pip code
   - Copy extensions: cp -r EXTENSIONS/VSCode ~/.config/Code
   - Install Python packages: pip3 install -r requirements.txt
   
   macOS (if Mac Mini):
   - Install Homebrew
   - brew install git python3 node
   - Copy configs from CONFIG/

4. ORGANIZE FILES:
   - Create ~/Documents/IP_DEVELOPMENT
   - Move TECHNICAL_PAPERS there
   - Version control with Git (local only)

5. SECURITY:
   - Keep this laptop OFFLINE permanently
   - Use encrypted USB for backups
   - Transfer files one-way only (air-gap → Windows for publishing)

6. DELETE FROM WINDOWS:
   After verification, delete technical papers from Windows PC.
   Keep only on air-gapped system and encrypted backups.

================================================================================
"@

$readmePath = "$destRoot\AIR_GAP_SETUP_INSTRUCTIONS.txt"
$readme | Set-Content -Path $readmePath -Encoding UTF8

Write-Host "  [OK] README created" -ForegroundColor Green

# ==============================================================================
# SUMMARY
# ==============================================================================

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green
Write-Host " TRANSFER COMPLETE" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Green
Write-Host ""

Write-Host " Transfer Summary:" -ForegroundColor Cyan
Write-Host "  Destination: $destRoot" -ForegroundColor White
Write-Host "  Files transferred: $($allFiles.Count)" -ForegroundColor White
Write-Host "  Total size: $([math]::Round($totalSize/1MB, 2)) MB" -ForegroundColor White
Write-Host "  Technical docs: $fileCount files" -ForegroundColor White

Write-Host ""
Write-Host " What was transferred:" -ForegroundColor Cyan
Write-Host "  [+] All technical papers and patent disclosures" -ForegroundColor Green
Write-Host "  [+] Security tools and utilities" -ForegroundColor Green
Write-Host "  [+] Antigravity extensions" -ForegroundColor Green
Write-Host "  [+] VSCode extensions and settings" -ForegroundColor Green
Write-Host "  [+] Python, Node, Git configurations" -ForegroundColor Green
Write-Host "  [+] AI model configurations (LM Studio, Ollama)" -ForegroundColor Green
Write-Host "  [+] SHA256 checksums for verification" -ForegroundColor Green

Write-Host ""
Write-Host " CRITICAL NEXT STEPS:" -ForegroundColor Yellow
Write-Host ""
Write-Host "  ON AIR-GAP LAPTOP:" -ForegroundColor Cyan
Write-Host "  1. Read: $destRoot\AIR_GAP_SETUP_INSTRUCTIONS.txt" -ForegroundColor White
Write-Host "  2. Verify checksums in TRANSFER_MANIFEST.json" -ForegroundColor White
Write-Host "  3. DISABLE ALL NETWORK (Wi-Fi OFF, Ethernet OFF)" -ForegroundColor Red
Write-Host "  4. Set up development environment" -ForegroundColor White
Write-Host "  5. NEVER connect this laptop to internet" -ForegroundColor Red

Write-Host ""
Write-Host "  ON THIS WINDOWS PC:" -ForegroundColor Cyan
Write-Host "  1. Run: MASTER_SECURITY_LOCKDOWN.ps1 (as Administrator)" -ForegroundColor White
Write-Host "  2. After verification, delete technical papers from H:\" -ForegroundColor White
Write-Host "  3. Keep only non-sensitive work on Windows" -ForegroundColor White
Write-Host "  4. Use air-gap laptop for ALL IP development" -ForegroundColor White

Write-Host ""
Write-Host "Files ready at: $destRoot" -ForegroundColor Green
Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
