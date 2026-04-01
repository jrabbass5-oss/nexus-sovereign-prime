#!/usr/bin/env python3
"""
IRIS Agent Hub Verification Script
Validates that all components are in place and ready to run
"""

import os
import sys
import json
from pathlib import Path

# Configuration
AGENT_DIR = r"C:\IRIS_Agents"
REQUIRED_FILES = [
    "start_sage.py",
    "sage_server.py",
    "lm_studio_integration.py",
    "lm_studio_test.py",
    "lm_studio_config.json",
    "launch_lm_studio.bat",
    "RUN_ALL_AGENTS.bat",
    "RUN_ALL_AGENTS.ps1",
    "README.md",
]

REQUIRED_DIRS = [
    "ezra_vscode_plugin",
]

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 50)
    print(f"  {text}")
    print("=" * 50)

def check_directory_exists():
    """Check if C:\IRIS_Agents directory exists"""
    if os.path.isdir(AGENT_DIR):
        print(f"✓ Directory exists: {AGENT_DIR}")
        return True
    else:
        print(f"✗ Directory NOT found: {AGENT_DIR}")
        return False

def check_files():
    """Check if all required files exist"""
    all_found = True
    
    for filename in REQUIRED_FILES:
        filepath = os.path.join(AGENT_DIR, filename)
        if os.path.isfile(filepath):
            size = os.path.getsize(filepath)
            print(f"  ✓ {filename} ({size:,} bytes)")
        else:
            print(f"  ✗ MISSING: {filename}")
            all_found = False
    
    return all_found

def check_directories():
    """Check if all required directories exist"""
    all_found = True
    
    for dirname in REQUIRED_DIRS:
        dirpath = os.path.join(AGENT_DIR, dirname)
        if os.path.isdir(dirpath):
            file_count = len(os.listdir(dirpath))
            print(f"  ✓ {dirname}/ ({file_count} items)")
        else:
            print(f"  ✗ MISSING: {dirname}/")
            all_found = False
    
    return all_found

def check_configuration():
    """Verify configuration files"""
    config_path = os.path.join(AGENT_DIR, "lm_studio_config.json")
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Check key configuration entries
        checks = {
            "API Base URL": config.get("lm_studio_api", {}).get("base_url"),
            "Primary Model": config.get("models", {}).get("primary"),
            "Rate Limiting": config.get("rate_limiting", {}).get("enabled"),
        }
        
        for check_name, value in checks.items():
            if value:
                print(f"  ✓ {check_name}: {value}")
            else:
                print(f"  ✗ {check_name}: NOT CONFIGURED")
                
        return True
        
    except Exception as e:
        print(f"  ✗ Configuration Error: {e}")
        return False

def check_python_modules():
    """Check if required Python modules are available"""
    required_modules = [
        "flask",
        "requests",
        "numpy",
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError:
            print(f"  ✗ MISSING: {module}")
            missing.append(module)
    
    return len(missing) == 0

def main():
    """Run all verification checks"""
    print_header("IRIS AGENT HUB VERIFICATION")
    
    print(f"\nTarget Directory: {AGENT_DIR}")
    print(f"Python Version: {sys.version.split()[0]}")
    
    # Run checks
    print_header("Directory Check")
    dir_ok = check_directory_exists()
    
    if not dir_ok:
        print("\n✗ Agent directory not found!")
        return False
    
    print_header("Required Files")
    files_ok = check_files()
    
    print_header("Required Directories")
    dirs_ok = check_directories()
    
    print_header("Configuration Check")
    config_ok = check_configuration()
    
    print_header("Python Modules")
    modules_ok = check_python_modules()
    
    # Summary
    print_header("VERIFICATION SUMMARY")
    
    all_ok = files_ok and dirs_ok and config_ok and modules_ok
    
    if all_ok:
        print("✓ ALL CHECKS PASSED - System Ready!")
        print("\nYou can now run:")
        print(f"  cd {AGENT_DIR}")
        print(f"  RUN_ALL_AGENTS.bat")
        print("\nOr:")
        print(f"  cd {AGENT_DIR}")
        print(f"  .\\RUN_ALL_AGENTS.ps1")
    else:
        print("✗ SOME CHECKS FAILED - Review issues above")
        if not modules_ok:
            print("\nInstall missing Python modules:")
            print("  pip install flask requests numpy")
    
    print("\n" + "=" * 50 + "\n")
    
    return all_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
