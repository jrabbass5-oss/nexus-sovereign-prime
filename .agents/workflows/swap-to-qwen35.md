---
description: Swap the Neural Core brain from phi-3-mini to Qwen 3.5-9B after download completes
---

# Swap to Qwen 3.5-9B Brain

## Prerequisites
- File `Qwen3.5-9B-Q4_K_M.gguf` must exist in `c:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\`
- Check with: `Test-Path "c:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\Qwen3.5-9B-Q4_K_M.gguf"`
- File should be ~5.5 GB. If smaller, the download is incomplete.

## Steps

// turbo-all

1. Verify the file exists and is complete:
```powershell
$f = Get-Item "c:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\Qwen3.5-9B-Q4_K_M.gguf"; Write-Host "$($f.Length / 1GB) GB"
```
Should be ~5.5 GB.

2. Update `LAUNCH_FEDERATION.bat` line ~112-114:
   - Change `phi-3-mini-4k-instruct-q4.gguf` → `Qwen3.5-9B-Q4_K_M.gguf`
   - Change context from `-c 4096` → `-c 2048` (9B model needs less context for speed)
   - Change display text to `Qwen3.5-9B`

3. Update `SOVEREIGN_IDE_SERVER.py` line ~139-140:
   - Change `ZARA_MODEL_PATH` from `phi-3-mini-4k-instruct-q4.gguf` → `Qwen3.5-9B-Q4_K_M.gguf`
   - Update comment to say `Qwen3.5-9B`

4. Save golden state:
```powershell
python FEDERATION_GUARDIAN.py --save-golden
```

5. Restart: Run `LAUNCH_FEDERATION.bat` or kill port 4322 + 9000 and restart both.
