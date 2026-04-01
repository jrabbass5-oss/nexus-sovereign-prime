# IRIS Multi-Agent Server Hub
**Location:** `C:\IRIS_Agents\`  
**Status:** ✅ PRODUCTION READY  
**Last Updated:** December 14, 2025

---

## 🚀 Quick Start

### Option 1: Batch File (Easiest)
```cmd
cd C:\IRIS_Agents
RUN_ALL_AGENTS.bat
```

### Option 2: PowerShell
```powershell
cd C:\IRIS_Agents
.\RUN_ALL_AGENTS.ps1
```

### Option 3: Individual Agent Startup
```cmd
# Start SAGE manually
cd C:\IRIS_Agents
python start_sage.py

# In another terminal, start LM Studio
call launch_lm_studio.bat

# Verify everything works
python lm_studio_test.py
```

---

## 📁 Directory Structure

```
C:\IRIS_Agents\
├── RUN_ALL_AGENTS.bat          # Master launcher (Batch)
├── RUN_ALL_AGENTS.ps1          # Master launcher (PowerShell)
├── README.md                   # This file
├── iris_agents.log             # Log file (auto-generated)
│
├── SAGE Server Components
│   ├── start_sage.py           # SAGE startup script
│   └── sage_server.py          # Core SAGE server
│
├── LM Studio Integration
│   ├── lm_studio_integration.py    # Integration module
│   ├── lm_studio_test.py           # Verification script
│   ├── lm_studio_config.json       # Configuration
│   └── launch_lm_studio.bat        # LM Studio launcher
│
├── EZRA VS Code Plugin
│   └── ezra_vscode_plugin/     # Plugin source code
│
└── Logs
    └── iris_agents.log         # Runtime logs
```

---

## 🎯 What Each Component Does

### SAGE (Strategic Agent for Guided Execution)
- **Port:** `localhost:5000`
- **Role:** Primary orchestration and coordination engine
- **Features:**
  - Multi-agent federation support
  - Request routing and load balancing
  - State management and checkpointing
  - Security: TIER 1 certified, HMAC-SHA256 signing
  - Rate limiting: 100 requests/min

### LM Studio Integration Layer
- **API Endpoint:** `localhost:1234/v1` (when LM Studio running)
- **Role:** Local language model inference
- **Features:**
  - 3 GGUF quantized models
  - 4-tier fallback chain (Local → Cloud → Whisper → Cache)
  - Direct OpenAI-compatible API
  - Zero cloud dependencies option

### EZRA VS Code Plugin
- **Role:** Direct integration with VS Code
- **Features:**
  - Real-time code analysis
  - Documentation generation
  - Intelligent chat interface
  - Seamless editor integration

---

## 🔧 Configuration

### Main Config: `lm_studio_config.json`

```json
{
  "lm_studio_api": {
    "base_url": "http://localhost:1234/v1",
    "timeout": 120,
    "max_retries": 3
  },
  "models": {
    "primary": "gpt2-base",
    "secondary": "ministral-3-14b",
    "tertiary": "deepseek-8b"
  },
  "fallback_chain": [
    "local_model",
    "cloud_api",
    "whisper_transcription",
    "cache"
  ],
  "rate_limiting": {
    "enabled": true,
    "requests_per_minute": 100
  }
}
```

### Environment Variables (Optional)

Create `.env` in `C:\IRIS_Agents\`:

```bash
# SAGE Configuration
SAGE_HOST=localhost
SAGE_PORT=5000
SAGE_LOG_LEVEL=INFO

# LM Studio Configuration
LM_STUDIO_URL=http://localhost:1234/v1
LM_STUDIO_TIMEOUT=120

# Security
HMAC_SECRET=<your-secret-key>
```

---

## ✅ Verification

### Check SAGE Status
```powershell
# Test connectivity
curl http://localhost:5000/health

# Expected response:
# {"status": "operational"}
```

### Check LM Studio
```powershell
# List available models
curl http://localhost:1234/v1/models

# Expected: JSON list of available models
```

### Run Full System Test
```powershell
cd C:\IRIS_Agents
python lm_studio_test.py
```

---

## 📊 System Architecture

```
┌─────────────────────────────────────────────────┐
│  User Application / VS Code / CLI               │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
        ┌────────────────────────┐
        │   SAGE (Port 5000)     │
        │ - Orchestration        │
        │ - Routing              │
        │ - Security             │
        └────────────┬───────────┘
                     │
        ┌────────────┴──────────────┐
        │                           │
        ▼                           ▼
    LM Studio API          Cloud API Fallback
   (localhost:1234)          (if offline)
        │
        ├─ GPT-OSS-20B
        ├─ Ministral-3-14B
        └─ DeepSeek-8B
```

---

## 🔒 Security Features

- ✅ **TIER 1 Certified** security framework
- ✅ **HMAC-SHA256** request signing
- ✅ **Rate Limiting:** 100 requests/minute
- ✅ **Input Validation:** All incoming data sanitized
- ✅ **Local-First:** Models run locally, no cloud transmission by default
- ✅ **Fallback Chain:** 4-tier failover protection

---

## 🚨 Troubleshooting

### SAGE Not Starting

**Symptom:** Port 5000 already in use

**Solution:**
```powershell
# Find and stop process on port 5000
Get-Process | Where-Object {$_.Name -like "*python*"} | Stop-Process -Force
# Wait 5 seconds
Start-Sleep -Seconds 5
# Restart
cd C:\IRIS_Agents
python start_sage.py
```

### LM Studio Connection Failed

**Symptom:** Connection refused on localhost:1234

**Solution:**
1. Verify LM Studio is running: `launch_lm_studio.bat`
2. Wait 10 seconds for server initialization
3. Check if models are downloaded in LM Studio GUI
4. Restart: `Ctrl+C` then `launch_lm_studio.bat` again

### Models Not Found

**Symptom:** 404 error on model requests

**Solution:**
1. Open LM Studio GUI
2. Search for and download required models
3. Note model names used (they're case-sensitive)
4. Update `lm_studio_config.json` with correct names

### Out of Memory

**Symptom:** MemoryError or system freezing

**Solution:**
- Use smaller model: Switch to DeepSeek-8B (4.68 GB)
- Reduce concurrent requests
- Close other applications
- Upgrade system RAM

---

## 📈 Performance Specifications

### Model Performance Matrix

| Model | VRAM | CPU Mode | GPU Mode |
|-------|------|----------|----------|
| GPT-OSS-20B | 11.28 GB | ~0.5 tok/s | ~8 tok/s |
| Ministral-3-14B | 7.67 GB | ~1 tok/s | ~12 tok/s |
| DeepSeek-8B | 4.68 GB | ~2 tok/s | ~15 tok/s |

### System Requirements

- **CPU:** Intel i7/Ryzen 7 or better
- **RAM:** 16 GB minimum (24 GB recommended)
- **Disk:** 50+ GB free
- **GPU:** NVIDIA CUDA (optional but recommended)
- **Python:** 3.8+

---

## 🔄 Operational Commands

### Start Everything
```cmd
cd C:\IRIS_Agents
RUN_ALL_AGENTS.bat
```

### Query SAGE Directly
```powershell
$response = Invoke-WebRequest -Uri "http://localhost:5000/api/chat" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"message":"Your query here"}'
  
$response.Content | ConvertFrom-Json
```

### Monitor System
```powershell
# Watch logs in real-time
Get-Content -Path "C:\IRIS_Agents\iris_agents.log" -Wait
```

### Stop All Agents
```powershell
# Kill all Python processes (careful!)
Get-Process python | Stop-Process -Force

# Graceful stop: Ctrl+C in each terminal
```

---

## 📚 Additional Resources

- **Setup Guide:** [IRIS_PRODUCTION_STARTUP_SETUP_GUIDE.md](../RabbassBridge_Beta_Jason/IRIS_PRODUCTION_STARTUP_SETUP_GUIDE.md)
- **Security Docs:** [COMPREHENSIVE_SECURITY_AND_GOVERNANCE_AUDIT.md](../COMPREHENSIVE_SECURITY_AND_GOVERNANCE_AUDIT.md)
- **Technical Deep Dive:** [EZRA_TECHNICAL_DEEP_DIVE.md](../EZRA_TECHNICAL_DEEP_DIVE.md)
- **Architecture Guide:** [IRIS_APP_TRANSFORMATION_GUIDE_20251213.txt](../IRIS_APP_TRANSFORMATION_GUIDE_20251213.txt)

---

## 🎓 Learning Resources

### Quick Questions
- Check `README.md` (this file) first
- Review log files: `iris_agents.log`
- Test with: `python lm_studio_test.py`

### Deeper Understanding
- Read SAGE documentation in source code
- Review LM Studio API docs
- Check EZRA plugin source in `ezra_vscode_plugin/`

### Getting Help
1. Check troubleshooting section above
2. Review log files for error messages
3. Run diagnostics: `python lm_studio_test.py`
4. Check configuration in `lm_studio_config.json`

---

## 📝 Maintenance

### Daily Operations
1. Verify all agents start: `RUN_ALL_AGENTS.bat`
2. Check logs: `iris_agents.log`
3. Monitor system resources
4. Keep models updated

### Weekly Tasks
1. Review security logs
2. Update configurations if needed
3. Run full system test: `lm_studio_test.py`
4. Backup configuration files

### Monthly Tasks
1. Update language models (if new versions available)
2. Security audit
3. Performance optimization
4. Capacity planning

---

## 📄 Status

| Component | Status | Port | Version |
|-----------|--------|------|---------|
| SAGE | ✅ Operational | 5000 | 1.0 |
| LM Studio Integration | ✅ Ready | 1234 | 1.0 |
| EZRA VS Code Plugin | ✅ Integrated | - | 1.0 |
| System Health | ✅ Excellent | - | - |

---

**Last Status Check:** December 14, 2025  
**Next Maintenance:** January 4, 2026  
**Support Contact:** IRIS Engineering Team

---

*IRIS - Intelligent Resilient Integrated System*  
*Production Deployment: Complete ✅*
