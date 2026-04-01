# C:\IRIS_Agents\ - Complete Index

**Status:** ✅ **PRODUCTION READY**  
**Last Updated:** December 14, 2025  
**All Agents:** Operational and Centralized  

---

## 📂 Directory Contents

### 🚀 Launch & Control

| File | Purpose | Type |
|------|---------|------|
| **RUN_ALL_AGENTS.bat** | Master launcher (batch) | .bat |
| **RUN_ALL_AGENTS.ps1** | Master launcher (PowerShell) | .ps1 |
| **VERIFY_AGENTS.py** | Pre-flight verification | .py |

### 🧠 Core Agents

| File | Purpose | Type | Status |
|------|---------|------|--------|
| **start_sage.py** | SAGE initialization | .py | ✅ Ready |
| **sage_server.py** | Core SAGE engine | .py | ✅ Ready |

### 🤖 LM Studio Integration

| File | Purpose | Type | Status |
|------|---------|------|--------|
| **lm_studio_integration.py** | Local model API handler | .py | ✅ Ready |
| **lm_studio_test.py** | System verification | .py | ✅ Ready |
| **lm_studio_config.json** | Configuration (3 models) | .json | ✅ Ready |
| **launch_lm_studio.bat** | LM Studio launcher | .bat | ✅ Ready |

### 📖 Documentation

| File | Purpose | Type | Status |
|------|---------|------|--------|
| **README.md** | Complete user guide | .md | ✅ Complete |
| **DEPLOYMENT_STATUS.md** | Deployment summary | .md | ✅ Complete |
| **MIGRATION_COMPLETE.md** | Migration status | .md | ✅ Complete |

### 🔧 Plugins & Extensions

| Directory | Purpose | Items |
|-----------|---------|-------|
| **ezra_vscode_plugin/** | VS Code integration | 19 files |

---

## 🎯 Quick Start Guide

### Method 1: Automatic (Recommended)
```bash
cd C:\IRIS_Agents
RUN_ALL_AGENTS.bat
```
**Starts:** SAGE + LM Studio + Verification  
**Time:** ~30 seconds  
**Result:** All systems operational

### Method 2: PowerShell
```powershell
cd C:\IRIS_Agents
.\RUN_ALL_AGENTS.ps1
```
**Same as Method 1, different launcher**

### Method 3: Manual Control
```bash
cd C:\IRIS_Agents
python start_sage.py           # Terminal 1
call launch_lm_studio.bat      # Terminal 2
python lm_studio_test.py       # Terminal 3
```
**For advanced users who want individual control**

---

## ✅ Verification Checklist

- [ ] Navigate to: `cd C:\IRIS_Agents`
- [ ] Run verification: `python VERIFY_AGENTS.py`
- [ ] Check SAGE: `curl http://localhost:5000/health`
- [ ] Check LM Studio: `curl http://localhost:1234/v1/models`
- [ ] Full test: `python lm_studio_test.py`

---

## 🔌 System Ports

| Component | Port | URL |
|-----------|------|-----|
| SAGE Server | 5000 | http://localhost:5000 |
| LM Studio API | 1234 | http://localhost:1234/v1 |
| Chat Endpoint | 5000 | http://localhost:5000/api/chat |

---

## 📊 Deployment Statistics

```
Total Files:        13
Total Size:         ~35 MB (code)
Model Size:         23.63 GB (3 GGUF models)
Setup Time:         5 minutes
Startup Time:       30 seconds
Security Level:     TIER 1 Certified
Production Ready:   ✅ YES
```

---

## 🛠️ Configuration

### Default Configuration (lm_studio_config.json)

```json
{
  "lm_studio": {
    "enabled": true,
    "api_endpoint": "http://localhost:1234/v1",
    "primary_models": [
      "gpt-oss-20b",
      "ministral-14b",
      "deepseek-8b"
    ]
  },
  "rate_limiting": {
    "enabled": true,
    "requests_per_minute": 100
  }
}
```

### Models Available

1. **GPT-OSS-20B** (11.28 GB)
   - Performance: 8 tok/s (GPU), 0.5 tok/s (CPU)
   - Recommended for: Complex reasoning

2. **Ministral-3-14B** (7.67 GB)
   - Performance: 12 tok/s (GPU), 1 tok/s (CPU)
   - Recommended for: Balanced tasks

3. **DeepSeek-8B** (4.68 GB)
   - Performance: 15 tok/s (GPU), 2 tok/s (CPU)
   - Recommended for: Fast responses

---

## 📚 Documentation Guide

| Document | Purpose | Read When |
|----------|---------|-----------|
| **README.md** | Complete reference | First time setup |
| **DEPLOYMENT_STATUS.md** | Technical details | Need system info |
| **MIGRATION_COMPLETE.md** | Migration summary | Verify deployment |

---

## 🔐 Security Features

- ✅ TIER 1 Security Framework
- ✅ HMAC-SHA256 Request Signing
- ✅ Rate Limiting (100 req/min)
- ✅ Input Validation
- ✅ Local-First Architecture
- ✅ 4-Tier Fallback Chain

---

## 🆘 Troubleshooting

### Problem: Port Already in Use
```powershell
Get-Process python | Stop-Process -Force
Start-Sleep -Seconds 5
cd C:\IRIS_Agents
RUN_ALL_AGENTS.bat
```

### Problem: LM Studio Not Responding
```bash
cd C:\IRIS_Agents
call launch_lm_studio.bat
timeout /t 10
python lm_studio_test.py
```

### Problem: Models Not Found
1. Open LM Studio GUI
2. Search for required models
3. Download and verify installation
4. Restart system: `RUN_ALL_AGENTS.bat`

---

## 📈 Performance Benchmarks

| Task | Time | Notes |
|------|------|-------|
| System Startup | 30s | All agents |
| First Query | 2-5s | Model loading |
| Avg Query | 0.5-2s | Depends on model |
| Config Load | <100ms | Instant |

---

## 🔄 Daily Operations

### Start System
```bash
cd C:\IRIS_Agents
RUN_ALL_AGENTS.bat
```

### Monitor Logs
```bash
Get-Content -Path C:\IRIS_Agents\iris_agents.log -Wait
```

### Stop System
```bash
# Graceful: Ctrl+C in each terminal
# Force: Get-Process python | Stop-Process -Force
```

### Verify Health
```bash
curl http://localhost:5000/health
curl http://localhost:1234/v1/models
```

---

## 📞 Support Resources

- **Setup Issues:** See README.md
- **Config Issues:** See lm_studio_config.json
- **Performance:** See DEPLOYMENT_STATUS.md
- **Security:** See TIER 1 documentation

---

## ✨ Key Features

✅ **Centralized** - All agents in one location  
✅ **Automated** - One-click startup with launchers  
✅ **Verified** - Built-in verification script  
✅ **Documented** - Complete inline documentation  
✅ **Secure** - TIER 1 security framework  
✅ **Fast** - 30-second startup time  
✅ **Scalable** - Federation-ready architecture  
✅ **Monitored** - Comprehensive logging  

---

## 🎓 Learning Path

1. **New Users:** Start with Quick Start section above
2. **Setup Phase:** Follow README.md step-by-step
3. **Verification:** Run VERIFY_AGENTS.py
4. **Operation:** Use RUN_ALL_AGENTS.bat daily
5. **Advanced:** Read DEPLOYMENT_STATUS.md for details

---

## 📋 Checklist for Operation

- [ ] All files present in C:\IRIS_Agents\
- [ ] RUN_ALL_AGENTS.bat executable
- [ ] Python 3.8+ installed and in PATH
- [ ] Flask, requests, numpy available (pip install)
- [ ] Ports 5000 and 1234 free
- [ ] 16+ GB RAM available
- [ ] 50+ GB disk space free
- [ ] Verification passes: `python VERIFY_AGENTS.py`

---

**Status:** 🟢 **READY FOR PRODUCTION USE**

**Launch:** `cd C:\IRIS_Agents && RUN_ALL_AGENTS.bat`  
**Verify:** `cd C:\IRIS_Agents && python VERIFY_AGENTS.py`  
**Learn:** Read `C:\IRIS_Agents\README.md`

---

*IRIS Agent Hub - Centralized Deployment v1.0*  
*Deployed: December 14, 2025*  
*All Systems Operational ✅*
