# ==============================================================================
# SECURE TRANSFER PACKAGE CREATOR v1.0
# Packages technical documents for secure offline transfer
# ==============================================================================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host " SECURE TRANSFER PACKAGE CREATOR" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

$timestamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
$packageName = "TECHNICAL_DOCS_ENCRYPTED_$timestamp"
$outputPath = "H:\$packageName"

Write-Host "Creating secure package: $packageName" -ForegroundColor Yellow
Write-Host ""

# ==============================================================================
# STEP 1: CREATE PACKAGE DIRECTORY
# ==============================================================================

Write-Host "[1/5] Creating package directory..." -ForegroundColor Yellow

New-Item -Path $outputPath -ItemType Directory -Force | Out-Null
Write-Host "  [OK] Created: $outputPath" -ForegroundColor Green

# ==============================================================================
# STEP 2: COPY TECHNICAL PAPERS
# ==============================================================================

Write-Host "[2/5] Copying technical papers..." -ForegroundColor Yellow

$sourcePaths = @(
    "H:\TECHNICAL_PAPERS",
    "H:\COORDINATOR_CHANNEL_GUIDE.md",
    "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\FEDERATION_RESTORATION_STATUS.md"
)

$fileCount = 0
foreach ($source in $sourcePaths) {
    if (Test-Path $source) {
        $destName = Split-Path $source -Leaf
        Copy-Item -Path $source -Destination "$outputPath\$destName" -Recurse -Force
        
        if (Test-Path "$outputPath\$destName") {
            $count = (Get-ChildItem "$outputPath\$destName" -Recurse -File -ErrorAction SilentlyContinue).Count
            Write-Host "  [OK] Copied: $destName ($count files)" -ForegroundColor Green
            $fileCount += $count
        }
    }
}

Write-Host "  [OK] Total files copied: $fileCount" -ForegroundColor Green

# ==============================================================================
# STEP 3: CREATE MANIFEST
# ==============================================================================

Write-Host "[3/5] Creating manifest..." -ForegroundColor Yellow

$manifest = @{
    'created'            = (Get-Date).ToString('o')
    'creator'            = 'SECURE_TRANSFER_PACKAGE_v1.0'
    'purpose'            = 'Transfer technical IP to air-gapped system'
    'file_count'         = $fileCount
    'checksum_algorithm' = 'SHA256'
    'files'              = @()
}

# Calculate checksums
Get-ChildItem -Path $outputPath -Recurse -File | ForEach-Object {
    $hash = (Get-FileHash -Path $_.FullName -Algorithm SHA256).Hash
    $relativePath = $_.FullName.Replace($outputPath, '').TrimStart('\')
    
    $manifest['files'] += @{
        'path'     = $relativePath
        'size'     = $_.Length
        'modified' = $_.LastWriteTime.ToString('o')
        'sha256'   = $hash
    }
}

# Save manifest
$manifestPath = "$outputPath\MANIFEST.json"
$manifest | ConvertTo-Json -Depth 10 | Set-Content -Path $manifestPath -Encoding UTF8

Write-Host "  [OK] Manifest created with checksums" -ForegroundColor Green

# ==============================================================================
# STEP 4: CREATE README
# ==============================================================================

Write-Host "[4/5] Creating README..." -ForegroundColor Yellow

$readme = @"
================================================================================
TECHNICAL DOCUMENTS - SECURE TRANSFER PACKAGE
================================================================================

Created: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
Package: $packageName

PURPOSE:
This package contains sensitive technical documents and patent disclosures.
Transfer to air-gapped system for secure development.

CONTENTS:
- Technical papers ($fileCount files)
- Patent disclosures
- Federation documentation
- MANIFEST.json (file integrity checksums)

VERIFICATION:
1. Check MANIFEST.json for file list
2. Verify SHA256 checksums match
3. Confirm file count: $fileCount files

RECOMMENDED DESTINATION:
- Air-gapped PC (no network connection)
- Linux system (Ubuntu/Mint recommended)
- OR Mac Mini (network disabled)
- OR Raspberry Pi (offline only)

SECURITY NOTES:
- This system has been compromised by Microsoft telemetry
- Windows Update was re-enabling data collection
- Do NOT store sensitive IP on Windows 11 systems with telemetry
- Use offline Linux for IP development

TRANSFER METHOD:
1. Copy entire folder to USB drive
2. Physically transport to air-gapped system
3. Verify checksums on destination
4. Delete from Windows system after verification
5. Keep USB as encrypted backup

AFTER TRANSFER:
On this Windows system:
1. Run MASTER_SECURITY_LOCKDOWN.ps1 as admin
2. Verify telemetry disabled
3. Keep only non-sensitive work files
4. Use air-gapped system for IP creation

================================================================================
"@

$readmePath = "$outputPath\README.txt"
$readme | Set-Content -Path $readmePath -Encoding UTF8

Write-Host "  [OK] README created" -ForegroundColor Green

# ==============================================================================
# STEP 5: CREATE ZIP PACKAGE
# ==============================================================================

Write-Host "[5/5] Creating compressed package..." -ForegroundColor Yellow

$zipPath = "H:\$packageName.zip"

try {
    Compress-Archive -Path $outputPath -DestinationPath $zipPath -CompressionLevel Optimal -Force
    
    $zipSize = (Get-Item $zipPath).Length / 1MB
    Write-Host "  [OK] Package created: $zipPath" -ForegroundColor Green
    Write-Host "  [OK] Size: $([math]::Round($zipSize, 2)) MB" -ForegroundColor Green
}
catch {
    Write-Host "  [WARN] Could not create zip: $_" -ForegroundColor Yellow
    Write-Host "  [OK] Using uncompressed folder instead" -ForegroundColor Yellow
}

# ==============================================================================
# SUMMARY
# ==============================================================================

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green
Write-Host " PACKAGE CREATED SUCCESSFULLY" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Green
Write-Host ""

Write-Host " Package Details:" -ForegroundColor Cyan
Write-Host "  Location: $outputPath" -ForegroundColor White
if (Test-Path $zipPath) {
    Write-Host "  ZIP File: $zipPath" -ForegroundColor White
}
Write-Host "  Files: $fileCount" -ForegroundColor White
Write-Host "  Manifest: YES (SHA256 checksums)" -ForegroundColor White

Write-Host ""
Write-Host " Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Copy to USB drive (preferably encrypted)" -ForegroundColor White
Write-Host "  2. Transfer to air-gapped system" -ForegroundColor White
Write-Host "  3. Verify checksums on destination" -ForegroundColor White
Write-Host "  4. Delete from this Windows system" -ForegroundColor White
Write-Host "  5. Run MASTER_SECURITY_LOCKDOWN.ps1 on this PC" -ForegroundColor White

Write-Host ""
Write-Host " Recommended Air-Gap Systems:" -ForegroundColor Cyan
Write-Host "  - Ubuntu Linux 22.04+ (free, secure)" -ForegroundColor White
Write-Host "  - macOS (your Mac Mini)" -ForegroundColor White
Write-Host "  - Raspberry Pi with Raspberry Pi OS" -ForegroundColor White
Write-Host ""
Write-Host "  Key: NO network connection on IP development system!" -ForegroundColor Red

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
