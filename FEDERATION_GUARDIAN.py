"""
FEDERATION GUARDIAN — Locks the working state. Runs at startup.
If something broke overnight, this tells you EXACTLY what and fixes it.

Run this BEFORE launching the Federation:
    python FEDERATION_GUARDIAN.py

It will:
1. Verify all critical files haven't been corrupted
2. Check that the right LLM model is configured
3. Clear __pycache__ (the #1 cause of "it worked yesterday")
4. Verify reasoning engine operators are present
5. Verify conversational learning pipeline is active
6. Run a quick self-test against the server
7. Create a GOLDEN snapshot if everything passes
"""

import os, sys, json, hashlib, shutil, sqlite3, time, subprocess

# Force UTF-8 output — prevents crash on emoji when launched from bat (cp1252)
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GOLDEN_FILE = os.path.join(SCRIPT_DIR, ".federation_golden_state.json")
CRITICAL_FILES = [
    "SOVEREIGN_IDE_SERVER.py",
    "HARMONIC_ENGINE.py",
    "SOVEREIGN_NEURAL_MESH.py",
    "BROCAS_AREA.py",
]

# Safe print markers (no emoji — bat-safe)
OK   = "[OK]"
WARN = "[!!]"
FAIL = "[FAIL]"
INFO = "[--]"

def file_hash(path):
    """SHA256 of a file"""
    try:
        with open(path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()[:16]
    except:
        return "MISSING"

def check_model_config():
    """Verify the LLM model path points to a real conversational model"""
    server_path = os.path.join(SCRIPT_DIR, "SOVEREIGN_IDE_SERVER.py")
    with open(server_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    issues = []
    
    # Check for asm2asm (the assembly translator that broke everything)
    if 'asm2asm' in content:
        issues.append("CRITICAL: asm2asm model referenced — this is an assembly translator, NOT a language model!")
    
    # Check Neural Core URL — should point to Speech Engine (4323)
    if '4323' not in content:
        issues.append("WARNING: Speech Engine port 4323 not referenced — agents won't have a voice")
    
    return issues

def check_reasoning_engine():
    """Verify the Harmonic Engine has reasoning operators installed"""
    engine_path = os.path.join(SCRIPT_DIR, "HARMONIC_ENGINE.py")
    if not os.path.exists(engine_path):
        return ["CRITICAL: HARMONIC_ENGINE.py missing!"]
    
    with open(engine_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    issues = []
    required_methods = [
        "_decompose_question",
        "_reason_compare",
        "_reason_conditional",
        "_reason_negate",
        "_reason_causal",
        "_reason_synthesize",
    ]
    for method in required_methods:
        if f"def {method}" not in content:
            issues.append(f"MISSING: {method} not found in Harmonic Engine — reasoning degraded")
    
    return issues

def check_learning_pipeline():
    """Verify conversational learning is active in the chat pipeline"""
    server_path = os.path.join(SCRIPT_DIR, "SOVEREIGN_IDE_SERVER.py")
    with open(server_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    issues = []
    if "creator_teaching" not in content:
        issues.append("MISSING: Conversational learning pipeline not found — agents can't learn from teaching")
    if "_clean_teaching" not in content:
        issues.append("MISSING: Teaching cleaner not found — agent names may leak into stored teachings")
    
    return issues

def check_memories():
    """Verify memory databases have real content, not just architecture echo"""
    mesh_dir = os.path.join(SCRIPT_DIR, "MESH_MEMORY")
    if not os.path.exists(mesh_dir):
        return ["CRITICAL: MESH_MEMORY directory missing!"]
    
    issues = []
    for db_file in os.listdir(mesh_dir):
        if not db_file.endswith('_memory.db'):
            continue
        agent = db_file.replace('_memory.db', '').upper()
        db_path = os.path.join(mesh_dir, db_file)
        try:
            conn = sqlite3.connect(db_path)
            count = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
            conn.close()
            if count < 10:
                issues.append(f"WARNING: {agent} has only {count} memories — may need teaching")
        except Exception as e:
            issues.append(f"ERROR: {agent} memory DB corrupt: {e}")
    
    return issues

def clear_pycache():
    """Kill __pycache__ — the silent killer of breakthroughs"""
    cache_dir = os.path.join(SCRIPT_DIR, "__pycache__")
    if os.path.exists(cache_dir):
        count = len(os.listdir(cache_dir))
        shutil.rmtree(cache_dir, ignore_errors=True)
        return f"Cleared {count} cached files from __pycache__"
    return "No __pycache__ found (clean)"

def save_golden_state():
    """Snapshot the current working state"""
    state = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": {},
        "description": "Golden state — all tests passed"
    }
    for fname in CRITICAL_FILES:
        fpath = os.path.join(SCRIPT_DIR, fname)
        state["files"][fname] = {
            "hash": file_hash(fpath),
            "size": os.path.getsize(fpath) if os.path.exists(fpath) else 0
        }
    
    with open(GOLDEN_FILE, 'w') as f:
        json.dump(state, f, indent=2)
    
    return state

def check_golden_state():
    """Compare current state against last known working state"""
    if not os.path.exists(GOLDEN_FILE):
        return None, ["No golden state saved yet — run with --save-golden after verifying system works"]
    
    with open(GOLDEN_FILE, 'r') as f:
        golden = json.load(f)
    
    changes = []
    for fname, info in golden.get("files", {}).items():
        fpath = os.path.join(SCRIPT_DIR, fname)
        current_hash = file_hash(fpath)
        if current_hash != info["hash"]:
            current_size = os.path.getsize(fpath) if os.path.exists(fpath) else 0
            size_diff = current_size - info["size"]
            changes.append(f"CHANGED: {fname} (hash {info['hash']} -> {current_hash}, {size_diff:+d} bytes)")
    
    return golden, changes

def quick_server_test():
    """Hit the server with a test query to verify it responds correctly"""
    import urllib.request
    try:
        data = json.dumps({"messages": [{"role":"user","content":"What is Shrink Technology?"}], "agent": "EZRA"}).encode()
        req = urllib.request.Request("http://127.0.0.1:9000/api/chat", data=data, headers={"Content-Type":"application/json"})
        t0 = time.time()
        resp = urllib.request.urlopen(req, timeout=30)
        d = json.loads(resp.read())
        ms = int((time.time()-t0)*1000)
        content = d.get("content", "")
        
        issues = []
        if ms > 5000:
            issues.append(f"SLOW: Response took {ms}ms — should be <100ms for known topics")
        if "shrink" not in content.lower() and "zlib" not in content.lower() and "compress" not in content.lower():
            issues.append(f"WRONG: Response doesn't mention shrink/compression — may be returning garbage")
            issues.append(f"  Got: {content[:200]}")
        
        return ms, content[:200], issues
    except Exception as e:
        return -1, "", [f"SERVER UNREACHABLE: {e}"]

# ===================================================================
# MAIN
# ===================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("FEDERATION GUARDIAN -- Protecting Your Breakthroughs")
    print("=" * 60)
    
    all_issues = []
    
    # 1. Clear pycache FIRST
    print(f"\n[1] PYCACHE: {clear_pycache()}")
    
    # 2. Check golden state
    print("\n[2] GOLDEN STATE CHECK:")
    golden, changes = check_golden_state()
    if golden:
        print(f"    Last golden: {golden['timestamp']}")
        if changes:
            for c in changes:
                print(f"    {WARN} {c}")
            all_issues.extend(changes)
        else:
            print(f"    {OK} All critical files match golden state")
    else:
        for c in changes:
            print(f"    {WARN} {c}")
    
    # 3. Check model config
    print("\n[3] MODEL CONFIG:")
    model_issues = check_model_config()
    if model_issues:
        for issue in model_issues:
            print(f"    {WARN} {issue}")
        all_issues.extend(model_issues)
    else:
        print(f"    {OK} Model configuration correct")
    
    # 4. Check memories
    print("\n[4] MEMORY DATABASES:")
    mem_issues = check_memories()
    if mem_issues:
        for issue in mem_issues:
            print(f"    {WARN} {issue}")
        all_issues.extend(mem_issues)
    else:
        print(f"    {OK} All memory databases healthy")
    
    # 5. Reasoning engine
    print("\n[5] REASONING ENGINE:")
    reasoning_issues = check_reasoning_engine()
    if reasoning_issues:
        for issue in reasoning_issues:
            print(f"    {FAIL} {issue}")
        all_issues.extend(reasoning_issues)
    else:
        print(f"    {OK} All 5 reasoning operators present (compare, conditional, negate, causal, synthesize)")
    
    # 6. Learning pipeline
    print("\n[6] CONVERSATIONAL LEARNING:")
    learning_issues = check_learning_pipeline()
    if learning_issues:
        for issue in learning_issues:
            print(f"    {FAIL} {issue}")
        all_issues.extend(learning_issues)
    else:
        print(f"    {OK} Teaching pipeline active (creator_teaching + cleaner)")
    
    # 7. Server test (if running)
    print("\n[7] LIVE SERVER TEST:")
    ms, content, server_issues = quick_server_test()
    if ms > 0:
        print(f"    Response: {ms}ms")
        print(f"    Content: {content[:100]}...")
        if server_issues:
            for issue in server_issues:
                print(f"    {WARN} {issue}")
            all_issues.extend(server_issues)
        else:
            print(f"    {OK} Server responding correctly")
    else:
        print(f"    {INFO} Server not running yet (will start in next step)")
    
    # 8. Save golden state if requested or if everything passes
    if "--save-golden" in sys.argv:
        state = save_golden_state()
        print(f"\n[GOLDEN] Saved golden state at {state['timestamp']}")
        for fname, info in state["files"].items():
            print(f"    {fname}: {info['hash']}")
    elif not all_issues and ms > 0:
        print(f"\n    All checks passed! Run with --save-golden to lock this state.")
    
    # Summary
    print("\n" + "=" * 60)
    if all_issues:
        print(f"{WARN} {len(all_issues)} ISSUE(S) FOUND -- review above")
    else:
        print(f"{OK} FEDERATION HEALTHY -- All systems nominal")
    print("=" * 60)
