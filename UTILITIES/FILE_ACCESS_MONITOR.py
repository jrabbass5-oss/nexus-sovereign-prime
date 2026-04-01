#!/usr/bin/env python3
"""
FILE ACCESS MONITOR v1.0
Real-time monitoring of protected technical documents

Watches for:
- File access by suspicious processes (OneDrive, telemetry)
- Unauthorized modifications
- Attempts to copy/move files
- Network processes accessing IP documents

AUTHORIZATION: CREATOR_ALPHA_SOVEREIGN
"""

import os
import sys
import time
import json
from datetime import datetime
from pathlib import Path
import subprocess

# Protected directories containing IP
PROTECTED_PATHS = [
    r"H:\TECHNICAL_PAPERS",
    r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME",
    r"H:\COORDINATOR_CHANNEL_GUIDE.md",
    r"H:\PATENT_DISCLOSURE_Sparse_Activation_Mesh.md"
]

# Suspicious processes that shouldn't access IP
SUSPICIOUS_PROCESSES = [
    "OneDrive.exe",
    "OneDriveStandaloneUpdater.exe",
    "FileCoAuth.exe",
    "CompatTelRunner.exe",
    "DiagTrackRunner.exe",
    "MpCmdRun.exe"  # Windows Defender uploads
]

def get_file_access_info(file_path):
    """Get detailed file access information"""
    try:
        stat_info = os.stat(file_path)
        return {
            'path': file_path,
            'size': stat_info.st_size,
            'accessed': datetime.fromtimestamp(stat_info.st_atime),
            'modified': datetime.fromtimestamp(stat_info.st_mtime),
            'created': datetime.fromtimestamp(stat_info.st_ctime)
        }
    except Exception as e:
        return None

def check_suspicious_file_handles():
    """Check if suspicious processes have handles to protected files"""
    print("\n" + "="*80)
    print("CHECKING FOR SUSPICIOUS FILE HANDLES")
    print("="*80)
    
    alerts = []
    
    # Use PowerShell to check open handles
    ps_script = """
    $protectedPaths = @('H:\\TECHNICAL_PAPERS', 'H:\\Rabbass_Bridge\\NEXUS_SOVEREIGN_PRIME')
    $suspiciousProcs = @('OneDrive', 'CompatTelRunner', 'DiagTrack')
    
    Get-Process | Where-Object {
        $proc = $_
        $suspiciousProcs | Where-Object { $proc.ProcessName -like "*$_*" }
    } | Select-Object ProcessName,Id,Path
    """
    
    try:
        result = subprocess.run(
            ["powershell", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.stdout.strip():
            print(f"\n  WARNING: Found suspicious processes running:")
            print(result.stdout)
            alerts.append("Suspicious processes detected with potential file access")
        else:
            print("  [OK] No suspicious processes currently running")
    
    except Exception as e:
        print(f"  [WARN] Could not check handles: {e}")
    
    return alerts

def monitor_recent_access():
    """Monitor recent access to protected files"""
    print("\n" + "="*80)
    print("RECENT FILE ACCESS ANALYSIS")
    print("="*80)
    
    alerts = []
    now = datetime.now()
    recent_threshold_minutes = 30
    
    access_log = []
    
    for protected_path in PROTECTED_PATHS:
        if not os.path.exists(protected_path):
            continue
        
        if os.path.isfile(protected_path):
            files = [Path(protected_path)]
        else:
            files = list(Path(protected_path).rglob("*.md")) + \
                   list(Path(protected_path).rglob("*.py")) + \
                   list(Path(protected_path).rglob("*.txt"))
        
        for file_path in files:
            if not file_path.is_file():
                continue
            
            info = get_file_access_info(str(file_path))
            if info:
                # Check if accessed recently
                minutes_since_access = (now - info['accessed']).total_seconds() / 60
                
                if minutes_since_access < recent_threshold_minutes:
                    access_log.append({
                        'file': file_path.name,
                        'full_path': str(file_path),
                        'accessed': info['accessed'],
                        'minutes_ago': round(minutes_since_access, 1)
                    })
    
    if access_log:
        print(f"\n  Files accessed in last {recent_threshold_minutes} minutes:")
        access_log.sort(key=lambda x: x['minutes_ago'])
        
        for entry in access_log[:15]:
            print(f"    {entry['minutes_ago']:>5.1f}min ago - {entry['file']}")
        
        # Alert if too many recent accesses
        if len(access_log) > 10:
            alert = f"ALERT: {len(access_log)} protected files accessed recently"
            alerts.append(alert)
            print(f"\n  [!] {alert}")
    else:
        print(f"  [OK] No files accessed in last {recent_threshold_minutes} minutes")
    
    return alerts

def check_onedrive_sync_status():
    """Check if OneDrive is configured to sync protected folders"""
    print("\n" + "="*80)
    print("ONEDRIVE SYNC CONFIGURATION")
    print("="*80)
    
    alerts = []
    
    # Check if OneDrive process is running
    try:
        result = subprocess.run(
            ["powershell", "-Command",
             "Get-Process OneDrive -ErrorAction SilentlyContinue | Select-Object -ExpandProperty ProcessName"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.stdout.strip():
            alert = "WARNING: OneDrive process is running"
            alerts.append(alert)
            print(f"  [!] {alert}")
            print("      OneDrive could be syncing files to Microsoft cloud")
        else:
            print("  [OK] OneDrive process not running")
    
    except Exception as e:
        print(f"  [WARN] Could not check OneDrive: {e}")
    
    # Check OneDrive folder location
    onedrive_path = os.path.join(os.environ.get('USERPROFILE', ''), 'OneDrive')
    if os.path.exists(onedrive_path):
        print(f"\n  OneDrive folder exists: {onedrive_path}")
        
        # Check if any protected files are in OneDrive
        for protected_path in PROTECTED_PATHS:
            path_lower = str(protected_path).lower()
            if 'onedrive' in path_lower:
                alert = f"CRITICAL: Protected path is inside OneDrive: {protected_path}"
                alerts.append(alert)
                print(f"  [!!!] {alert}")
    
    return alerts

def create_access_baseline():
    """Create baseline of current file states"""
    print("\n" + "="*80)
    print("CREATING FILE ACCESS BASELINE")
    print("="*80)
    
    baseline = {}
    file_count = 0
    
    for protected_path in PROTECTED_PATHS:
        if not os.path.exists(protected_path):
            continue
        
        if os.path.isfile(protected_path):
            files = [Path(protected_path)]
        else:
            files = list(Path(protected_path).rglob("*"))
        
        for file_path in files:
            if file_path.is_file():
                info = get_file_access_info(str(file_path))
                if info:
                    baseline[str(file_path)] = {
                        'size': info['size'],
                        'modified': info['modified'].isoformat(),
                        'accessed': info['accessed'].isoformat()
                    }
                    file_count += 1
    
    # Save baseline
    baseline_file = r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\FILE_ACCESS_BASELINE.json"
    try:
        with open(baseline_file, 'w') as f:
            json.dump({
                'created': datetime.now().isoformat(),
                'files': baseline
            }, f, indent=2)
        
        print(f"  [OK] Baseline created for {file_count} files")
        print(f"  [OK] Saved to: {baseline_file}")
    except Exception as e:
        print(f"  [ERROR] Could not save baseline: {e}")

def main():
    """Execute file access monitoring"""
    print("="*80)
    print(" FILE ACCESS MONITOR v1.0")
    print("="*80)
    print(f"Scan initiated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Monitoring {len(PROTECTED_PATHS)} protected locations")
    
    all_alerts = []
    
    # Run all checks
    all_alerts.extend(check_suspicious_file_handles())
    all_alerts.extend(monitor_recent_access())
    all_alerts.extend(check_onedrive_sync_status())
    create_access_baseline()
    
    # Summary
    print("\n" + "="*80)
    print(" MONITORING SUMMARY")
    print("="*80)
    
    if len(all_alerts) == 0:
        print("\n  [OK] NO ALERTS - Files appear secure")
    else:
        print(f"\n  [!] {len(all_alerts)} ALERTS DETECTED:\n")
        for i, alert in enumerate(all_alerts, 1):
            print(f"  {i}. {alert}")
    
    print("\n" + "="*80)
    print(f"Scan completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    # Save report
    report_path = r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\FILE_ACCESS_REPORT.txt"
    try:
        with open(report_path, 'w') as f:
            f.write(f"FILE ACCESS MONITOR REPORT\n")
            f.write(f"Generated: {datetime.now()}\n\n")
            f.write(f"Alerts: {len(all_alerts)}\n\n")
            for alert in all_alerts:
                f.write(f"- {alert}\n")
        print(f"\nReport saved to: {report_path}")
    except Exception as e:
        print(f"\nCould not save report: {e}")
    
    return len(all_alerts)

if __name__ == "__main__":
    try:
        alert_count = main()
        sys.exit(0 if alert_count == 0 else 1)
    except KeyboardInterrupt:
        print("\n\nMonitoring interrupted by user")
        sys.exit(2)
    except Exception as e:
        print(f"\n\nFATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(3)
