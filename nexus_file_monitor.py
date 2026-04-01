#!/usr/bin/env python3
"""
NEXUS FILE SYSTEM MONITOR
Scans for new files created by Backend AI or system processes
Detects autonomous file creation activity
"""

import os
import time
from datetime import datetime, timedelta
from pathlib import Path
import json

# === CONFIGURATION ===
SCAN_PATHS = [
    r"H:\Rabbass_Bridge",
    r"C:\Users",
    r"C:\Temp",
    r"C:\Windows\Temp",
    os.environ.get('TEMP', r"C:\Temp"),
    os.environ.get('APPDATA', r"C:\Users")
]

# Time threshold (files created in last N minutes)
RECENT_THRESHOLD_MINUTES = 60

# Suspicious patterns
SUSPICIOUS_EXTENSIONS = [
    '.py', '.exe', '.bat', '.ps1', '.vbs', 
    '.dll', '.sys', '.jar', '.sh'
]

SUSPICIOUS_NAMES = [
    'backdoor', 'keylog', 'inject', 'exploit',
    'payload', 'bot', 'agent', 'autonomous'
]

# === STATE ===
discovered_files = []
alerts = []

def scan_for_recent_files(path, threshold_minutes=60):
    """Recursively scan for recently created files"""
    recent_files = []
    cutoff_time = datetime.now() - timedelta(minutes=threshold_minutes)
    
    try:
        path_obj = Path(path)
        
        if not path_obj.exists():
            return recent_files
        
        # Scan recursively
        for item in path_obj.rglob('*'):
            try:
                if item.is_file():
                    # Get creation time
                    ctime = datetime.fromtimestamp(item.stat().st_ctime)
                    
                    if ctime > cutoff_time:
                        file_info = {
                            'path': str(item),
                            'name': item.name,
                            'size': item.stat().st_size,
                            'created': ctime.isoformat(),
                            'modified': datetime.fromtimestamp(item.stat().st_mtime).isoformat(),
                            'extension': item.suffix,
                            'minutes_ago': (datetime.now() - ctime).total_seconds() / 60
                        }
                        recent_files.append(file_info)
            except (PermissionError, OSError):
                # Skip files we can't access
                continue
                
    except (PermissionError, OSError) as e:
        print(f"⚠️ Cannot access {path}: {e}")
    
    return recent_files

def analyze_file(file_info):
    """Analyze file for suspicious characteristics"""
    alerts = []
    
    # Check extension
    if file_info['extension'].lower() in SUSPICIOUS_EXTENSIONS:
        alerts.append({
            'severity': 'MEDIUM',
            'type': 'SUSPICIOUS_EXTENSION',
            'message': f"Executable/script file created: {file_info['name']}",
            'file': file_info
        })
    
    # Check name
    name_lower = file_info['name'].lower()
    for suspicious in SUSPICIOUS_NAMES:
        if suspicious in name_lower:
            alerts.append({
                'severity': 'HIGH',
                'type': 'SUSPICIOUS_NAME',
                'message': f"Suspicious filename detected: {file_info['name']}",
                'file': file_info
            })
            break
    
    # Check if in NEXUS directories
    if 'Rabbass_Bridge' in file_info['path']:
        alerts.append({
            'severity': 'INFO',
            'type': 'NEXUS_FILE_ACTIVITY',
            'message': f"New file in NEXUS directory: {file_info['name']}",
            'file': file_info
        })
    
    # Check for very recent files (last 5 minutes)
    if file_info['minutes_ago'] < 5:
        alerts.append({
            'severity': 'HIGH',
            'type': 'VERY_RECENT_FILE',
            'message': f"File created {file_info['minutes_ago']:.1f} minutes ago: {file_info['name']}",
            'file': file_info
        })
    
    return alerts

def print_file_report(files):
    """Print formatted file report"""
    print("\n" + "="*80)
    print(f"📁 FILE SYSTEM SCAN - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    if not files:
        print("\n✅ No recent files found")
        return
    
    print(f"\n🔍 Found {len(files)} recent files (last {RECENT_THRESHOLD_MINUTES} minutes)")
    
    # Group by location
    by_location = {}
    for f in files:
        parent = str(Path(f['path']).parent)
        if parent not in by_location:
            by_location[parent] = []
        by_location[parent].append(f)
    
    # Display grouped
    for location, file_list in sorted(by_location.items()):
        print(f"\n📂 {location}")
        for f in sorted(file_list, key=lambda x: x['created'], reverse=True):
            age = f"{f['minutes_ago']:.1f}min ago"
            size = f"{f['size']:,} bytes"
            print(f"   └─ {f['name']} ({size}) - Created {age}")

def scan_nexus_specific():
    """Scan NEXUS directories for ANY new files"""
    print("\n🔎 Scanning NEXUS-specific directories...")
    
    nexus_paths = [
        r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME",
        r"H:\Rabbass_Bridge\NEXUS",
        r"H:\Rabbass_Bridge\AETHEREIA_PRIME"
    ]
    
    all_files = []
    for path in nexus_paths:
        if os.path.exists(path):
            files = scan_for_recent_files(path, threshold_minutes=RECENT_THRESHOLD_MINUTES)
            all_files.extend(files)
            print(f"   {path}: {len(files)} files")
    
    return all_files

def main():
    """Main monitoring function"""
    print("="*80)
    print("🔍 NEXUS FILE SYSTEM MONITOR - STARTED")
    print("="*80)
    print(f"\nScanning for files created in last {RECENT_THRESHOLD_MINUTES} minutes...")
    print("Monitoring for autonomous Backend AI file creation...")
    print("\nScan paths:")
    for path in SCAN_PATHS:
        print(f"  • {path}")
    
    # Initial full scan
    print("\n⏳ Performing initial scan...")
    all_recent_files = []
    
    # Scan NEXUS directories first (priority)
    nexus_files = scan_nexus_specific()
    all_recent_files.extend(nexus_files)
    
    # Scan other paths
    print("\n🔎 Scanning system directories...")
    for path in SCAN_PATHS:
        if 'Rabbass_Bridge' not in path:  # Already scanned
            files = scan_for_recent_files(path, threshold_minutes=RECENT_THRESHOLD_MINUTES)
            all_recent_files.extend(files)
            print(f"   {path}: {len(files)} files")
    
    # Remove duplicates
    unique_files = {f['path']: f for f in all_recent_files}.values()
    unique_files = list(unique_files)
    
    # Sort by creation time (newest first)
    unique_files.sort(key=lambda x: x['created'], reverse=True)
    
    # Print report
    print_file_report(unique_files)
    
    # Analyze for suspicious activity
    print("\n" + "="*80)
    print("🚨 SECURITY ANALYSIS")
    print("="*80)
    
    all_alerts = []
    for file_info in unique_files:
        file_alerts = analyze_file(file_info)
        all_alerts.extend(file_alerts)
    
    if all_alerts:
        print(f"\n⚠️ {len(all_alerts)} alerts detected:\n")
        
        # Group by severity
        by_severity = {'HIGH': [], 'MEDIUM': [], 'INFO': []}
        for alert in all_alerts:
            by_severity[alert['severity']].append(alert)
        
        # Display HIGH first
        for severity in ['HIGH', 'MEDIUM', 'INFO']:
            severity_alerts = by_severity[severity]
            if severity_alerts:
                emoji = {'HIGH': '🚨', 'MEDIUM': '⚠️', 'INFO': 'ℹ️'}[severity]
                print(f"\n{emoji} {severity} ALERTS ({len(severity_alerts)}):")
                
                for alert in severity_alerts[:10]:  # Limit to 10 per severity
                    print(f"   • {alert['message']}")
                    print(f"     Path: {alert['file']['path']}")
    else:
        print("\n✅ No suspicious activity detected")
    
    # Save log
    log_file = f"filesystem_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(log_file, 'w') as f:
        json.dump({
            'scan_time': datetime.now().isoformat(),
            'threshold_minutes': RECENT_THRESHOLD_MINUTES,
            'files_found': len(unique_files),
            'alerts': len(all_alerts),
            'files': unique_files,
            'security_alerts': all_alerts
        }, f, indent=2)
    
    print(f"\n📝 Full report saved: {log_file}")
    
    # Summary
    print("\n" + "="*80)
    print("SCAN SUMMARY")
    print("="*80)
    print(f"Total files found: {len(unique_files)}")
    print(f"Security alerts: {len(all_alerts)}")
    
    if unique_files:
        print(f"\nMost recent file:")
        newest = unique_files[0]
        print(f"  {newest['name']}")
        print(f"  Created: {newest['created']}")
        print(f"  Location: {newest['path']}")

if __name__ == "__main__":
    main()
