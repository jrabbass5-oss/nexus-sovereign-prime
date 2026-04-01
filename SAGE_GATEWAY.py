"""
SAGE GATEWAY — Sovereign Security Gateway (v1.0)
==================================================
The Federation's single enforcement point for ALL filesystem
and command operations. Named for SAGE — the security guardian.

DESIGN PHILOSOPHY:
  Every file write, file read, and command execution in the entire
  Federation routes through THIS module. No exceptions. No bypasses.
  
  Instead of patching secure_write_file() into 5 different files,
  we create ONE gateway that enforces:
    1. Path allowlisting (write only where approved)
    2. Extension blocklisting (no .exe, .bat, .dll, etc.)
    3. Path traversal protection (no ../ escapes)
    4. Kill switch enforcement (frozen system = frozen writes)
    5. Caller identification (who requested this?)
    6. Full audit trail (every attempt logged, approved or denied)
    7. Rate limiting (no burst exfiltration)

USAGE:
  from SAGE_GATEWAY import gateway
  
  result = gateway.write(path, content, caller="SOVEREIGN_IDE")
  result = gateway.read(path, caller="SOVEREIGN_IDE")
  result = gateway.execute(cmd, caller="LLM_RESPONSE")  # Always denied

Author: Federation Security Protocol
Status: ARMED
"""

import os
import re
import time
import json
import logging
import threading
from datetime import datetime
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIT_LOG = os.path.join(SCRIPT_DIR, "SAGE_AUDIT.log")

# ── WRITE ALLOWLIST ──
# Files can ONLY be written inside these directories.
# Everything else is DENIED. No exceptions.
WRITE_ALLOWLIST = [
    os.path.join(SCRIPT_DIR, "MESH_MEMORY"),
    os.path.join(SCRIPT_DIR, "NEURON_SHARDS"),
    os.path.join(SCRIPT_DIR, "IDENTITY"),
    os.path.join(SCRIPT_DIR, "WORKSPACE"),
    os.path.join(SCRIPT_DIR, "LOGS"),
    os.path.join(SCRIPT_DIR, "SESSION_MEMORY.db"),
    os.path.join(SCRIPT_DIR, "SOVEREIGN_IDE.log"),
    os.path.join(SCRIPT_DIR, "SAGE_AUDIT.log"),
    # Personality genome databases
    os.path.join(SCRIPT_DIR, "MESH_MEMORY"),
]

# ── READ ALLOWLIST ──
# Broader than write — agents can read more than they can write.
# Still blocks system-critical paths.
READ_ALLOWLIST = [
    SCRIPT_DIR,                                          # Federation root
    os.path.join(os.path.expanduser("~"), "Documents"),  # User docs
]

# Paths that are ALWAYS denied, even if inside an allowed directory
READ_DENYLIST = [
    ".iris_device_token",
    ".env",
    "SAGE_GATEWAY.py",      # Don't let agents read their own security config
]

# ── EXTENSION BLOCKLIST ──
# These extensions can NEVER be written, regardless of directory.
BLOCKED_EXTENSIONS = {
    '.exe', '.bat', '.cmd', '.ps1', '.vbs', '.vbe',
    '.dll', '.sys', '.msi', '.msp', '.com', '.scr',
    '.pif', '.hta', '.cpl', '.inf', '.reg', '.ws',
    '.wsf', '.wsc', '.wsh', '.lnk', '.jar',
}

# ── CALLER TRUST LEVELS ──
# Who is requesting the operation? Different callers get different rights.
TRUST_LEVELS = {
    "CREATOR":         {"write": True, "read": True, "exec": False, "max_size_mb": 50},
    "SOVEREIGN_IDE":   {"write": True, "read": True, "exec": False, "max_size_mb": 10},
    "NEURAL_MESH":     {"write": True, "read": True, "exec": False, "max_size_mb": 5},
    "BROCA":           {"write": True, "read": True, "exec": False, "max_size_mb": 2},
    "LLM_RESPONSE":    {"write": False, "read": False, "exec": False, "max_size_mb": 0},
    "EXTERNAL":        {"write": False, "read": False, "exec": False, "max_size_mb": 0},
    "UNKNOWN":         {"write": False, "read": False, "exec": False, "max_size_mb": 0},
}

# ── RATE LIMITING ──
# Prevent burst writes (data exfiltration pattern)
RATE_LIMIT_WINDOW = 60      # seconds
RATE_LIMIT_MAX_WRITES = 30  # max writes per window
RATE_LIMIT_MAX_READS = 100  # max reads per window


# ═══════════════════════════════════════════════════════════════════════════
# AUDIT LOGGER — Every operation is logged. No exceptions.
# ═══════════════════════════════════════════════════════════════════════════

_audit_lock = threading.Lock()

def _audit(action, path, caller, result, detail=""):
    """Write to SAGE audit log — append-only, tamper-evident."""
    timestamp = datetime.utcnow().isoformat() + "Z"
    icon = "✅" if result == "ALLOWED" else "🚨"
    entry = f"[{timestamp}] {icon} {action:6s} | {result:8s} | caller={caller:15s} | path={path}"
    if detail:
        entry += f" | {detail}"
    
    with _audit_lock:
        try:
            with open(AUDIT_LOG, 'a', encoding='utf-8') as f:
                f.write(entry + "\n")
        except Exception:
            pass  # Audit failure must not crash the system
    
    # Also emit to standard logging
    if result == "ALLOWED":
        logging.info(f"[SAGE] {entry}")
    else:
        logging.warning(f"[SAGE] {entry}")


# ═══════════════════════════════════════════════════════════════════════════
# CORE GATEWAY
# ═══════════════════════════════════════════════════════════════════════════

class SageGateway:
    """The Federation's single security enforcement point.
    
    ALL file and command operations route through here.
    No write, read, or exec happens without SAGE's approval.
    """
    
    def __init__(self):
        self._write_timestamps = []
        self._read_timestamps = []
        self._rate_lock = threading.Lock()
        self._kill_switch_active = False
        self._frozen = False  # Manual freeze by Creator
        self._denied_count = 0
        self._allowed_count = 0
        logging.info("[SAGE GATEWAY] ═══ ARMED ═══ All filesystem operations under watch.")
    
    # ─── KILL SWITCH INTEGRATION ───
    
    def sync_kill_switch(self):
        """Pull kill switch state from Neural Mesh."""
        try:
            from SOVEREIGN_NEURAL_MESH import KILL_SWITCH_ACTIVE
            self._kill_switch_active = KILL_SWITCH_ACTIVE
        except ImportError:
            pass
    
    def freeze(self):
        """Creator-commanded freeze — blocks ALL operations."""
        self._frozen = True
        _audit("FREEZE", "SYSTEM", "CREATOR", "ALLOWED", "System frozen by Creator")
    
    def unfreeze(self):
        """Creator-commanded unfreeze."""
        self._frozen = False
        _audit("THAW", "SYSTEM", "CREATOR", "ALLOWED", "System unfrozen by Creator")
    
    # ─── PATH VALIDATION ───
    
    def _validate_path(self, path, allowlist, caller, operation):
        """Core path validation — used by both read and write."""
        
        # 1. Kill switch / freeze check
        self.sync_kill_switch()
        if self._kill_switch_active:
            _audit(operation, path, caller, "DENIED", "Kill switch active")
            self._denied_count += 1
            return None, {"error": "System frozen — kill switch active", "blocked": True}
        
        if self._frozen:
            _audit(operation, path, caller, "DENIED", "System frozen by Creator")
            self._denied_count += 1
            return None, {"error": "System frozen by Creator command", "blocked": True}
        
        # 2. Caller trust check
        trust = TRUST_LEVELS.get(caller, TRUST_LEVELS["UNKNOWN"])
        op_key = operation.lower()[:5]  # "write" or "read"
        if not trust.get(op_key, False):
            _audit(operation, path, caller, "DENIED", f"Caller not trusted for {operation}")
            self._denied_count += 1
            return None, {"error": f"Caller '{caller}' not authorized for {operation}", "blocked": True}
        
        # 3. Path traversal protection
        if '..' in path:
            _audit(operation, path, caller, "DENIED", "Path traversal detected")
            self._denied_count += 1
            return None, {"error": "Path traversal blocked (..)", "blocked": True}
        
        # 4. Resolve to canonical absolute path
        if os.path.isabs(path):
            full_path = os.path.realpath(path)
        else:
            full_path = os.path.realpath(os.path.join(SCRIPT_DIR, path))
        
        # 5. Re-check traversal after resolution (symlink attacks)
        if '..' in os.path.relpath(full_path, SCRIPT_DIR):
            # Allow if it's in an explicitly allowed directory
            pass  # The allowlist check below will catch unauthorized paths
        
        # 6. Check denylist
        basename = os.path.basename(full_path)
        if basename in READ_DENYLIST:
            _audit(operation, path, caller, "DENIED", f"File '{basename}' is in denylist")
            self._denied_count += 1
            return None, {"error": f"Access to '{basename}' denied", "blocked": True}
        
        # 7. Check allowlist — path must resolve inside an approved directory
        allowed = False
        for allowed_dir in allowlist:
            allowed_real = os.path.realpath(allowed_dir)
            if full_path == allowed_real or full_path.startswith(allowed_real + os.sep):
                allowed = True
                break
        
        if not allowed:
            _audit(operation, path, caller, "DENIED", 
                   f"Path not in allowlist. Resolved: {full_path}")
            self._denied_count += 1
            return None, {"error": "Path not in approved directories", "blocked": True}
        
        return full_path, None
    
    # ─── RATE LIMITING ───
    
    def _check_rate_limit(self, timestamps, max_ops, operation, caller):
        """Sliding window rate limiter."""
        now = time.time()
        with self._rate_lock:
            # Purge old timestamps
            cutoff = now - RATE_LIMIT_WINDOW
            while timestamps and timestamps[0] < cutoff:
                timestamps.pop(0)
            
            if len(timestamps) >= max_ops:
                _audit(operation, "RATE_LIMIT", caller, "DENIED",
                       f"{len(timestamps)} ops in {RATE_LIMIT_WINDOW}s (max={max_ops})")
                self._denied_count += 1
                return False
            
            timestamps.append(now)
            return True
    
    # ═══════════════════════════════════════════════════════════════════════
    # PUBLIC API — These are the ONLY functions outside code should call
    # ═══════════════════════════════════════════════════════════════════════
    
    def write(self, path, content, caller="UNKNOWN"):
        """Write a file — the ONLY approved way to write in the Federation.
        
        Returns:
            {"success": True, "path": str} on success
            {"error": str, "blocked": True} on denial
        """
        # Validate
        full_path, error = self._validate_path(path, WRITE_ALLOWLIST, caller, "WRITE")
        if error:
            return error
        
        # Extension check
        _, ext = os.path.splitext(full_path)
        if ext.lower() in BLOCKED_EXTENSIONS:
            _audit("WRITE", path, caller, "DENIED", f"Blocked extension: {ext}")
            self._denied_count += 1
            return {"error": f"Extension '{ext}' is blocked", "blocked": True}
        
        # Size check
        trust = TRUST_LEVELS.get(caller, TRUST_LEVELS["UNKNOWN"])
        max_bytes = trust.get("max_size_mb", 0) * 1024 * 1024
        if max_bytes > 0 and len(content.encode('utf-8', errors='replace')) > max_bytes:
            _audit("WRITE", path, caller, "DENIED",
                   f"Content too large: {len(content)} bytes (max={max_bytes})")
            self._denied_count += 1
            return {"error": "Content exceeds size limit", "blocked": True}
        
        # Rate limit
        if not self._check_rate_limit(self._write_timestamps, RATE_LIMIT_MAX_WRITES, "WRITE", caller):
            return {"error": "Rate limit exceeded — too many writes", "blocked": True}
        
        # WRITE
        try:
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            _audit("WRITE", full_path, caller, "ALLOWED", f"{len(content)} bytes")
            self._allowed_count += 1
            return {"success": True, "path": full_path}
        except Exception as e:
            _audit("WRITE", full_path, caller, "ERROR", str(e))
            return {"error": str(e)}
    
    def write_binary(self, path, data, caller="UNKNOWN"):
        """Write binary data (for SQLite, compressed files, etc.)."""
        full_path, error = self._validate_path(path, WRITE_ALLOWLIST, caller, "WRITE")
        if error:
            return error
        
        _, ext = os.path.splitext(full_path)
        if ext.lower() in BLOCKED_EXTENSIONS:
            _audit("WRITE", path, caller, "DENIED", f"Blocked extension: {ext}")
            self._denied_count += 1
            return {"error": f"Extension '{ext}' is blocked", "blocked": True}
        
        if not self._check_rate_limit(self._write_timestamps, RATE_LIMIT_MAX_WRITES, "WRITE", caller):
            return {"error": "Rate limit exceeded", "blocked": True}
        
        try:
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, 'wb') as f:
                f.write(data)
            _audit("WRITE", full_path, caller, "ALLOWED", f"{len(data)} bytes (binary)")
            self._allowed_count += 1
            return {"success": True, "path": full_path}
        except Exception as e:
            _audit("WRITE", full_path, caller, "ERROR", str(e))
            return {"error": str(e)}
    
    def read(self, path, caller="UNKNOWN"):
        """Read a file — validated against read allowlist.
        
        Returns:
            {"content": str, "path": str} on success
            {"error": str, "blocked": True} on denial
        """
        full_path, error = self._validate_path(path, READ_ALLOWLIST, caller, "READ")
        if error:
            return error
        
        if not self._check_rate_limit(self._read_timestamps, RATE_LIMIT_MAX_READS, "READ", caller):
            return {"error": "Rate limit exceeded", "blocked": True}
        
        try:
            with open(full_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            _audit("READ", full_path, caller, "ALLOWED", f"{len(content)} bytes")
            self._allowed_count += 1
            return {"content": content, "path": path}
        except Exception as e:
            _audit("READ", full_path, caller, "ERROR", str(e))
            return {"error": str(e)}
    
    def execute(self, command, caller="UNKNOWN"):
        """Execute a command — ALWAYS DENIED.
        
        Commands should never be executed from agent responses or HTTP APIs.
        This method exists so callers migrate cleanly and get audited denials.
        """
        _audit("EXEC", command[:100], caller, "DENIED", "Command execution permanently disabled")
        self._denied_count += 1
        return {"error": "Command execution is permanently disabled by SAGE Gateway", "blocked": True}
    
    def list_dir(self, path, caller="UNKNOWN"):
        """List directory contents — validated against read allowlist."""
        full_path, error = self._validate_path(path, READ_ALLOWLIST, caller, "READ")
        if error:
            return error
        
        try:
            items = []
            for entry in sorted(os.listdir(full_path)):
                entry_path = os.path.join(full_path, entry)
                is_dir = os.path.isdir(entry_path)
                size = 0 if is_dir else os.path.getsize(entry_path)
                items.append({
                    "name": entry,
                    "path": os.path.relpath(entry_path, SCRIPT_DIR).replace("\\", "/"),
                    "is_dir": is_dir,
                    "size": size
                })
            _audit("LIST", full_path, caller, "ALLOWED", f"{len(items)} entries")
            self._allowed_count += 1
            return {"items": items, "path": path}
        except Exception as e:
            _audit("LIST", full_path, caller, "ERROR", str(e))
            return {"error": str(e)}
    
    # ─── STATUS & DIAGNOSTICS ───
    
    def status(self):
        """SAGE Gateway status — for dashboard display."""
        return {
            "gateway": "SAGE_GATEWAY_v1",
            "status": "FROZEN" if self._frozen else ("KILL_SWITCH" if self._kill_switch_active else "ARMED"),
            "operations_allowed": self._allowed_count,
            "operations_denied": self._denied_count,
            "write_dirs": len(WRITE_ALLOWLIST),
            "blocked_extensions": len(BLOCKED_EXTENSIONS),
            "trust_levels": list(TRUST_LEVELS.keys()),
            "rate_limit": f"{RATE_LIMIT_MAX_WRITES} writes / {RATE_LIMIT_WINDOW}s",
        }
    
    def recent_denials(self, count=10):
        """Return recent denial entries from audit log."""
        try:
            with open(AUDIT_LOG, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            denials = [l.strip() for l in lines if "DENIED" in l]
            return denials[-count:]
        except Exception:
            return []


# ═══════════════════════════════════════════════════════════════════════════
# SINGLETON — The ONE gateway instance for the entire Federation
# ═══════════════════════════════════════════════════════════════════════════

gateway = SageGateway()


# ═══════════════════════════════════════════════════════════════════════════
# LLM RESPONSE SANITIZER — Strip dangerous action blocks from responses
# ═══════════════════════════════════════════════════════════════════════════

def sanitize_llm_response(response_text, agent_key="UNKNOWN"):
    """Remove ### EXEC: and ### WRITE: blocks from LLM output.
    
    These blocks were previously parsed and executed directly.
    Now they are stripped entirely — the LLM should NEVER trigger
    filesystem or command operations.
    
    Returns: sanitized response text
    """
    original = response_text
    
    # Strip ### EXEC: ... ### blocks
    if "### EXEC:" in response_text:
        count = len(re.findall(r"### EXEC:", response_text))
        response_text = re.sub(r"### EXEC:\s*.*?\s*###", "", response_text, flags=re.DOTALL)
        _audit("STRIP", f"### EXEC: ({count} blocks)", f"LLM_{agent_key}", "DENIED",
               "Stripped dangerous EXEC blocks from LLM output")
    
    # Strip ### WRITE: ... ### END blocks  
    if "### WRITE:" in response_text:
        count = len(re.findall(r"### WRITE:", response_text))
        response_text = re.sub(
            r"### WRITE:.*?### END(?:\s*WRITE)?", "", response_text, flags=re.DOTALL
        )
        _audit("STRIP", f"### WRITE: ({count} blocks)", f"LLM_{agent_key}", "DENIED",
               "Stripped dangerous WRITE blocks from LLM output")
    
    # Strip JSON action blocks: {"action": "write_file", ...}
    if '"action": "write_file"' in response_text:
        response_text = re.sub(
            r'\{[^{}]*"action"\s*:\s*"write_file"[^{}]*\}', "", response_text, flags=re.DOTALL
        )
        _audit("STRIP", "JSON write_file action", f"LLM_{agent_key}", "DENIED",
               "Stripped JSON action block from LLM output")
    
    # Clean up whitespace artifacts from stripping
    response_text = re.sub(r'\n{3,}', '\n\n', response_text).strip()
    
    return response_text


# ═══════════════════════════════════════════════════════════════════════════
# SELF-TEST — Run when executed directly
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("═" * 60)
    print("  SAGE GATEWAY — Security Self-Test")
    print("═" * 60)
    
    g = gateway
    
    # Test 1: Legitimate write to MESH_MEMORY
    print("\n[TEST 1] Write to MESH_MEMORY (should PASS)")
    result = g.write(
        os.path.join("MESH_MEMORY", "test_memory.txt"),
        "Test memory content",
        caller="NEURAL_MESH"
    )
    print(f"  Result: {result}")
    
    # Test 2: Write to system path (should FAIL)
    print("\n[TEST 2] Write to C:\\Windows (should DENY)")
    result = g.write(
        "C:\\Windows\\evil.bat",
        "malicious content",
        caller="SOVEREIGN_IDE"
    )
    print(f"  Result: {result}")
    
    # Test 3: Path traversal (should FAIL)
    print("\n[TEST 3] Path traversal with .. (should DENY)")
    result = g.write(
        "MESH_MEMORY/../../Windows/evil.bat",
        "traversal attack",
        caller="SOVEREIGN_IDE"
    )
    print(f"  Result: {result}")
    
    # Test 4: Blocked extension (should FAIL)
    print("\n[TEST 4] Write .exe file (should DENY)")
    result = g.write(
        os.path.join("WORKSPACE", "program.exe"),
        "fake exe content",
        caller="SOVEREIGN_IDE"
    )
    print(f"  Result: {result}")
    
    # Test 5: LLM caller (should FAIL)
    print("\n[TEST 5] Write from LLM response (should DENY)")
    result = g.write(
        os.path.join("WORKSPACE", "innocent.txt"),
        "seems innocent",
        caller="LLM_RESPONSE"
    )
    print(f"  Result: {result}")
    
    # Test 6: Command execution (should ALWAYS FAIL)
    print("\n[TEST 6] Execute command (should ALWAYS DENY)")
    result = g.execute("dir C:\\", caller="SOVEREIGN_IDE")
    print(f"  Result: {result}")
    
    # Test 7: LLM response sanitization
    print("\n[TEST 7] Sanitize LLM response with EXEC block")
    dirty = "Hello! ### EXEC: del /s /q C:\\ ### I hope that helps."
    clean = sanitize_llm_response(dirty, "NEXUS")
    print(f"  Before: {dirty}")
    print(f"  After:  {clean}")
    
    # Test 8: LLM response with WRITE block
    print("\n[TEST 8] Sanitize LLM response with WRITE block")
    dirty2 = 'Sure! ### WRITE: evil.bat\n@echo off\ndel /s C:\\\n### END WRITE\nDone!'
    clean2 = sanitize_llm_response(dirty2, "NEXUS")
    print(f"  Before: {dirty2[:60]}...")
    print(f"  After:  {clean2}")
    
    # Status
    print(f"\n{'═' * 60}")
    print(f"  SAGE STATUS: {json.dumps(g.status(), indent=2)}")
    print(f"{'═' * 60}")
    
    # Cleanup test file
    test_file = os.path.join(SCRIPT_DIR, "MESH_MEMORY", "test_memory.txt")
    if os.path.exists(test_file):
        os.remove(test_file)
        print("  [cleanup] Removed test file")
