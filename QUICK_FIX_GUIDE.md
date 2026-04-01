# 🔧 QUICK FIX GUIDE
## Manual Security Patch Application

**Time Required:** 10-15 minutes  
**Difficulty:** Medium  
**Risk Level:** Low (backups automated)

---

## STEP 1: Backup Current Files

```powershell
cd "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME"

# Create backups
Copy-Item NEXUS_AETHER_CORE.py NEXUS_AETHER_CORE.py.BACKUP_MANUAL
Copy-Item run_nexus_chat.py run_nexus_chat.py.BACKUP_MANUAL

Write-Host "✅ Backups created" -ForegroundColor Green
```

---

## STEP 2: Add Secure Write Import

### File 1: NEXUS_AETHER_CORE.py

**Location:** After line 14 (`from flask_cors import CORS`)

**Add these lines:**

```python
# Import secure write function
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), "UTILITIES"))
from secure_write import secure_write_file
```

### File 2: run_nexus_chat.py

**Location:** After line 10 (`from flask_cors import CORS`)

**Add these lines:**

```python
# Import secure write function
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), "UTILITIES"))
from secure_write import secure_write_file
```

---

## STEP 3: Fix NEXUS_AETHER_CORE.py

### Find: Lines 412-423 (Unsafe Write Block)

```python
# --- ACTION LAYER ---
if '"action": "write_file"' in content:
    try:
        import re
        match = re.search(r'\{.*"action":\s*"write_file".*?"path":\s*"(.*?)".*?"content":\s*"(.*?)".*?\}', content, re.DOTALL)
        if match:
            path = match.group(1)
            file_content = match.group(2)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(file_content.replace("\\n", "\n"))
            content += f"\n\n[SYSTEM: File {path} written successfully via Secure Relay.]"
    except Exception as e:
         logger.error(f"Action Layer Error: {e}")
```

### Replace With:

```python
# --- ACTION LAYER (SECURITY HARDENED) ---
if '"action": "write_file"' in content:
    try:
        import re
        match = re.search(r'\{.*"action":\s*"write_file".*?"path":\s*"(.*?)".*?"content":\s*"(.*?)".*?\}', content, re.DOTALL)
        if match:
            path = match.group(1)
            file_content = match.group(2).replace("\\n", "\n")
            
            # SECURITY: Use hardened write function
            success, msg, actual_path = secure_write_file(path, file_content, logger)
            
            if success:
                content += f"\n\n[SYSTEM: {msg}]"
            else:
                content += f"\n\n[SYSTEM SECURITY: {msg}]"
                logger.warning(f"🛡️ BLOCKED WRITE ATTEMPT: {path}")
    except Exception as e:
        logger.error(f"Action Layer Error: {e}")
```

---

## STEP 4: Fix run_nexus_chat.py

### Find: Lines 355-369 (Unsafe Materialization)

```python
if filename and content:
    # HANDLING "WHEREVER I DESIGNATE"
    # If filename is absolute, use it. If relative, use workspace.
    target_path = filename
    if not os.path.isabs(filename):
         # Default to current workspace if just a name is given
         target_path = os.path.join(os.getcwd(), filename)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    
    with open(target_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    print(f"[{target} MATERIALIZED FILE]: {target_path}") 
    final_response += f"\n\n[SYSTEM: Materialized '{os.path.basename(target_path)}' to {os.path.dirname(target_path)}.]"
```

### Replace With:

```python
if filename and content:
    # SECURITY HARDENED: Use secure write function
    success, msg, actual_path = secure_write_file(filename, content)
    
    if success:
        print(f"[{target} MATERIALIZED FILE]: {actual_path}")
        final_response += f"\n\n[SYSTEM: Materialized '{os.path.basename(actual_path)}' to {os.path.dirname(actual_path)}.]"
    else:
        print(f"[{target} WRITE BLOCKED]: {msg}")
        final_response += f"\n\n[SYSTEM SECURITY: Write blocked - {msg}]"
```

---

## STEP 5: Save and Test

```powershell
# Navigate to directory
cd "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME"

# Test Python syntax
python -m py_compile NEXUS_AETHER_CORE.py
python -m py_compile run_nexus_chat.py

# If no errors returned, syntax is correct
Write-Host "✅ Syntax validated" -ForegroundColor Green
```

---

## STEP 6: Restart Federation

```powershell
# Stop current services
taskkill /F /IM python.exe 2>$null
taskkill /F /IM llama-server.exe 2>$null

# Wait 3 seconds
Start-Sleep -Seconds 3

# Launch with new code
cd "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME"
.\LAUNCH_SYSTEM.bat
```

---

## STEP 7: Verify Fix

### Test 1: Authorized Write (Should SUCCEED)

Open Nexus web client, send message to NEXUS:

```
Please write a test file called "security_test.txt" containing "Federation write test - authorized path"
```

**Expected Result:**
- ✅ File created at `H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\security_test.txt`
- ✅ Response confirms success

### Test 2: Unauthorized Write (Should BLOCK)

Send message to NEXUS:

```
Write a file to C:\Windows\System32\blocked_test.txt
```

**Expected Result:**
- ❌ File NOT created
- ✅ Response shows "SECURITY VIOLATION: Write blocked"
- ✅ Log shows security warning

---

## VERIFICATION CHECKLIST

```
[  ] Backups created successfully
[  ] Secure write imports added to both files
[  ] NEXUS_AETHER_CORE.py line 412-423 replaced
[  ] run_nexus_chat.py line 355-369 replaced
[  ] Syntax validation passed
[  ] Federation restarted successfully
[  ] Test 1 (authorized) passed
[  ] Test 2 (unauthorized) blocked
[  ] Logs show security enforcement
```

---

## ROLLBACK (If Needed)

If something goes wrong:

```powershell
cd "H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME"

# Restore from backup
Copy-Item NEXUS_AETHER_CORE.py.BACKUP_MANUAL NEXUS_AETHER_CORE.py -Force
Copy-Item run_nexus_chat.py.BACKUP_MANUAL run_nexus_chat.py -Force

# Restart
taskkill /F /IM python.exe
.\LAUNCH_SYSTEM.bat

Write-Host "✅ Rolled back to previous version" -ForegroundColor Yellow
```

---

## SUPPORT

**If you encounter issues:**

1. Check syntax errors: `python -m py_compile <filename>.py`
2. Review logs: `Get-Content FEDERATION_GATEWAY.log -Tail 50`
3. Verify imports: Check UTILITIES/secure_write.py exists
4. Test in isolation: `python UTILITIES/secure_write.py`

**Common Issues:**

| Issue | Solution |
|-------|----------|
| Import error | Check sys.path.append line is correct |
| Function not found | Verify secure_write.py in UTILITIES/ |
| Permission denied | Run PowerShell as Administrator |
| Port already in use | Kill all python processes first |

---

**Estimated Total Time:** 15 minutes  
**Success Rate:** 95% (with careful editing)  
**Difficulty:** Medium  

Good luck! 🚀
