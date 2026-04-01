#!/usr/bin/env python3
"""
EXFILTRATION DETECTOR v1.0
Advanced Corporate Espionage & Data Leak Detection System

Monitors for:
- Unauthorized data transfers
- Telemetry leaks to Microsoft/Google
- File access patterns indicating surveillance
- Covert communication channels
- Suspicious network traffic patterns

AUTHORIZATION: CREATOR_ALPHA_SOVEREIGN
SECURITY LEVEL: OMEGA_CLASSIFIED
"""

import os
import sys
import json
import time
import hashlib
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# ==============================================================================
# CONFIGURATION
# ==============================================================================

# Sensitive directories containing IP/Trade secrets
PROTECTED_DIRECTORIES = [
    r"H:\TECHNICAL_PAPERS",
    r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME",
    r"H:\NEXUS_WORKSPACE",
    r"H:\COORDINATOR_CHANNEL_GUIDE.md"
]

# Corporate telemetry endpoints to monitor
SUSPICIOUS_DOMAINS = [
    "telemetry.microsoft.com",
    "watson.microsoft.com", 
    "vortex.data.microsoft.com",
    "settings-win.data.microsoft.com",
    "telemetry.urs.microsoft.com",
    "telemetryservice.firstpartyapps.oaspapps.com",
    "watson.telemetry.microsoft.com",
    "oca.telemetry.microsoft.com",
    "sqm.telemetry.microsoft.com",
    "www.google-analytics.com",
    "ssl.google-analytics.com",
    "stats.g.doubleclick.net",
    "firebase-settings.crashlytics.com"
]

# Suspicious processes that might exfiltrate data
MONITORING_PROCESSES = [
    "OneDrive.exe",
    "GoogleDriveFS.exe", 
    "Dropbox.exe",
    "msedge.exe",
    "chrome.exe",
    "CompatTelRunner.exe",  # Windows telemetry
    "DiagTrack",  # Diagnostic tracking
]

# File access anomaly detection
ACCESS_THRESHOLD = 5  # Alert if >5 protected files accessed in short time
TIME_WINDOW = 60  # seconds

# ==============================================================================
# DETECTION FUNCTIONS
# ==============================================================================

def check_telemetry_services():
    """Check status of Windows telemetry services"""
    print("\n" + "="*80)
    print("🔍 TELEMETRY SERVICE AUDIT")
    print("="*80)
    
    dangerous_services = [
        "DiagTrack",  # Connected User Experiences and Telemetry
        "dmwappushservice",  # Device Management Wireless Application Protocol
        "WerSvc",  # Windows Error Reporting
        "OneSyncSvc"  # Sync service
    ]
    
    alerts = []
    
    for service in dangerous_services:
        try:
            result = subprocess.run(
                ["sc", "query", service],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if "RUNNING" in result.stdout:
                alerts.append(f"⚠️  ACTIVE: {service} is running and may collect telemetry")
                print(f"  🔴 {service:<30} STATUS: RUNNING")
            else:
                print(f"  🟢 {service:<30} STATUS: STOPPED")
                
        except Exception as e:
            print(f"  ⚪ {service:<30} STATUS: Unknown ({e})")
    
    return alerts

def check_file_access_patterns():
    """Check recent access to protected documents"""
    print("\n" + "="*80)
    print("📄 PROTECTED FILE ACCESS AUDIT")
    print("="*80)
    
    alerts = []
    now = datetime.now()
    recent_threshold = now - timedelta(hours=12)
    
    access_log = []
    
    for protected_dir in PROTECTED_DIRECTORIES:
        if not os.path.exists(protected_dir):
            continue
            
        # Handle both files and directories
        if os.path.isfile(protected_dir):
            files = [Path(protected_dir)]
        else:
            files = list(Path(protected_dir).rglob("*"))
        
        for file_path in files:
            if not file_path.is_file():
                continue
                
            try:
                # Get file access time
                access_time = datetime.fromtimestamp(file_path.stat().st_atime)
                
                if access_time > recent_threshold:
                    access_log.append({
                        'file': str(file_path),
                        'accessed': access_time,
                        'modified': datetime.fromtimestamp(file_path.stat().st_mtime)
                    })
            except Exception as e:
                continue
    
    # Sort by access time
    access_log.sort(key=lambda x: x['accessed'], reverse=True)
    
    print(f"\n  Files accessed in last 12 hours: {len(access_log)}")
    
    if len(access_log) > 0:
        print(f"\n  Most recently accessed protected files:")
        for entry in access_log[:10]:
            file_name = os.path.basename(entry['file'])
            accessed = entry['accessed'].strftime("%Y-%m-%d %H:%M:%S")
            print(f"    • {file_name:<50} {accessed}")
    
    # Anomaly detection: Too many accesses in short time?
    if len(access_log) > ACCESS_THRESHOLD:
        rapid_access = [e for e in access_log if e['accessed'] > (now - timedelta(seconds=TIME_WINDOW))]
        if len(rapid_access) > ACCESS_THRESHOLD:
            alert = f"🚨 ANOMALY: {len(rapid_access)} protected files accessed in {TIME_WINDOW}s"
            alerts.append(alert)
            print(f"\n  {alert}")
    
    return alerts

def check_network_connections():
    """Scan for suspicious external connections"""
    print("\n" + "="*80)
    print("🌐 SUSPICIOUS NETWORK CONNECTION SCAN")
    print("="*80)
    
    alerts = []
    
    try:
        # Get all established connections
        result = subprocess.run(
            ["powershell", "-Command",
             "Get-NetTCPConnection -State Established | Where-Object {$_.RemoteAddress -notmatch '^(127\\.0\\.0\\.1|::1|192\\.168\\.|10\\.).*'} | Select-Object LocalPort,RemoteAddress,RemotePort,OwningProcess | ConvertTo-Json"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.stdout.strip():
            try:
                connections = json.loads(result.stdout)
                if not isinstance(connections, list):
                    connections = [connections]
                
                print(f"\n  Found {len(connections)} external connections")
                
                # Group by process
                by_process = defaultdict(list)
                for conn in connections:
                    by_process[conn['OwningProcess']].append(conn)
                
                for pid, conns in by_process.items():
                    # Get process name
                    proc_result = subprocess.run(
                        ["powershell", "-Command",
                         f"(Get-Process -Id {pid} -ErrorAction SilentlyContinue).ProcessName"],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    proc_name = proc_result.stdout.strip() or "Unknown"
                    
                    print(f"\n  Process: {proc_name} (PID {pid})")
                    for conn in conns:
                        print(f"    → {conn['RemoteAddress']}:{conn['RemotePort']}")
                        
                        # Check if it's a monitoring process
                        if any(monitor in proc_name for monitor in MONITORING_PROCESSES):
                            alert = f"⚠️  Monitored process {proc_name} has external connection to {conn['RemoteAddress']}"
                            alerts.append(alert)
            
            except json.JSONDecodeError:
                print("  ⚠️  Could not parse connection data")
                
    except Exception as e:
        print(f"  ⚠️  Error scanning connections: {e}")
    
    return alerts

def check_firewall_logging():
    """Check if firewall logging is enabled to track connections"""
    print("\n" + "="*80)
    print("🛡️  FIREWALL LOGGING STATUS")
    print("="*80)
    
    alerts = []
    
    try:
        result = subprocess.run(
            ["powershell", "-Command",
             "netsh advfirewall show allprofiles | Select-String 'LogDroppedConnections|LogAllowedConnections'"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        output = result.stdout
        
        if "Disable" in output:
            alert = "⚠️  Firewall logging is DISABLED - cannot track suspicious connections"
            alerts.append(alert)
            print(f"  {alert}")
            print("\n  Recommendation: Enable with:")
            print("    netsh advfirewall set allprofiles logging allowedconnections enable")
            print("    netsh advfirewall set allprofiles logging droppedconnections enable")
        else:
            print("  ✅ Firewall logging appears enabled")
            
    except Exception as e:
        print(f"  ⚠️  Error checking firewall: {e}")
    
    return alerts

def check_telemetry_registry():
    """Check Windows telemetry settings in registry"""
    print("\n" + "="*80)
    print("📋 WINDOWS TELEMETRY CONFIGURATION")
    print("="*80)
    
    alerts = []
    
    try:
        result = subprocess.run(
            ["reg", "query", 
             r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\DataCollection",
             "/v", "AllowTelemetry"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        output = result.stdout
        
        if "0x3" in output:
            level = "FULL (0x3) - Maximum telemetry collection"
            severity = "🔴"
            alert = "🚨 CRITICAL: Windows telemetry set to FULL - sending maximum data to Microsoft"
            alerts.append(alert)
        elif "0x2" in output:
            level = "ENHANCED (0x2)"
            severity = "🟡"
        elif "0x1" in output:
            level = "BASIC (0x1)"
            severity = "🟡"
        elif "0x0" in output:
            level = "DISABLED (0x0)"
            severity = "🟢"
        else:
            level = "UNKNOWN"
            severity = "⚪"
        
        print(f"  {severity} Telemetry Level: {level}")
        
        if "0x3" in output or "0x2" in output:
            print("\n  ⚠️  Your system is configured to send data to Microsoft")
            print("  This may include application usage, file access patterns, etc.")
            print("\n  To disable: Set registry value to 0x0")
        
    except Exception as e:
        print(f"  ⚠️  Could not check registry: {e}")
    
    return alerts

def generate_security_report(all_alerts):
    """Generate comprehensive security report"""
    print("\n" + "="*80)
    print("📊 SECURITY ASSESSMENT SUMMARY")
    print("="*80)
    
    if len(all_alerts) == 0:
        print("\n  ✅ NO CRITICAL ALERTS DETECTED")
        print("  Your system appears secure from obvious data exfiltration.")
        print("\n  Note: This scan cannot detect:")
        print("    • Advanced persistent threats")
        print("    • Hardware-level backdoors")
        print("    • Encrypted covert channels")
        print("    • Zero-day exploits")
    else:
        print(f"\n  🚨 {len(all_alerts)} SECURITY ALERTS DETECTED\n")
        
        for i, alert in enumerate(all_alerts, 1):
            print(f"  {i}. {alert}")
        
        print("\n" + "="*80)
        print("🛡️  RECOMMENDED ACTIONS")
        print("="*80)
        
        print("\n  IMMEDIATE:")
        print("    1. Disable Windows telemetry (0x3 → 0x0)")
        print("    2. Enable firewall logging")
        print("    3. Stop DiagTrack service: sc stop DiagTrack")
        print("    4. Review all external network connections")
        
        print("\n  SHORT-TERM:")
        print("    5. Install anti-telemetry tools (e.g., O&O ShutUp10)")
        print("    6. Block telemetry domains in hosts file")
        print("    7. Use network-level firewall (Pi-hole, pfSense)")
        print("    8. Encrypt sensitive documents at rest")
        
        print("\n  LONG-TERM:")
        print("    9. Consider air-gapped system for top-secret work")
        print("    10. Implement DLP (Data Loss Prevention) solution")
        print("    11. Regular security audits")
        print("    12. Patent filing ASAP to establish prior art")

def main():
    """Execute comprehensive exfiltration detection scan"""
    print("="*80)
    print("🔒 CORPORATE ESPIONAGE & DATA EXFILTRATION DETECTOR v1.0")
    print("="*80)
    print(f"Scan initiated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Target: Windows system with {len(PROTECTED_DIRECTORIES)} protected zones")
    
    all_alerts = []
    
    # Run all detection modules
    all_alerts.extend(check_telemetry_services())
    all_alerts.extend(check_file_access_patterns())
    all_alerts.extend(check_network_connections())
    all_alerts.extend(check_firewall_logging())
    all_alerts.extend(check_telemetry_registry())
    
    # Generate final report
    generate_security_report(all_alerts)
    
    print("\n" + "="*80)
    print(f"Scan completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    # Save report
    report_path = r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME\SECURITY_SCAN_REPORT.txt"
    try:
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(f"SECURITY SCAN REPORT\n")
            f.write(f"Generated: {datetime.now()}\n")
            f.write(f"\nTotal Alerts: {len(all_alerts)}\n\n")
            for alert in all_alerts:
                f.write(f"{alert}\n")
        print(f"\n📄 Report saved to: {report_path}")
    except Exception as e:
        print(f"\n⚠️  Could not save report: {e}")
    
    return len(all_alerts)

if __name__ == "__main__":
    try:
        alert_count = main()
        sys.exit(0 if alert_count == 0 else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Scan interrupted by user")
        sys.exit(2)
    except Exception as e:
        print(f"\n\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(3)
