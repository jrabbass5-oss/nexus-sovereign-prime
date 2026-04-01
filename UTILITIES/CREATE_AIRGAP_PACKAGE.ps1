# ==============================================================================
# CREATE TRANSFER PACKAGE v1.0
# Creates a ready-to-copy folder for air-gap transfer
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " CREATE TRANSFER PACKAGE FOR AIR-GAP" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

$timestamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
$packagePath = "H:\AIR_GAP_PACKAGE_$timestamp"

Write-Host "Creating package at: $packagePath" -ForegroundColor Yellow
Write-Host ""

# Create structure
New-Item -Path $packagePath -ItemType Directory -Force | Out-Null
New-Item -Path "$packagePath\TECHNICAL_PAPERS" -ItemType Directory -Force | Out-Null
New-Item -Path "$packagePath\EXTENSIONS" -ItemType Directory -Force | Out-Null
New-Item -Path "$packagePath\CONFIG" -ItemType Directory -Force | Out-Null

Write-Host "[1/4] Copying technical documents..." -ForegroundColor Yellow

# Copy all technical papers
$sources = @(
    "H:\TECHNICAL_PAPERS",
    "H:\COORDINATOR_CHANNEL_GUIDE.md",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME"
)

$fileCount = 0
foreach ($source in $sources) {
    if (Test-Path $source) {
        $name = Split-Path $source -Leaf
        Write-Host "  - $name" -ForegroundColor Gray
        Copy-Item -Path $source -Destination "$packagePath\TECHNICAL_PAPERS\$name" -Recurse -Force
        $count = (Get-ChildItem "$packagePath\TECHNICAL_PAPERS\$name" -Recurse -File -ErrorAction SilentlyContinue).Count
        $fileCount += $count
    }
}

Write-Host "  [OK] $fileCount files copied" -ForegroundColor Green

Write-Host "[2/4] Copying code extensions..." -ForegroundColor Yellow

# Extensions
if (Test-Path "C:\Users\jrabb\AppData\Roaming\Antigravity") {
    Write-Host "  - Antigravity" -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Roaming\Antigravity" -Destination "$packagePath\EXTENSIONS\Antigravity" -Recurse -Force -ErrorAction SilentlyContinue
}

if (Test-Path "C:\Users\jrabb\AppData\Roaming\Code") {
    Write-Host "  - VSCode" -ForegroundColor Gray
    Copy-Item -Path "C:\Users\jrabb\AppData\Roaming\Code\User" -Destination "$packagePath\EXTENSIONS\VSCode" -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "  [OK] Extensions copied" -ForegroundColor Green

Write-Host "[3/4] Copying configurations..." -ForegroundColor Yellow

# Git config
if (Test-Path "C:\Users\jrabb\.gitconfig") {
    Copy-Item -Path "C:\Users\jrabb\.gitconfig" -Destination "$packagePath\CONFIG\.gitconfig" -Force
}

# SSH keys (if they exist)
if (Test-Path "C:\Users\jrabb\.ssh") {
    Copy-Item -Path "C:\Users\jrabb\.ssh" -Destination "$packagePath\CONFIG\.ssh" -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "  [OK] Configurations copied" -ForegroundColor Green

Write-Host "[4/4] Creating README..." -ForegroundColor Yellow

$readme = @"
AIR-GAP TRANSFER PACKAGE
Created: $(Get-Date)

CONTENTS:
- TECHNICAL_PAPERS/ - All patent docs, technical papers, NEXUS code
- EXTENSIONS/ - Antigravity, VSCode settings
- CONFIG/ - Git, SSH configurations

INSTRUCTIONS:

1. COPY THIS ENTIRE FOLDER to the air-gap laptop
   - Via USB drive
   - Via network file sharing
   - Any method that works

2. ON AIR-GAP LAPTOP:
   - Disconnect from internet IMMEDIATELY
   - Turn off Wi-Fi
   - Disable network adapters
   - NEVER reconnect

3. SET UP (Linux/Ubuntu):
   sudo apt install git python3 python3-pip code
   cp -r EXTENSIONS/VSCode ~/.config/Code
   cp CONFIG/.gitconfig ~/
   cp -r TECHNICAL_PAPERS ~/Documents/IP_DEVELOPMENT

4. SET UP (macOS):
   brew install git python3 node
   cp -r EXTENSIONS ~/
   cp CONFIG/.gitconfig ~/

5. SECURITY:
   - Keep laptop offline FOREVER
   - This is your IP development machine
   - Transfer files OUT only (for publishing)
   - Never transfer files IN from internet

FILES COPIED: $fileCount

"@

$readme | Set-Content -Path "$packagePath\README.txt" -Encoding UTF8

Write-Host "  [OK] README created" -ForegroundColor Green

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green
Write-Host " PACKAGE CREATED" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Location: $packagePath" -ForegroundColor Cyan
Write-Host "Files: $fileCount" -ForegroundColor White
Write-Host ""
Write-Host "NEXT STEPS:" -ForegroundColor Yellow
Write-Host "1. Copy this folder to your air-gap laptop (any method)" -ForegroundColor White
Write-Host "2. Follow instructions in README.txt" -ForegroundColor White
Write-Host "3. Run MASTER_SECURITY_LOCKDOWN.ps1 on THIS Windows PC" -ForegroundColor White
Write-Host ""

# Open folder
explorer $packagePath
